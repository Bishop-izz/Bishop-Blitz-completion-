from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.stockfish import stockfish_service
from typing import Dict, Any, List

router = APIRouter()

class EvaluateRequest(BaseModel):
    fen: str = Field(..., description="Board position in FEN format")
    depth: int = Field(14, ge=8, le=22, description="Stockfish analysis depth")

class BestMoveRequest(BaseModel):
    fen: str = Field(..., description="Board position in FEN format")
    depth: int = Field(14, ge=8, le=22, description="Stockfish analysis depth")

@router.post("/evaluate")
def evaluate_position(req: EvaluateRequest):
    """Evaluate a board position and get the evaluation, win chance, and top lines."""
    try:
        eval_result = stockfish_service.evaluate_position(req.fen, req.depth)
        top_moves = stockfish_service.get_top_moves(req.fen, req.depth, multipv=3)
        
        return {
            "evaluation": eval_result["evaluation"],
            "win_probability": eval_result["win_probability"],
            "best_move": eval_result["best_move"],
            "top_moves": top_moves
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stockfish evaluation failed: {e}")

@router.post("/best-move")
def get_best_move(req: BestMoveRequest):
    """Retrieve the recommended best UCI move for a position FEN."""
    try:
        best_move = stockfish_service.get_best_move(req.fen, req.depth)
        return {"best_move": best_move}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stockfish search failed: {e}")

@router.get("/status")
def get_status():
    """Verify if the Stockfish engine process is online and accessible."""
    available = stockfish_service.is_available()
    return {
        "engine": "Stockfish",
        "status": "online" if available else "offline",
        "path": stockfish_service.binary_path
    }
