from __future__ import annotations

import chess

from app.engine.stockfish_engine import ComputerEngine, StockfishEngine


def test_difficulty_settings_are_available():
    settings = ComputerEngine.DIFFICULTY_SETTINGS

    assert set(settings) == {"Novice", "Beginner", "Easy", "Medium", "Hard"}
    assert settings["Beginner"]["skill"] == 0
    assert settings["Easy"]["skill"] <= 2
    assert settings["Easy"]["skill"] > settings["Beginner"]["skill"]
    assert settings["Easy"]["skill"] < settings["Medium"]["skill"]
    assert settings["Medium"]["skill"] < settings["Hard"]["skill"]
    assert settings["Medium"] == {"time": 0.50, "skill": 8}
    assert settings["Hard"] == {"time": 1.20, "skill": 20}
    assert StockfishEngine.DIFFICULTY_SETTINGS == ComputerEngine.DIFFICULTY_SETTINGS


def test_difficulty_thinking_times_increase():
    settings = ComputerEngine.DIFFICULTY_SETTINGS

    assert settings["Beginner"]["time"] < settings["Easy"]["time"]
    assert settings["Easy"]["time"] < settings["Medium"]["time"]
    assert settings["Medium"]["time"] < settings["Hard"]["time"]


def test_candidate_move_selection_always_legal():
    class FakeEngine:
        def analyse(self, board, limit, multipv=1):
            moves = list(board.legal_moves)[:multipv]
            return [{"pv": [mv]} for mv in moves]

        def play(self, board, limit):
            class Res:
                move = next(iter(board.legal_moves))
            return Res()

    board = chess.Board()
    fake = FakeEngine()
    for _ in range(15):
        uci = ComputerEngine._choose_candidate_move(
            fake, board, time_limit=0.1, depth=2, multipv=5, blunder_chance=0.65
        )
        assert uci is not None
        assert chess.Move.from_uci(uci) in board.legal_moves


def test_engine_returns_no_move_for_finished_game():
    engine = ComputerEngine.__new__(ComputerEngine)
    board = chess.Board("7k/6Q1/6K1/8/8/8/8/8 b - - 0 1")

    assert board.is_game_over()
    assert engine.get_best_move(board) is None


def test_find_engine_in_pyinstaller_bundle(monkeypatch, tmp_path):
    import sys

    bundle_dir = tmp_path / "bundle"
    engine_path = bundle_dir / "assets" / "stockfish"
    engine_path.parent.mkdir(parents=True)
    engine_path.write_text("fake engine")

    monkeypatch.setattr(sys, "_MEIPASS", str(bundle_dir), raising=False)
    monkeypatch.setattr(
        "app.engine.stockfish_engine.shutil.which",
        lambda name: None,
    )

    assert ComputerEngine.find_engine() == str(engine_path)


def test_find_engine_in_macos_app_resources(monkeypatch, tmp_path):
    import sys

    executable_dir = tmp_path / "JD_Chess.app" / "Contents" / "MacOS"
    executable_dir.mkdir(parents=True)

    engine_path = (
        tmp_path / "JD_Chess.app" / "Contents"
        / "Resources" / "assets" / "stockfish"
    )
    engine_path.parent.mkdir(parents=True)
    engine_path.write_text("fake engine")

    monkeypatch.setattr(sys, "executable", str(executable_dir / "JD_Chess"))
    monkeypatch.delattr(sys, "_MEIPASS", raising=False)

    # Prevent this test from finding Stockfish installed on the host Mac.
    monkeypatch.setattr(
        "app.engine.stockfish_engine.shutil.which",
        lambda name: None,
    )
    monkeypatch.setattr(
        "app.engine.stockfish_engine.os.path.isfile",
        lambda path: str(path) == str(engine_path),
    )

    assert ComputerEngine.find_engine() == str(engine_path)


def test_engine_cancel_search_safe():
    engine = ComputerEngine.__new__(ComputerEngine)
    engine.engine = None
    engine._searching = False
    # cancel_search when not searching or engine is None should execute cleanly without raising
    engine.cancel_search()

    engine._searching = True
    engine.cancel_search()
    assert True
