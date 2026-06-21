import json
from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import redis

from app.core import security
from app.core.config import settings
from app.api import deps
from app.models.user import User
from app.models.settings import Settings
from app.schemas.user import UserCreate, UserResponse
from app.schemas.auth import Token, LoginRequest, RefreshRequest, GoogleAuthRequest
from jose import jwt, JWTError

router = APIRouter()

@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(user_in: UserCreate, db: Session = Depends(deps.get_db)) -> Any:
    """Register a new user and generate default settings."""
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The user with this email already exists in the system."
        )
    
    # Hash password and store user
    new_user = User(
        email=user_in.email,
        hashed_password=security.get_password_hash(user_in.password),
        full_name=user_in.full_name
    )
    db.add(new_user)
    db.flush() # Fetch auto-generated ID for relationship
    
    # Generate default settings for the user
    new_settings = Settings(
        user_id=new_user.id,
        theme="dark",
        board_theme="classic-wood",
        piece_theme="neo",
        sound_effects=True,
        analysis_depth=16
    )
    db.add(new_settings)
    db.commit()
    db.refresh(new_user)
    
    return new_user


@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(deps.get_db)) -> Any:
    """Login with JSON email and password."""
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password."
        )
    if not security.verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password."
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user."
        )
        
    return Token(
        access_token=security.create_access_token(user.id),
        refresh_token=security.create_refresh_token(user.id)
    )


# OAuth2 compliant form login (useful for OpenAPI docs / Swagger)
@router.post("/token", response_model=Token)
def login_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(deps.get_db)
) -> Any:
    """Login with Form URLencoded data (Swagger compatibility)."""
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not user.hashed_password or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password."
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user."
        )
    return Token(
        access_token=security.create_access_token(user.id),
        refresh_token=security.create_refresh_token(user.id)
    )


@router.post("/refresh", response_model=Token)
def refresh_token(
    refresh_data: RefreshRequest,
    db: Session = Depends(deps.get_db),
    r_client: redis.Redis = Depends(deps.get_redis)
) -> Any:
    """Refresh an expired access token using a valid refresh token."""
    # Check if refresh token is blacklisted in Redis
    is_blacklisted = r_client.get(f"blacklist:{refresh_data.refresh_token}")
    if is_blacklisted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is revoked."
        )

    try:
        payload = jwt.decode(
            refresh_data.refresh_token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )
        sub = payload.get("sub")
        token_type = payload.get("type")
        if not sub or token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token."
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token."
        )
        
    user = db.query(User).filter(User.id == sub).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive."
        )
        
    return Token(
        access_token=security.create_access_token(user.id),
        refresh_token=refresh_data.refresh_token
    )


@router.post("/logout")
def logout(
    refresh_data: RefreshRequest,
    r_client: redis.Redis = Depends(deps.get_redis)
) -> Any:
    """Logout a user by blacklisting their refresh token in Redis."""
    try:
        payload = jwt.decode(
            refresh_data.refresh_token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )
        exp = payload.get("exp")
        if exp:
            import time
            ttl = int(exp - time.time())
            if ttl > 0:
                # Blacklist in Redis until the token naturally expires
                r_client.setex(f"blacklist:{refresh_data.refresh_token}", ttl, "revoked")
    except JWTError:
        pass # If token is already corrupted, ignore
        
    return {"detail": "Successfully logged out."}


@router.post("/google", response_model=Token)
def google_auth(
    auth_data: GoogleAuthRequest,
    db: Session = Depends(deps.get_db)
) -> Any:
    """Authenticate or register user using a Google ID Token."""
    token = auth_data.token
    email = None
    name = None
    
    # Check if Google token is a simulation
    if token.startswith("mock-"):
        # Simulated flow for local development
        mock_parts = token.split(":")
        email = mock_parts[1] if len(mock_parts) > 1 else "mockuser@bishopblitz.com"
        name = mock_parts[2] if len(mock_parts) > 2 else "Mock Blitz Player"
    else:
        # In production/configured setup:
        # Validate using Google Auth Library, or fall back to HTTP verification if library isn't loaded.
        # Here we perform an HTTP check to Google oauth2 tokeninfo endpoint
        import urllib.request
        import urllib.error
        try:
            url = f"https://oauth2.googleapis.com/tokeninfo?id_token={token}"
            with urllib.request.urlopen(url) as response:
                info = json.loads(response.read().decode())
                
                # Verify audience corresponds to our Client ID
                aud = info.get("aud")
                if aud != settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_ID != "mock-google-client-id":
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid Google OAuth token audience."
                    )
                
                email = info.get("email")
                name = info.get("name", email.split("@")[0])
        except urllib.error.URLError:
            # Fallback to simulated mode if API query fails or is offline
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not verify Google OAuth token with Google APIs."
            )

    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google token does not contain a valid email."
        )

    # Check if user exists, otherwise register
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            full_name=name,
            hashed_password=None, # Google users do not need a local password
            is_active=True
        )
        db.add(user)
        db.flush()
        
        # Default settings
        settings_record = Settings(
            user_id=user.id,
            theme="dark",
            board_theme="classic-wood",
            piece_theme="neo",
            sound_effects=True,
            analysis_depth=16
        )
        db.add(settings_record)
        db.commit()
        db.refresh(user)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account."
        )

    return Token(
        access_token=security.create_access_token(user.id),
        refresh_token=security.create_refresh_token(user.id)
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(deps.get_current_user)) -> Any:
    """Retrieve the current logged-in user profile details."""
    return current_user
