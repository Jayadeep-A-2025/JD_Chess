from __future__ import annotations

"""Automated tests for JD Chess v3.0.0 UI, Midnight Crimson Theme & Gameplay Usability Upgrade."""

import chess
import pytest
from PySide6.QtWidgets import QApplication

from app.services.history_manager import HistoryManager
from app.services.save_manager import SaveManager
from app.services.sound_manager import SoundManager
from app.services.user_profile_manager import UserProfileManager
from app.ui.main_window import MainWindow
from app.ui.settings_dialog import SettingsDialog
from app.ui.setup_screen import DIFFICULTY_DESCRIPTIONS
from app.ui.styles import (
    BOARD_SCHEME_MATCH,
    BOARD_SCHEME_SLATE,
    THEME_MIDNIGHT_CRIMSON,
    THEME_WARM_BEIGE,
    get_current_theme,
    get_theme_names,
    resolve_board_palette,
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


def test_version_is_3_0_2(qapp, tmp_path):
    assert __version__ == "3.0.2"
    win = _make_window(tmp_path)
    try:
        assert "3.0.2" in win.windowTitle()
        assert "3.0.2" in win.home_screen.footer_lbl.text()
    finally:
        win.close()


def test_midnight_crimson_board_palette_and_live_update(qapp, tmp_path):
    pal = resolve_board_palette(BOARD_SCHEME_MATCH, THEME_MIDNIGHT_CRIMSON)
    assert pal["light"].lower() == "#2e2a30"
    assert pal["dark"].lower() == "#151317"
    assert pal["selected"].lower() == "#5c1d24"
    assert pal["check"].lower() == "#991b1b"
    # Ensure no wooden/brown square colors leak in Midnight Crimson
    assert "#e8d8c4" not in str(pal).lower()
    assert "#5c3d28" not in str(pal).lower()

    win = _make_window(tmp_path)
    try:
        win.apply_theme(THEME_MIDNIGHT_CRIMSON)
        sq_css = win.board_widget.square_buttons[(0, 0)].styleSheet().lower()
        assert "#2e2a30" in sq_css
        frame_css = win.board_widget.board_frame.styleSheet().lower()
        assert "#0c0a0d" in frame_css

        # Verify custom Classic Slate board scheme overrides app theme
        win.apply_settings({"board_theme": BOARD_SCHEME_SLATE, "theme": THEME_MIDNIGHT_CRIMSON})
        assert "#cfd8dc" in win.board_widget.square_buttons[(0, 0)].styleSheet().lower()
    finally:
        set_theme(THEME_WARM_BEIGE)
        win.close()


def test_settings_dialog_and_persistence(qapp, tmp_path):
    profile_path = tmp_path / "profile.json"
    win = MainWindow(
        start_screen="home",
        save_manager=SaveManager(storage_path=tmp_path / "saves.json"),
        profile_manager=UserProfileManager(storage_path=profile_path),
        history_manager=HistoryManager(storage_path=tmp_path / "history.json"),
    )
    try:
        assert hasattr(win.home_screen, "settings_btn")
        new_settings = {
            "theme": THEME_MIDNIGHT_CRIMSON,
            "board_theme": BOARD_SCHEME_MATCH,
            "sound_enabled": False,
            "sound_volume": 35,
            "computer_sound_enabled": False,
            "highlight_legal_moves": False,
            "beginner_assistance": False,
            "preferred_difficulty": "Medium",
        }
        dlg = SettingsDialog(new_settings, parent=win)
        assert dlg.get_settings() == new_settings

        win.apply_settings(new_settings)
        reloaded = UserProfileManager(storage_path=profile_path).get_profile()
        assert reloaded.theme == THEME_MIDNIGHT_CRIMSON
        assert reloaded.sound_enabled is False
        assert reloaded.sound_volume == 35
        assert reloaded.computer_sound_enabled is False
        assert reloaded.highlight_legal_moves is False
        assert reloaded.beginner_assistance is False
        assert reloaded.preferred_difficulty == "Medium"
        assert win.game_screen.hint_button.isHidden()
        assert win.setup_screen.difficulty_combo.currentText() == "Medium"
    finally:
        set_theme(THEME_WARM_BEIGE)
        win.close()


def test_sound_manager_events_volume_and_dedup(qapp):
    sm = SoundManager(enabled=True, volume=0.5, computer_enabled=True)
    for key in ("move", "computer_move", "capture", "castle", "check", "checkmate", "game_start", "game_over"):
        assert key in sm.SOUND_FILES

    # Move event deduplication for same ply
    s1 = sm.play_move_event(ply=1, is_computer=False)
    s2 = sm.play_move_event(ply=1, is_computer=False)
    assert s1 == "move"
    assert s2 is None

    # Computer move sound disabled independently
    sm.set_computer_enabled(False)
    assert sm.play_move_event(ply=2, is_computer=True) is None
    assert sm.play_move_event(ply=3, is_capture=True, is_computer=False) == "capture"

    # Volume clamping and master toggle
    sm.set_volume(1.5)
    assert sm.volume == 1.0
    sm.set_enabled(False)
    assert sm.play("move") is False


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
