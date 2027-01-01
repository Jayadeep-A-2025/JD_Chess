from __future__ import annotations

"""Maia-3 5M UCI subprocess engine with Elo targeting, sampling, and cached download."""

import os
import random
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Callable

import chess
import chess.engine

from app.engine.base_engine import BaseChessEngine


class MaiaEngine(BaseChessEngine):
    """Run Maia-3 5M locally as a CPU UCI subprocess."""

    engine_name: str = "Maia-3"
    MODEL_ALIAS: str = "maia3-5m"
    HF_CACHE_GLOB: str = "models--UofTCSSLab--Maia3-5M"

    # Tuned Elo + sampling parameters for human-like variety and winnable Beginner play.
    DIFFICULTY_SETTINGS: dict[str, dict[str, float | int]] = {
        "Novice":   {"elo": 600,  "temperature": 1.35, "top_p": 0.95, "time": 0.60},
        "Beginner": {"elo": 600,  "temperature": 1.20, "top_p": 0.92, "time": 0.60},
        "Easy":     {"elo": 900,  "temperature": 0.85, "top_p": 0.85, "time": 0.60},
        "Medium":   {"elo": 1200, "temperature": 0.55, "top_p": 0.80, "time": 0.60},
        "Hard":     {"elo": 1600, "temperature": 0.25, "top_p": 0.70, "time": 0.60},
    }

    def __init__(
        self,
        engine_path: str | None = None,
        cache_dir: str | None = None,
        device: str = "cpu",
        ensure_cached: bool = False,
        progress_callback: Callable[[str, float], None] | None = None,
    ) -> None:
        self.engine_path = engine_path or self.find_engine()
        if not self.engine_path:
            raise FileNotFoundError(
                "Maia-3 executable ('maia3-5m') not found. Set MAIA_PATH or use Stockfish fallback."
            )

        self.cache_dir = cache_dir
        self.device = device
        self._lock = threading.Lock()
        self._searching = False
        self._current_key: tuple[int, float, float] | None = None

        if ensure_cached and not self.is_model_cached(cache_dir):
            self.ensure_model_cached(
                engine_path=self.engine_path,
                cache_dir=cache_dir,
                progress_callback=progress_callback,
            )

        cmd = [
            self.engine_path,
            "--device",
            self.device,
            "--use-uci-history",
            "--multipv",
            "5",
        ]
        if cache_dir:
            cmd.extend(["--cache-dir", str(cache_dir)])

        self.engine = chess.engine.SimpleEngine.popen_uci(cmd)

    @staticmethod
    def find_engine() -> str | None:
        """Locate a configured, bundled, local venv, or PATH Maia-3 executable."""
        env_path = os.environ.get("MAIA_PATH")
        if env_path and os.path.isfile(env_path):
            return env_path

        project_root = Path(__file__).resolve().parents[2]
        candidates = [
            project_root / ".venv_maia3" / "bin" / "maia3-5m",
            project_root.parent / ".venv_maia3" / "bin" / "maia3-5m",
            project_root / "assets" / "maia3-5m",
            # Scratch dev venv fallback if present
            Path("/Users/aparna/.gemini/antigravity/brain/7600bdc9-5dfc-43c8-9f5d-d96a2735ae7a/scratch/venv_maia3/bin/maia3-5m"),
        ]

        bundle_dir = getattr(sys, "_MEIPASS", None)
        if bundle_dir:
            candidates.insert(0, Path(bundle_dir) / "assets" / "maia3-5m")

        for candidate in candidates:
            if candidate.is_file():
                return str(candidate)

        for name in ("maia3-5m", "maia3-uci"):
            discovered = shutil.which(name)
            if discovered:
                return discovered

        return None

    @classmethod
    def find_cache_tool(cls, engine_path: str | None = None) -> str | None:
        """Locate ``maia3-cache`` next to the engine executable or on PATH."""
        if engine_path:
            sibling = Path(engine_path).with_name("maia3-cache")
            if sibling.is_file():
                return str(sibling)
        return shutil.which("maia3-cache")

    @classmethod
    def is_model_cached(cls, cache_dir: str | None = None) -> bool:
        """Return True if a Maia3-5M `.pt` checkpoint already exists locally."""
        base = Path(cache_dir) if cache_dir else Path.home() / ".cache" / "huggingface" / "hub"
        if not base.is_dir():
            return False
        for repo_dir in base.glob(f"{cls.HF_CACHE_GLOB}*"):
            if any(repo_dir.rglob("*.pt")):
                return True
        return False

    @classmethod
    def ensure_model_cached(
        cls,
        engine_path: str | None = None,
        cache_dir: str | None = None,
        retries: int = 3,
        progress_callback: Callable[[str, float], None] | None = None,
    ) -> bool:
        """Download and cache the Maia-3 5M checkpoint with retry and progress reporting."""
        if cls.is_model_cached(cache_dir):
            if progress_callback:
                progress_callback("Maia-3 model ready (cached).", 1.0)
            return True

        cache_tool = cls.find_cache_tool(engine_path or cls.find_engine())
        if not cache_tool:
            if progress_callback:
                progress_callback("maia3-cache tool not found.", 0.0)
            return False

        cmd = [cache_tool, "--model", cls.MODEL_ALIAS]
        if cache_dir:
            cmd.extend(["--cache-dir", str(cache_dir)])

        attempts = max(1, int(retries))
        for attempt in range(1, attempts + 1):
            if progress_callback:
                progress_callback(
                    f"Downloading Maia-3 5M model (attempt {attempt}/{attempts})...",
                    min(0.9, 0.2 * attempt),
                )
            try:
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=180,
                    check=True,
                )
                if proc.returncode == 0 and cls.is_model_cached(cache_dir):
                    if progress_callback:
                        progress_callback("Maia-3 model downloaded and cached.", 1.0)
                    return True
            except Exception as exc:
                if attempt == attempts:
                    if progress_callback:
                        progress_callback(f"Download failed: {exc}", 0.0)
                    return False
                time.sleep(min(2.0 * attempt, 5.0))

        return cls.is_model_cached(cache_dir)

    def _configure_difficulty(self, engine: chess.engine.SimpleEngine, difficulty: str) -> dict[str, float | int]:
        settings = self.DIFFICULTY_SETTINGS.get(difficulty, self.DIFFICULTY_SETTINGS["Medium"])
        elo = int(settings["elo"])
        temp = float(settings["temperature"])
        top_p = float(settings["top_p"])
        key = (elo, temp, top_p)

        if self._current_key != key:
            opts: dict[str, int | float] = {}
            if "SelfElo" in engine.options:
                opts["SelfElo"] = elo
            if "OppoElo" in engine.options:
                opts["OppoElo"] = elo
            elif "Elo" in engine.options:
                opts["Elo"] = elo
            if "Temperature" in engine.options:
                opts["Temperature"] = temp
            if "TopP" in engine.options:
                opts["TopP"] = top_p
            if opts:
                try:
                    engine.configure(opts)
                except Exception:
                    pass
            self._current_key = key

        return settings

    def get_best_move(self, board: chess.Board, difficulty: str = "Medium") -> str | None:
        engine = getattr(self, "engine", None)
        if engine is None or board.is_game_over():
            return None

        with self._lock:
            settings = self._configure_difficulty(engine, difficulty)
            limit = chess.engine.Limit(time=float(settings["time"]))
            self._searching = True
            try:
                result = engine.play(board, limit)
                if result.move and result.move in board.legal_moves:
                    return result.move.uci()
            except (chess.engine.EngineError, chess.engine.EngineTerminatedError):
                return None
            finally:
                self._searching = False

        legal = list(board.legal_moves)
        return random.choice(legal).uci() if legal else None

    def cancel_search(self) -> None:
        engine = getattr(self, "engine", None)
        if engine is None or not self._searching:
            return
        try:
            proc = getattr(engine, "_transport", None) or getattr(engine, "transport", None)
            if proc is not None:
                stdin = getattr(proc, "stdin", None) or getattr(proc, "_stdin", None)
                if stdin is not None and not getattr(stdin, "closed", True):
                    stdin.write(b"stop\n")
                    stdin.flush()
        except Exception:
            pass

    def close(self) -> None:
        lock = getattr(self, "_lock", None)
        if lock is not None:
            with lock:
                self._quit_engine()
        else:
            self._quit_engine()

    def _quit_engine(self) -> None:
        if getattr(self, "engine", None) is not None:
            try:
                self.engine.quit()
            except Exception:
                pass
            self.engine = None
