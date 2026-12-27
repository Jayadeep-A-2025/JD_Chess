from __future__ import annotations

"""Automated tests for JD Chess v3.0.0 UI, Midnight Crimson Theme & Gameplay Usability Upgrade."""

import chess
import pytest
from PySide6.QtWidgets import QApplication

from app.services.history_manager import HistoryManager
from app.services.save_manager import SaveManager
from app.services.user_profile_manager import UserProfileManager
from app.ui.main_window import MainWindow
from app.ui.setup_screen import DIFFICULTY_DESCRIPTIONS
from app.ui.styles import (
    THEME_MIDNIGHT_CRIMSON,
    THEME_WARM_BEIGE,
    get_current_theme,
    get_theme_names,
    set_theme,
    theme_palette,
    translate_stylesheet,
)
from app.version import __version__


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def _make_window(tmp_path):
    return MainWindow(
        start_screen="home",
        save_manager=SaveManager(storage_path=tmp_path / "saves.json"),
        profile_manager=UserProfileManager(storage_path=tmp_path / "profile.json"),
        history_manager=HistoryManager(storage_path=tmp_path / "history.json"),
    )


def test_version_is_3_0_0(qapp, tmp_path):
    assert __version__ == "3.0.0"
    win = _make_window(tmp_path)
    try:
        assert "3.0.0" in win.windowTitle()
        assert "3.0.0" in win.home_screen.footer_lbl.text()
    finally:
        win.close()


def test_midnight_crimson_theme_registry_and_translation():
    names = get_theme_names()
    assert THEME_WARM_BEIGE in names
    assert THEME_MIDNIGHT_CRIMSON in names

    crimson = theme_palette(THEME_MIDNIGHT_CRIMSON)
    assert crimson["bg"] != theme_palette(THEME_WARM_BEIGE)["bg"]

    src = "QWidget { background-color: #F7F4EE; color: #241B16; border: 1px solid #4A3525; }"
    translated = translate_stylesheet(src, THEME_MIDNIGHT_CRIMSON)
    assert "#0F0D10" in translated
    assert "#F4EFEF" in translated
    assert "#8B1E2D" in translated
    # Warm beige remains untouched
    assert translate_stylesheet(src, THEME_WARM_BEIGE) == src


def test_theme_switching_and_persistence(qapp, tmp_path):
    profile_path = tmp_path / "profile.json"
    win = MainWindow(
        start_screen="home",
        save_manager=SaveManager(storage_path=tmp_path / "saves.json"),
        profile_manager=UserProfileManager(storage_path=profile_path),
        history_manager=HistoryManager(storage_path=tmp_path / "history.json"),
    )
    try:
        assert win.profile_manager.get_theme() == THEME_WARM_BEIGE
        win.apply_theme(THEME_MIDNIGHT_CRIMSON)
        assert get_current_theme() == THEME_MIDNIGHT_CRIMSON
        assert win.profile_manager.get_theme() == THEME_MIDNIGHT_CRIMSON
        assert win.setup_screen.theme_combo.currentText() == THEME_MIDNIGHT_CRIMSON
        assert "#0F0D10" in win.styleSheet()

        # Quick toggle back to Warm Beige
        win.home_screen._toggle_theme()
        assert get_current_theme() == THEME_WARM_BEIGE
        assert win.profile_manager.get_theme() == THEME_WARM_BEIGE
    finally:
        set_theme(THEME_WARM_BEIGE)
        win.close()


def test_setup_difficulty_explanations(qapp, tmp_path):
    win = _make_window(tmp_path)
    try:
        win.setup_screen.mode_combo.setCurrentText(win.COMPUTER_MODE)
        for level in ("Novice", "Easy", "Medium", "Hard"):
            win.setup_screen.difficulty_combo.setCurrentText(level)
            assert win.setup_screen.difficulty_hint.text() == DIFFICULTY_DESCRIPTIONS[level]
    finally:
        win.close()


def test_game_screen_assist_controls_and_suggest_move(qapp, tmp_path):
    win = _make_window(tmp_path)
    try:
        win.navigate_to_game()
        before_fen = win.game.board.fen()

        suggested = win.suggest_move()
        assert suggested is not None
        mv = chess.Move.from_uci(suggested)
        assert mv in win.game.board.legal_moves
        # Suggesting a move must not mutate the live board
        assert win.game.board.fen() == before_fen
        assert not win.game_screen.hint_label.isHidden()
        assert "Suggested move:" in win.game_screen.hint_label.text()

        # Thinking indicator & last computer move feedback
        win.game_screen.set_thinking_indicator(True, "● Computer (Easy) is thinking...")
        assert not win.game_screen.thinking_badge.isHidden()
        win.game_screen.set_thinking_indicator(False)
        assert win.game_screen.thinking_badge.isHidden()

        win.game_screen.set_last_computer_move("Last computer move: e5 (e7 → e5)")
        assert not win.game_screen.last_move_label.isHidden()
        assert "e5" in win.game_screen.last_move_label.text()

        # Quick restart clears hint and last computer move feedback
        win.game.make_move("e2e4")
        win.game_screen.quick_restart_clicked.emit()
        assert len(win.game.board.move_stack) == 0
        assert win.game_screen.hint_label.isHidden()
        assert win.game_screen.last_move_label.isHidden()
    finally:
        win.close()
