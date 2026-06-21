import uuid
from sqlalchemy.orm import Session
from app.db.base import Base
from app.db.session import engine
from app.models.user import User
from app.models.settings import Settings
from app.models.bot import Bot
from app.models.opening import Opening
from app.models.puzzle import Puzzle
from app.models.book import Book
from app.core.security import get_password_hash

def seed_db(db: Session) -> None:
    # Ensure tables are created
    Base.metadata.create_all(bind=engine)
    
    # 1. Seed Users
    admin_email = "admin@bishopblitz.com"
    player_email = "player@bishopblitz.com"
    
    admin = db.query(User).filter(User.email == admin_email).first()
    if not admin:
        admin = User(
            email=admin_email,
            hashed_password=get_password_hash("admin123"),
            full_name="Grandmaster Admin",
            is_superuser=True,
            is_active=True
        )
        db.add(admin)
        db.flush() # Populate ID
        
        # Add settings
        admin_settings = Settings(
            user_id=admin.id,
            theme="dark",
            board_theme="classic-wood",
            piece_theme="neo",
            sound_effects=True,
            analysis_depth=18
        )
        db.add(admin_settings)
        
    player = db.query(User).filter(User.email == player_email).first()
    if not player:
        player = User(
            email=player_email,
            hashed_password=get_password_hash("player123"),
            full_name="Bishop Player",
            is_superuser=False,
            is_active=True
        )
        db.add(player)
        db.flush()
        
        player_settings = Settings(
            user_id=player.id,
            theme="dark",
            board_theme="glassmorphic",
            piece_theme="neo",
            sound_effects=True,
            analysis_depth=16
        )
        db.add(player_settings)

    # 2. Seed Bots (30 Bots)
    bots_to_seed = [
        # Beginner (Rating 400 - 1000)
        {"name": "Pawn Pete", "avatar": "/avatars/pawn_pete.png", "difficulty_level": "Beginner", "rating": 400, "playing_style": "Passive", "personality": "Just learned how pawns move and loves keeping them in a straight line."},
        {"name": "Rookie Ray", "avatar": "/avatars/rookie_ray.png", "difficulty_level": "Beginner", "rating": 600, "playing_style": "Random", "personality": "Plays fast, forgets about pieces, and loves moving the Rooks immediately."},
        {"name": "Casual Clara", "avatar": "/avatars/casual_clara.png", "difficulty_level": "Beginner", "rating": 700, "playing_style": "Gentle", "personality": "Enjoys friendly games and prefers not to capture your Queen if it looks too sad."},
        {"name": "Lazy Luke", "avatar": "/avatars/lazy_luke.png", "difficulty_level": "Beginner", "rating": 800, "playing_style": "Slow", "personality": "Prefers passive blockades and hates moving pieces more than two squares."},
        {"name": "Friendly Fiona", "avatar": "/avatars/friendly_fiona.png", "difficulty_level": "Beginner", "rating": 900, "playing_style": "Careful", "personality": "Apologizes via chat whenever she takes your pieces and tries to trade everything."},
        {"name": "Sleepy Sam", "avatar": "/avatars/sleepy_sam.png", "difficulty_level": "Beginner", "rating": 1000, "playing_style": "Unpredictable", "personality": "Plays moves that look like sleepwalking, but accidentally finds basic mates."},
        
        # Intermediate (Rating 1100 - 1500)
        {"name": "Tactical Tom", "avatar": "/avatars/tactical_tom.png", "difficulty_level": "Intermediate", "rating": 1100, "playing_style": "Tactical", "personality": "Obsessed with forks and skewers, even if they weaken his own king safety."},
        {"name": "Scholar Sarah", "avatar": "/avatars/scholar_sarah.png", "difficulty_level": "Intermediate", "rating": 1200, "playing_style": "Aggressive", "personality": "Always tries the Scholar's Mate. If blocked, she transitions into solid attacking patterns."},
        {"name": "Defensive Dan", "avatar": "/avatars/defensive_dan.png", "difficulty_level": "Intermediate", "rating": 1300, "playing_style": "Solid", "personality": "Hates losing pieces. Will fortify his position and wait for you to make a mistake."},
        {"name": "Aggressive Abby", "avatar": "/avatars/aggressive_abby.png", "difficulty_level": "Intermediate", "rating": 1400, "playing_style": "Attacking", "personality": "Launches kingside pawn storms early. High risk, high reward style."},
        {"name": "Gambit Gary", "avatar": "/avatars/gambit_gary.png", "difficulty_level": "Intermediate", "rating": 1450, "playing_style": "Gambiteer", "personality": "Willingly sacrifices pawns for rapid development and wide open lines."},
        {"name": "Positional Paul", "avatar": "/avatars/positional_paul.png", "difficulty_level": "Intermediate", "rating": 1500, "playing_style": "Positional", "personality": "Focuses on weak squares, outposts, and maintaining a solid pawn skeleton."},
        
        # Advanced (Rating 1600 - 2000)
        {"name": "Alpha Hunter", "avatar": "/avatars/alpha_hunter.png", "difficulty_level": "Advanced", "rating": 1600, "playing_style": "Aggressive", "personality": "Relentlessly pursues the enemy King. Loves sacrifices that open up files."},
        {"name": "Counterattacking Chloe", "avatar": "/avatars/counter_chloe.png", "difficulty_level": "Advanced", "rating": 1700, "playing_style": "Sharp", "personality": "Lures you into attacking her, only to launch devastating counterblows."},
        {"name": "Strategy Stella", "avatar": "/avatars/strategy_stella.png", "difficulty_level": "Advanced", "rating": 1800, "playing_style": "Strategic", "personality": "Calculates deep plans, slowly taking away your space and suffocating your pieces."},
        {"name": "Endgames Eric", "avatar": "/avatars/endgame_eric.png", "difficulty_level": "Advanced", "rating": 1900, "playing_style": "Endgame Expert", "personality": "Exchanges queens early. Masters king activity and minor piece endgames."},
        {"name": "Dynamic Diana", "avatar": "/avatars/dynamic_diana.png", "difficulty_level": "Advanced", "rating": 1950, "playing_style": "Complex", "personality": "Loves messy, chaotic positions. Calculated risks and imbalance are her specialty."},
        {"name": "Sharp Simon", "avatar": "/avatars/sharp_simon.png", "difficulty_level": "Advanced", "rating": 2000, "playing_style": "Calculation", "personality": "Calculates variations 5-6 moves deep. Thrives in razor-sharp tactical lines."},
        
        # Master (Rating 2100 - 2500)
        {"name": "Leviathan", "avatar": "/avatars/leviathan.png", "difficulty_level": "Master", "rating": 2100, "playing_style": "Relentless", "personality": "A dark, cold force. Capitalizes on the smallest inaccuracies with surgical precision."},
        {"name": "Dragon Slayer", "avatar": "/avatars/dragon_slayer.png", "difficulty_level": "Master", "rating": 2200, "playing_style": "Anti-Sicilian", "personality": "Aggressive master of standard responses. Ready to dismantle King's side defenses."},
        {"name": "Master Marcus", "avatar": "/avatars/master_marcus.png", "difficulty_level": "Master", "rating": 2300, "playing_style": "Prophylactic", "personality": "Quiet positional genius. Stops all of your active plans before they can start."},
        {"name": "Blitzing Boris", "avatar": "/avatars/blitzing_boris.png", "difficulty_level": "Master", "rating": 2400, "playing_style": "Fast & Sharp", "personality": "Plays fast, looking for quick tactical combinations and opening tricks."},
        {"name": "Queen Quinby", "avatar": "/avatars/queen_quinby.png", "difficulty_level": "Master", "rating": 2450, "playing_style": "Active", "personality": "Loves utilizing her heavy pieces and dominating the open files."},
        {"name": "Grandmaster Gordon", "avatar": "/avatars/gm_gordon.png", "difficulty_level": "Master", "rating": 2500, "playing_style": "Universal", "personality": "Plays at a grandmaster standard. Balanced, defensive, and ruthless when winning."},
        
        # Insane (Rating 2600 - 3200)
        {"name": "Nightmare", "avatar": "/avatars/nightmare.png", "difficulty_level": "Insane", "rating": 2600, "playing_style": "Tactical Beast", "personality": "Entangles you in complex calculations. Sells pieces for mating attacks."},
        {"name": "Terminator", "avatar": "/avatars/terminator.png", "difficulty_level": "Insane", "rating": 2700, "playing_style": "Engine-Like", "personality": "Plays with cold logic. Never misses a tactical opportunity and rarely makes mistakes."},
        {"name": "Stockfish Lite", "avatar": "/avatars/stockfish_lite.png", "difficulty_level": "Insane", "rating": 2800, "playing_style": "Analytical", "personality": "Deep engine simulation. Plays solid Chess but with minor programmed human blindspots."},
        {"name": "Alpha Chess", "avatar": "/avatars/alpha_chess.png", "difficulty_level": "Insane", "rating": 2900, "playing_style": "Positional Sacrifice", "personality": "Inspired by neural networks. Sacrifices material for long-term spatial domination."},
        {"name": "Bishop Blitz", "avatar": "/avatars/bishop_blitz.png", "difficulty_level": "Insane", "rating": 3000, "playing_style": "Perfect", "personality": "The avatar of our platform. Calculates millions of nodes per second."},
        {"name": "Magnus Bot", "avatar": "/avatars/magnus_bot.png", "difficulty_level": "Insane", "rating": 3200, "playing_style": "World Champion", "personality": "Plays like a modern Chess legend. Converts minimal end-game advantages to victory."}
    ]

    for b in bots_to_seed:
        exists = db.query(Bot).filter(Bot.name == b["name"]).first()
        if not exists:
            new_bot = Bot(
                name=b["name"],
                avatar=b["avatar"],
                difficulty_level=b["difficulty_level"],
                rating=b["rating"],
                playing_style=b["playing_style"],
                personality=b["personality"],
                preferred_openings=["Sicilian Defense", "Ruy Lopez", "Queen's Gambit"]
            )
            db.add(new_bot)

    # 3. Seed Openings
    openings_to_seed = [
        {"eco_code": "B50", "name": "Sicilian Defense", "variation": "General", "main_line": "1. e4 c5 2. Nf3 d6", "statistics": {"white_win": 38.0, "black_win": 34.0, "draw": 28.0}, "common_plans": {"plans": ["Control the d5 square", "Initiate minority attack on the queenside", "Fianchetto dark bishop"]}},
        {"eco_code": "C00", "name": "French Defense", "variation": "General", "main_line": "1. e4 e6 2. d4 d5", "statistics": {"white_win": 40.0, "black_win": 30.0, "draw": 30.0}, "common_plans": {"plans": ["Counterattack in center via c5/f6", "Solve the passive light-squared French bishop", "Castle kingside"]}},
        {"eco_code": "B10", "name": "Caro-Kann Defense", "variation": "General", "main_line": "1. e4 c6 2. d4 d5", "statistics": {"white_win": 39.0, "black_win": 29.0, "draw": 32.0}, "common_plans": {"plans": ["Establish rock-solid pawn wall", "Develop light-squared bishop early", "Execute c5 pawn break"]}},
        {"eco_code": "C60", "name": "Ruy Lopez", "variation": "General", "main_line": "1. e4 e5 2. Nf3 Nc6 3. Bb5", "statistics": {"white_win": 42.0, "black_win": 27.0, "draw": 31.0}, "common_plans": {"plans": ["Build a strong center with c3/d4", "Pressure the c6 knight to target e5", "Maneuver Nd2-f1-g3"]}},
        {"eco_code": "C50", "name": "Italian Game", "variation": "General", "main_line": "1. e4 e5 2. Nf3 Nc6 3. Bc4", "statistics": {"white_win": 41.0, "black_win": 28.0, "draw": 31.0}, "common_plans": {"plans": ["Develop pieces to active squares", "Fight for the d4 outpost", "Keep the f7 square under pressure"]}},
        {"eco_code": "D02", "name": "London System", "variation": "General", "main_line": "1. d4 d5 2. Bf4 Nf6 3. e3", "statistics": {"white_win": 40.0, "black_win": 27.0, "draw": 33.0}, "common_plans": {"plans": ["Create a secure pyramid pawn structure", "Establish e5 knight outpost", "Attack the kingside"]}},
        {"eco_code": "D30", "name": "Queen's Gambit", "variation": "General", "main_line": "1. d4 d5 2. c4 e6", "statistics": {"white_win": 44.0, "black_win": 24.0, "draw": 32.0}, "common_plans": {"plans": ["Undermine black's d5 control", "Open the c-file for rook pressure", "Develop queenside pieces"]}},
        {"eco_code": "E60", "name": "King's Indian Defense", "variation": "General", "main_line": "1. d4 Nf6 2. c4 g6 3. Nc3 Bg7", "statistics": {"white_win": 43.0, "black_win": 31.0, "draw": 26.0}, "common_plans": {"plans": ["Fianchetto dark bishop on g7", "Prepare the e5/f5 pawn breaks", "Launch kingside offensive"]}}
    ]
    
    for op in openings_to_seed:
        exists = db.query(Opening).filter(Opening.name == op["name"]).first()
        if not exists:
            new_op = Opening(
                eco_code=op["eco_code"],
                name=op["name"],
                variation=op["variation"],
                main_line=op["main_line"],
                statistics=op["statistics"],
                common_plans=op["common_plans"]
            )
            db.add(new_op)

    # 4. Seed Puzzles
    puzzles_to_seed = [
        {
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5Q2/PPPP1PPP/RNB1K1NR b KQkq - 3 3",
            "solution": ["f3f7"],
            "rating": 600,
            "category": "Mate in 1",
            "description": "Exploit the weak f7 square to deliver checkmate."
        },
        {
            "fen": "q3k3/8/8/3N4/8/8/8/4K3 w - - 0 1",
            "solution": ["d5c7"],
            "rating": 800,
            "category": "Fork",
            "description": "Find the knight leap that forks the King and the Queen."
        },
        {
            "fen": "4k3/4r3/8/3q4/8/8/4R3/4K3 w - - 0 1",
            "solution": ["e2e7", "e8e7"],
            "rating": 1000,
            "category": "Pin",
            "description": "Simplify the pin on the file and exchange rooks."
        },
        {
            "fen": "3r4/4k3/8/8/1B6/8/8/4K3 b - - 0 1",
            "solution": ["e7e8"],
            "rating": 750,
            "category": "Skewer",
            "description": "Respond to the bishop check keeping the rook guarded."
        }
    ]
    
    for pz in puzzles_to_seed:
        exists = db.query(Puzzle).filter(Puzzle.fen == pz["fen"]).first()
        if not exists:
            new_pz = Puzzle(
                fen=pz["fen"],
                solution=pz["solution"],
                rating=pz["rating"],
                category=pz["category"],
                description=pz["description"]
            )
            db.add(new_pz)

    # 5. Seed Books
    books_to_seed = [
        {"title": "Bobby Fischer Teaches Chess", "author": "Bobby Fischer", "summary": "A programmed learning course on checkmates and basic combinations.", "key_concepts": ["Back rank checkmates", "Forcing moves", "Tactical calculation"], "difficulty_level": "Beginner"},
        {"title": "Logical Chess: Move by Move", "author": "Irving Chernev", "summary": "Every move of 33 classic games is explained logically so beginners understand positional development.", "key_concepts": ["King safety", "Center control", "Outposts"], "difficulty_level": "Intermediate"},
        {"title": "My System", "author": "Aron Nimzowitsch", "summary": "The foundational text introducing positional chess, blockade, and pawn structures.", "key_concepts": ["Overprotection", "The Blockade", "Pawn chains"], "difficulty_level": "Advanced"},
        {"title": "Endgame Strategy", "author": "Mikhail Shereshevsky", "summary": "A practical guide showing how to play endgames using key principles.", "key_concepts": ["Do not hurry", "The king is an active piece", "Two weaknesses"], "difficulty_level": "Master"}
    ]
    
    for bk in books_to_seed:
        exists = db.query(Book).filter(Book.title == bk["title"]).first()
        if not exists:
            new_bk = Book(
                title=bk["title"],
                author=bk["author"],
                summary=bk["summary"],
                key_concepts=bk["key_concepts"],
                difficulty_level=bk["difficulty_level"]
            )
            db.add(new_bk)

    db.commit()
