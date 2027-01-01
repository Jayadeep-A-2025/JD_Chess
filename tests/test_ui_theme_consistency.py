from __future__ import annotations

"""UI & theme consistency tests across all JD Chess screens and dialogs."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from app.services.history_manager import HistoryManager
from app.services.save_manager import SaveManager
from app.services.user_profile_manager import UserProfileManager
from app.ui.analysis_dialog import AnalysisDialog
from app.ui.game_over_dialog import GameOverDialog
from app.ui.main_window import MainWindow
from app.ui.save_slots_dialog import SaveSlotsDialog
from app.ui.settings_dialog import SettingsDialog
from app.ui.styles import (
    THEME_ARCTIC_BLUE,
    THEME_CLASSIC_IVORY,
    THEME_MIDNIGHT_CRIMSON,
    THEME_MONOCHROME,
    THEME_ROYAL_EMERALD,
    THEME_WARM_BEIGE,
    get_current_theme,
    get_theme_names,
    resolve_board_palette,
    set_theme,
)

FIVE_THEMES = (
    THEME_MIDNIGHT_CRIMSON,
    THEME_ROYAL_EMERALD,
    THEME_ARCTIC_BLUE,
    THEME_CLASSIC_IVORY,
    THEME_MONOCHROME,
)

LEGACY_WOOD_TOKENS = ("#1e130b", "#2a1b12", "#d97706", "#e8d8c4", "#5c3d28")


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


def test_all_five_themes_switch_and_have_no_wood_leaks(qapp, tmp_path):
    available = get_theme_names()
    for t in FIVE_THEMES:
        assert t in available

    win = _make_window(tmp_path)
    try:
        # Switch through all 5 themes on the main screen
        for t in FIVE_THEMES:
            win.home_screen.theme_combo.setCurrentText(t)
            assert get_current_theme() == t
            assert win.profile_manager.get_theme() == t

            # Check board palette has zero leftover wood colors for non-legacy themes
            pal = resolve_board_palette("Match Theme", t)
            pal_str = str(pal).lower()
            for tok in LEGACY_WOOD_TOKENS:
                assert tok not in pal_str, f"Wood token {tok} leaked in {t} board palette"

        # Verify AnalysisDialog follows Midnight Crimson (no leftover mahogany/gold)
        win.apply_theme(THEME_MIDNIGHT_CRIMSON)
        dlg = AnalysisDialog(["e2e4", "e7e5"], ["e4", "e5"], "White", None, parent=win)
        try:
            qss = dlg.styleSheet().lower()
            assert "#1e130b" not in qss
            assert "#0f0d10" in qss
        finally:
            dlg.close()

        # Verify dialogs render cleanly in Midnight Crimson and Classic Ivory
        for t in (THEME_MIDNIGHT_CRIMSON, THEME_CLASSIC_IVORY):
            win.apply_theme(t)
            sd = SettingsDialog({"theme": t}, parent=win)
            go = GameOverDialog("win", "Checkmate!", 10, "Play vs Computer", "White", "Easy", parent=win)
            sv = SaveSlotsDialog(win.save_manager, mode=SaveSlotsDialog.MODE_CONTINUE, parent=win)
            sd.close()
            go.close()
            sv.close()
    finally:
        set_theme(THEME_WARM_BEIGE)
        win.close()


def test_home_screen_continue_card_visibility_and_quick_modes(qapp, tmp_path):
    win = _make_window(tmp_path)
    try:
        # No saves yet -> Continue Game card hidden
        assert win.save_manager.active_save_count() == 0
        assert win.home_screen.continue_game_card.isHidden()

        # Play Computer / Two Players quick mode navigation
        win.home_screen.two_players_clicked.emit()
        assert win.setup_screen.mode_combo.currentText() == win.LOCAL_MODE
        win.home_screen.play_computer_clicked.emit()
        assert win.setup_screen.mode_combo.currentText() == win.COMPUTER_MODE

        # Adding a save reveals Continue Game card
        win.save_manager.save_game(
            slot_id=1,
            game_mode=win.LOCAL_MODE,
            player_color="White",
            difficulty="Medium",
            moves=["e2e4"],
            fen="rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            turn="Black",
            status_text="Turn: Black",
        )
        win.home_screen.update_save_status()
        assert not win.home_screen.continue_game_card.isHidden()
    finally:
        win.close()


def test_offscreen_screenshots_crimson_and_ivory(qapp, tmp_path):
    shot_dir = Path("/Users/aparna/.gemini/antigravity/brain/7600bdc9-5dfc-43c8-9f5d-d96a2735ae7a/scratch/ui_shots")
    shot_dir.mkdir(parents=True, exist_ok=True)
    win = _make_window(tmp_path)
    try:
        for theme_slug, theme_name in (("crimson", THEME_MIDNIGHT_CRIMSON), ("ivory", THEME_CLASSIC_IVORY)):
            win.apply_theme(theme_name)
            win.resize(1060, 750)
            for name, nav in (
                ("home", win.navigate_to_home),
                ("setup", win.navigate_to_setup),
                ("game", win.navigate_to_game),
                ("learn", win.navigate_to_learn),
                ("history", win.navigate_to_history),
            ):
                nav()
                qapp.processEvents()
                pix = win.grab()
                out = shot_dir / f"{theme_slug}_{name}.png"
                assert pix.save(str(out)), f"Failed to save {out}"
                assert out.stat().st_size > 1000
    finally:
        set_theme(THEME_WARM_BEIGE)
        win.close()
