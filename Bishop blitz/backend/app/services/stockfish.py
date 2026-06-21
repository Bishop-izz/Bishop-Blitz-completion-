import os
import shutil
import chess
import chess.engine
from typing import Dict, Any, List, Optional

class StockfishService:
    def __init__(self):
        # Locate stockfish binary path
        self.binary_path = os.getenv("STOCKFISH_PATH")
        if not self.binary_path:
            # Try locating standard binary paths in PATH
            self.binary_path = shutil.which("stockfish")
            if not self.binary_path:
                self.binary_path = shutil.which("stockfish-chess")
            if not self.binary_path and os.path.exists("/usr/games/stockfish"):
                self.binary_path = "/usr/games/stockfish"
            if not self.binary_path:
                self.binary_path = "stockfish" # fallback to PATH execution

    def _get_engine(self) -> chess.engine.SimpleEngine:
        """Create a new engine subprocess connection."""
        try:
            return chess.engine.SimpleEngine.popen_uci(self.binary_path)
        except Exception as e:
            raise RuntimeError(
                f"Failed to launch Stockfish engine. Make sure stockfish is installed. Path: {self.binary_path}. Error: {e}"
            )

    def is_available(self) -> bool:
        """Verify the Stockfish executable can run successfully."""
        try:
            engine = self._get_engine()
            engine.quit()
            return True
        except Exception:
            return False

    def evaluate_position(self, fen: str, depth: int = 14) -> Dict[str, Any]:
        """Perform evaluation of a given position FEN."""
        board = chess.Board(fen)
        engine = self._get_engine()
        try:
            # Query standard evaluation
            info = engine.analyse(board, chess.engine.Limit(depth=depth))
            
            # Extract evaluation
            score = info.get("score")
            eval_type = "cp"
            eval_val = 0.0
            
            if score:
                # Relative to board active color
                relative = score.relative
                if relative.is_mate():
                    eval_type = "mate"
                    eval_val = relative.mate()
                else:
                    eval_type = "cp"
                    eval_val = relative.score() / 100.0

            # Calculate win probability (relative to White)
            if score and score.white():
                white_score = score.white().score()
                white_mate = score.white().mate()
                if white_mate is not None:
                    win_prob = 1.0 if white_mate > 0 else 0.0
                elif white_score is not None:
                    # standard Sigmoid curve approximation for chess evaluations
                    win_prob = 1 / (1 + 10 ** (-(white_score / 100.0) / 4.00))
                else:
                    win_prob = 0.5
            else:
                win_prob = 0.5
            
            # Get best move recommendation
            best_move = "0000"
            result = engine.play(board, chess.engine.Limit(depth=depth))
            if result.move:
                best_move = result.move.uci()
                
            return {
                "evaluation": {
                    "type": eval_type,
                    "value": eval_val
                },
                "win_probability": win_prob,
                "best_move": best_move
            }
        finally:
            engine.quit()

    def get_best_move(self, fen: str, depth: int = 14) -> str:
        """Fast calculation of the best move for a given FEN."""
        board = chess.Board(fen)
        engine = self._get_engine()
        try:
            result = engine.play(board, chess.engine.Limit(depth=depth))
            if result.move:
                return result.move.uci()
            return "0000"
        finally:
            engine.quit()

    def get_top_moves(self, fen: str, depth: int = 14, multipv: int = 3) -> List[Dict[str, Any]]:
        """Fetch the top N recommended moves and variation lines using MultiPV."""
        board = chess.Board(fen)
        engine = self._get_engine()
        try:
            infos = engine.analyse(board, chess.engine.Limit(depth=depth), multipv=multipv)
            
            top_moves = []
            if not isinstance(infos, list):
                infos = [infos]
                
            for info in infos:
                pv = info.get("pv")
                score = info.get("score")
                
                if not pv:
                    continue
                
                uci_move = pv[0].uci()
                san_move = board.san(pv[0])
                
                # Eval
                eval_type = "cp"
                eval_val = 0.0
                if score:
                    relative = score.relative
                    if relative.is_mate():
                        eval_type = "mate"
                        eval_val = relative.mate()
                    else:
                        eval_type = "cp"
                        eval_val = relative.score() / 100.0
                
                # Line
                line_moves = []
                temp_board = board.copy()
                for move in pv[:5]: # up to 5 moves in variation
                    line_moves.append(temp_board.san(move))
                    temp_board.push(move)
                
                top_moves.append({
                    "move": uci_move,
                    "san": san_move,
                    "evaluation": {
                        "type": eval_type,
                        "value": eval_val
                    },
                    "line": line_moves
                })
            return top_moves
        finally:
            engine.quit()

stockfish_service = StockfishService()
