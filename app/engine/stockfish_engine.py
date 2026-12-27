from __future__ import annotations

"""Computer UCI engine integration."""

import os
import random
import shutil
import sys
import threading

import chess
import chess.engine


class ComputerEngine:
    """Manage a Computer chess engine process and request computer moves."""

    DIFFICULTY_SETTINGS = {
        "Novice":   {"time": 0.05, "skill": 0, "depth": 1, "multipv": 8, "blunder_chance": 0.75},
        "Beginner": {"time": 0.08, "skill": 0, "depth": 1, "multipv": 6, "blunder_chance": 0.65},
        "Easy":     {"time": 0.15, "skill": 1, "depth": 2, "multipv": 5, "blunder_chance": 0.50},
        "Medium":   {"time": 0.50, "skill": 8},
        "Hard":     {"time": 1.20, "skill": 20},
    }

    def __init__(self, engine_path: str | None = None) -> None:
        self.engine_path = engine_path or self.find_engine()
        if not self.engine_path:
            raise FileNotFoundError(
                "Computer engine was not found. Install it or set COMPUTER_PATH or STOCKFISH_PATH."
            )

        self.engine = chess.engine.SimpleEngine.popen_uci(self.engine_path)
        # Protects engine access from concurrent get_best_move / cancel calls
        self._lock = threading.Lock()
        self._searching = False
        self._current_skill_level: int | None = None

    @staticmethod
    def find_engine() -> str | None:
        """Find a configured, bundled, or system chess engine."""
        configured_path = (
            os.environ.get("COMPUTER_PATH")
            or os.environ.get("STOCKFISH_PATH")
        )
        if configured_path and os.path.isfile(configured_path):
            return configured_path

        executable_dir = os.path.dirname(os.path.abspath(sys.executable))
        project_root = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        bundle_dir = getattr(sys, "_MEIPASS", None)

        candidates = []

        # PyInstaller one-file bundle.
        if bundle_dir:
            candidates.extend([
                os.path.join(bundle_dir, "assets", "stockfish"),
                os.path.join(bundle_dir, "assets", "stockfish.exe"),
            ])

        # Executable-relative assets.
        candidates.extend([
            os.path.join(executable_dir, "assets", "stockfish"),
            os.path.join(executable_dir, "assets", "stockfish.exe"),
            os.path.join(executable_dir, "stockfish"),
            os.path.join(executable_dir, "stockfish.exe"),
        ])

        # macOS app: JD_Chess.app/Contents/Resources/assets/
        macos_resources = os.path.abspath(
            os.path.join(executable_dir, "..", "Resources")
        )
        candidates.extend([
            os.path.join(macos_resources, "assets", "stockfish"),
            os.path.join(macos_resources, "assets", "stockfish.exe"),
        ])

        # Development checkout.
        candidates.extend([
            os.path.join(project_root, "assets", "stockfish"),
            os.path.join(project_root, "assets", "stockfish.exe"),
        ])

        for candidate in candidates:
            if os.path.isfile(candidate):
                return candidate

        discovered = shutil.which("stockfish")
        if discovered:
            return discovered

        if os.name == "nt":
            discovered = shutil.which("stockfish.exe")
            if discovered:
                return discovered

        for candidate in (
            "/opt/homebrew/bin/stockfish",
            "/usr/local/bin/stockfish",
            "/usr/bin/stockfish",
            "/usr/games/stockfish",
        ):
            if os.path.isfile(candidate):
                return candidate

        return None

    def get_best_move(self, board: chess.Board, difficulty: str = "Medium") -> str | None:
        engine = getattr(self, "engine", None)
        if engine is None or board.is_game_over():
            return None

        settings = self.DIFFICULTY_SETTINGS.get(
            difficulty, self.DIFFICULTY_SETTINGS["Medium"]
        )

        with self._lock:
            target_skill = settings.get("skill")
            if target_skill is not None and self._current_skill_level != target_skill:
                if "Skill Level" in engine.options:
                    try:
                        engine.configure({"Skill Level": target_skill})
                        self._current_skill_level = target_skill
                    except Exception:
                        pass

            # Shallow candidate-move selection for beginner-friendly difficulties
            depth = settings.get("depth")
            multipv = int(settings.get("multipv", 1))
            blunder_chance = float(settings.get("blunder_chance", 0.0))

            if depth is not None and multipv > 1:
                self._searching = True
                try:
                    return self._choose_candidate_move(
                        engine, board, settings["time"], depth, multipv, blunder_chance
                    )
                except (chess.engine.EngineError, chess.engine.EngineTerminatedError):
                    return None
                finally:
                    self._searching = False

            self._searching = True
            try:
                result = engine.play(
                    board,
                    chess.engine.Limit(time=settings["time"], depth=depth),
                )
            except (chess.engine.EngineError, chess.engine.EngineTerminatedError):
                return None
            finally:
                self._searching = False

        return result.move.uci() if result.move else None

    @staticmethod
    def _choose_candidate_move(
        engine: chess.engine.SimpleEngine,
        board: chess.Board,
        time_limit: float,
        depth: int,
        multipv: int,
        blunder_chance: float,
    ) -> str | None:
        """Select a legal candidate move using shallow MultiPV analysis.

        Avoids always playing the top engine move so Beginner/Easy feel natural
        and approachable while still obeying all chess rules.
        """
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            return None
        if len(legal_moves) == 1:
            return legal_moves[0].uci()

        limit = chess.engine.Limit(time=time_limit, depth=depth)
        k = min(multipv, len(legal_moves))
        candidates: list[chess.Move] = []

        try:
            infos = engine.analyse(board, limit, multipv=k)
            if isinstance(infos, dict):
                infos = [infos]
            for info in infos:
                pv = info.get("pv")
                if pv:
                    mv = pv[0]
                    if mv in board.legal_moves and mv not in candidates:
                        candidates.append(mv)
        except Exception:
            candidates = []

        if not candidates:
            result = engine.play(board, limit)
            return result.move.uci() if result.move else legal_moves[0].uci()

        # Occasionally pick a suboptimal (non-#1) candidate for softer play
        if len(candidates) > 1 and random.random() < blunder_chance:
            suboptimal = candidates[1:]
            # Slightly favor middle-to-lower candidates over the 2nd-best engine line
            weights = [float(i + 1) for i in range(len(suboptimal))]
            return random.choices(suboptimal, weights=weights, k=1)[0].uci()

        # Otherwise choose gently among top 2-3 candidates
        top_pool = candidates[: min(3, len(candidates))]
        return random.choice(top_pool).uci()

    def cancel_search(self) -> None:
        """Send a stop command to the engine subprocess if a search is in progress.

        chess.engine.SimpleEngine runs the engine process asynchronously under
        asyncio.  The cleanest cross-thread way to interrupt an in-progress
        ``engine.play()`` call is to write ``stop\\n`` directly to the engine
        process's stdin.  This causes the engine to return its best move so far
        immediately, which lets the blocking ``engine.play()`` call return
        quickly on the background thread without requiring us to call any
        asyncio internals.
        """
        engine = getattr(self, "engine", None)
        if engine is None or not self._searching:
            return
        try:
            # Access the underlying transport's stdin to send a UCI stop command.
            proc = getattr(engine, "_transport", None) or getattr(engine, "transport", None)
            if proc is not None:
                stdin = getattr(proc, "stdin", None) or getattr(proc, "_stdin", None)
                if stdin is not None and not getattr(stdin, "closed", True):
                    stdin.write(b"stop\n")
                    stdin.flush()
        except Exception:
            pass

    def close(self) -> None:
        with self._lock:
            if self.engine is not None:
                try:
                    self.engine.quit()
                except Exception:
                    pass
                self.engine = None


# Backward-compatible alias
StockfishEngine = ComputerEngine
