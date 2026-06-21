import random
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import chess
from app.services.stockfish import stockfish_service

router = APIRouter()

# Configurations mapping Bot Names -> Stockfish search parameters
# higher rated bots query deeper engines and make 0 blunders,
# lower rated bots search shallowly and have controlled blunder rates.
BOT_CONFIGS = {
    # Beginner (Rating 400 - 1000)
    "Pawn Pete": {"depth": 1, "randomness": 0.55},
    "Rookie Ray": {"depth": 3, "randomness": 0.45},
    "Casual Clara": {"depth": 4, "randomness": 0.40},
    "Lazy Luke": {"depth": 4, "randomness": 0.35},
    "Friendly Fiona": {"depth": 5, "randomness": 0.30},
    "Sleepy Sam": {"depth": 5, "randomness": 0.25},
    
    # Intermediate (Rating 1100 - 1500)
    "Tactical Tom": {"depth": 8, "randomness": 0.20},
    "Scholar Sarah": {"depth": 8, "randomness": 0.18},
    "Defensive Dan": {"depth": 9, "randomness": 0.15},
    "Aggressive Abby": {"depth": 9, "randomness": 0.12},
    "Gambit Gary": {"depth": 10, "randomness": 0.10},
    "Positional Paul": {"depth": 10, "randomness": 0.08},
    
    # Advanced (Rating 1600 - 2000)
    "Alpha Hunter": {"depth": 12, "randomness": 0.08},
    "Counterattacking Chloe": {"depth": 12, "randomness": 0.07},
    "Strategy Stella": {"depth": 13, "randomness": 0.06},
    "Endgames Eric": {"depth": 13, "randomness": 0.05},
    "Dynamic Diana": {"depth": 14, "randomness": 0.04},
    "Sharp Simon": {"depth": 14, "randomness": 0.03},
    
    # Master (Rating 2100 - 2500)
    "Leviathan": {"depth": 16, "randomness": 0.03},
    "Dragon Slayer": {"depth": 16, "randomness": 0.02},
    "Master Marcus": {"depth": 17, "randomness": 0.02},
    "Blitzing Boris": {"depth": 17, "randomness": 0.01},
    "Queen Quinby": {"depth": 18, "randomness": 0.01},
    "Grandmaster Gordon": {"depth": 18, "randomness": 0.00},
    
    # Insane (Rating 2600 - 3200)
    "Nightmare": {"depth": 20, "randomness": 0.00},
    "Terminator": {"depth": 20, "randomness": 0.00},
    "Stockfish Lite": {"depth": 21, "randomness": 0.00},
    "Alpha Chess": {"depth": 21, "randomness": 0.00},
    "Bishop Blitz": {"depth": 22, "randomness": 0.00},
    "Magnus Bot": {"depth": 24, "randomness": 0.00}
}

class BotMoveRequest(BaseModel):
    bot_name: str = Field(..., description="Name of the bot opponent")
    fen: str = Field(..., description="Current board position FEN")

@router.post("/move")
def get_bot_move(req: BotMoveRequest):
    """Retrieve the bot opponent's calculated move based on FEN and bot personality."""
    bot_name = req.bot_name
    fen = req.fen
    
    # Find bot profile
    config = BOT_CONFIGS.get(bot_name, {"depth": 6, "randomness": 0.15})
    depth = config["depth"]
    randomness = config["randomness"]
    
    try:
        board = chess.Board(fen)
        if board.is_game_over():
            raise HTTPException(status_code=400, detail="The chess game is already completed.")
            
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            raise HTTPException(status_code=400, detail="No legal moves available in this position.")
            
        selected_move = None
        r = random.random()
        
        # Controlled blunder logic
        if r < randomness:
            # 1. Easy bots have a chance to play completely random legal moves
            if randomness > 0.20 and random.random() < 0.50:
                selected_move = random.choice(legal_moves).uci()
            else:
                # 2. Select sub-optimal lines from Stockfish's top list
                try:
                    top_moves = stockfish_service.get_top_moves(fen, depth=depth, multipv=3)
                    if len(top_moves) > 1:
                        # Randomly pick from 2nd or 3rd best lines
                        selected_choice = random.choice(top_moves[1:])
                        selected_move = selected_choice["move"]
                    else:
                        selected_move = top_moves[0]["move"]
                except Exception:
                    # Fallback to random legal move on failure
                    selected_move = random.choice(legal_moves).uci()
        
        # If no move chosen (or r >= randomness, or MultiPV failed), get the best engine move
        if not selected_move:
            try:
                selected_move = stockfish_service.get_best_move(fen, depth=depth)
            except Exception:
                # Final hard fallback to a random legal move
                selected_move = random.choice(legal_moves).uci()
                
        return {"move": selected_move}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bot move generation failed: {e}")
