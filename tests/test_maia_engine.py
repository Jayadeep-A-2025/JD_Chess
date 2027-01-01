from __future__ import annotations

"""Tests for Stage 2 Maia-3 engine integration, caching, sampling, and Stockfish fallback."""

from pathlib import Path
from unittest.mock import patch

import chess
import pytest

from app.engine.base_engine import BaseChessEngine
from app.engine.engine_factory import create_engine, detect_available_engine
from app.engine.maia_engine import MaiaEngine
from app.engine.stockfish_engine import ComputerEngine


def test_maia_difficulty_targets_and_sampling():
    s = MaiaEngine.DIFFICULTY_SETTINGS
    assert s["Beginner"]["elo"] == 600
    assert s["Easy"]["elo"] == 900
    assert s["Medium"]["elo"] == 1200
    assert s["Hard"]["elo"] == 1600
    # Sampling temperature decreases as difficulty increases for variety on lower levels
    assert s["Beginner"]["temperature"] > s["Easy"]["temperature"]
    assert s["Easy"]["temperature"] > s["Medium"]["temperature"]
    assert s["Medium"]["temperature"] > s["Hard"]["temperature"]


def test_maia_is_model_cached_and_retry(tmp_path):
    assert MaiaEngine.is_model_cached(str(tmp_path)) is False

    # Create fake cached .pt checkpoint
    snap = tmp_path / "models--UofTCSSLab--Maia3-5M" / "snapshots" / "abc"
    snap.mkdir(parents=True)
    (snap / "maia3-5m.pt").write_bytes(b"fake")
    assert MaiaEngine.is_model_cached(str(tmp_path)) is True

    # Callback receives cached message immediately
    events = []
    assert MaiaEngine.ensure_model_cached(
        cache_dir=str(tmp_path),
        progress_callback=lambda msg, pct: events.append((msg, pct)),
    ) is True
    assert events and events[-1][1] == 1.0


def test_maia_download_retries_on_failure(tmp_path):
    with patch.object(MaiaEngine, "find_cache_tool", return_value="/fake/maia3-cache"), \
         patch("app.engine.maia_engine.subprocess.run", side_effect=RuntimeError("network")) as m_run, \
         patch("app.engine.maia_engine.time.sleep"):
        events = []
        ok = MaiaEngine.ensure_model_cached(
            cache_dir=str(tmp_path),
            retries=2,
            progress_callback=lambda msg, pct: events.append((msg, pct)),
        )
        assert ok is False
        assert m_run.call_count == 2
        assert any("attempt 1/2" in msg for msg, _ in events)
        assert any("attempt 2/2" in msg for msg, _ in events)


def test_factory_falls_back_to_stockfish():
    sentinel = object()
    with patch.object(MaiaEngine, "find_engine", return_value=None), \
         patch("app.engine.engine_factory.ComputerEngine", return_value=sentinel):
        eng = create_engine(prefer="maia")
        assert eng is sentinel


def test_maia_safe_cancel_and_close():
    eng = MaiaEngine.__new__(MaiaEngine)
    eng.engine = None
    eng._searching = False
    eng.cancel_search()
    eng.close()
    assert isinstance(eng, BaseChessEngine)


def test_maia_live_uci_all_four_levels():
    path = MaiaEngine.find_engine()
    if not path or not MaiaEngine.is_model_cached():
        pytest.skip("Maia-3 executable or cached checkpoint not available")

    eng = MaiaEngine(engine_path=path, device="cpu")
    try:
        board = chess.Board()
        board.push_san("e4")
        board.push_san("e5")
        board.push_san("Nf3")

        for level in ("Beginner", "Easy", "Medium", "Hard"):
            uci = eng.get_best_move(board, difficulty=level)
            assert uci is not None
            mv = chess.Move.from_uci(uci)
            assert mv in board.legal_moves
    finally:
        eng.close()
