from __future__ import annotations

"""Engine factory choosing Maia-3 when available & cached, with Stockfish fallback."""

from typing import Callable

from app.engine.base_engine import BaseChessEngine
from app.engine.maia_engine import MaiaEngine
from app.engine.stockfish_engine import ComputerEngine


def detect_available_engine() -> tuple[str, str | None]:
    """Return ``(engine_name, path_or_none)`` preferring cached Maia-3."""
    maia_path = MaiaEngine.find_engine()
    if maia_path and MaiaEngine.is_model_cached():
        return ("Maia-3", maia_path)

    sf_path = ComputerEngine.find_engine()
    if sf_path:
        return ("Stockfish", sf_path)

    if maia_path:
        return ("Maia-3", maia_path)
    return ("None", None)


def create_engine(
    prefer: str = "maia",
    allow_download: bool = False,
    progress_callback: Callable[[str, float], None] | None = None,
) -> BaseChessEngine:
    """Create the preferred chess engine, falling back to Stockfish on failure."""
    order = ("maia", "stockfish") if prefer.lower() == "maia" else ("stockfish", "maia")
    errors: list[str] = []

    for backend in order:
        if backend == "maia":
            maia_path = MaiaEngine.find_engine()
            if not maia_path:
                errors.append("Maia-3 executable not found")
                continue
            if not MaiaEngine.is_model_cached() and not allow_download:
                errors.append("Maia-3 model not yet cached")
                continue
            try:
                return MaiaEngine(
                    engine_path=maia_path,
                    ensure_cached=allow_download,
                    progress_callback=progress_callback,
                )
            except Exception as exc:
                errors.append(f"Maia-3 failed: {exc}")
        else:
            try:
                return ComputerEngine()
            except Exception as exc:
                errors.append(f"Stockfish failed: {exc}")

    raise FileNotFoundError("No chess engine available: " + "; ".join(errors))
