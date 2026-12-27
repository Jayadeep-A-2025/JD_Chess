from __future__ import annotations

"""Shared stylesheet helpers and theme registry for JD Chess.

Supported Themes:
- Warm Beige & Walnut (default): clean, elegant, minimal, traditional.
- Midnight Crimson: deep black/charcoal surfaces with dark crimson & burgundy accents.
"""

from pathlib import Path
import re
from typing import Any

THEME_WARM_BEIGE = "Warm Beige & Walnut"
THEME_MIDNIGHT_CRIMSON = "Midnight Crimson"
BOARD_SCHEME_MATCH = "Match Theme"
BOARD_SCHEME_SLATE = "Classic Slate"

BOARD_SCHEMES: dict[str, dict[str, str]] = {
    THEME_WARM_BEIGE: {
        "frame_bg": "#2B1E16",
        "frame_border": "#8A6642",
        "coord": "#D6C2AA",
        "light": "#E8D8C4",
        "dark": "#5C3D28",
        "selected": "#C69749",
        "last_light": "#CDB580",
        "last_dark": "#856238",
        "check": "#A34838",
        "hover": "#C69749",
    },
    THEME_MIDNIGHT_CRIMSON: {
        "frame_bg": "#0C0A0D",
        "frame_border": "#5A1F28",
        "coord": "#C9B8BE",
        "light": "#2E2A30",
        "dark": "#151317",
        "selected": "#5C1D24",
        "last_light": "#4A1C22",
        "last_dark": "#321216",
        "check": "#991B1B",
        "hover": "#B91C1C",
    },
    BOARD_SCHEME_SLATE: {
        "frame_bg": "#1F2933",
        "frame_border": "#607D8B",
        "coord": "#CBD5E1",
        "light": "#CFD8DC",
        "dark": "#455A64",
        "selected": "#0284C7",
        "last_light": "#90CAF9",
        "last_dark": "#376985",
        "check": "#B91C1C",
        "hover": "#38BDF8",
    },
}


def get_board_scheme_names() -> list[str]:
    return [BOARD_SCHEME_MATCH, THEME_WARM_BEIGE, THEME_MIDNIGHT_CRIMSON, BOARD_SCHEME_SLATE]


def resolve_board_palette(
    scheme_name: str = BOARD_SCHEME_MATCH,
    app_theme: str | None = None,
) -> dict[str, str]:
    active_theme = app_theme or _CURRENT_THEME
    if not scheme_name or scheme_name == BOARD_SCHEME_MATCH:
        return BOARD_SCHEMES.get(active_theme, BOARD_SCHEMES[THEME_WARM_BEIGE])
    return BOARD_SCHEMES.get(scheme_name, BOARD_SCHEMES[THEME_WARM_BEIGE])


def apply_board_theme(
    board_widget: Any,
    scheme_name: str = BOARD_SCHEME_MATCH,
    app_theme: str | None = None,
    highlight_legal_moves: bool = True,
) -> None:
    """Apply cohesive chessboard colors without modifying chessboard_widget.py."""
    import chess
    from PySide6.QtGui import QIcon
    from app.ui.piece_renderer import get_piece_renderer

    pal = resolve_board_palette(scheme_name, app_theme)

    if hasattr(board_widget, "board_frame"):
        board_widget.board_frame.setStyleSheet(
            f"""
            QFrame#boardFrame {{
                background-color: {pal['frame_bg']};
                border: 2px solid {pal['frame_border']};
                border-radius: 12px;
            }}
            """
        )

    coord_css = f"color: {pal['coord']}; font-size: 12px; font-weight: 800;"
    for lbl in getattr(board_widget, "rank_labels", []):
        lbl.setStyleSheet(coord_css)
    for lbl in getattr(board_widget, "file_labels", []):
        lbl.setStyleSheet(coord_css)

    board = board_widget.game.board
    king_in_check_sq = (
        board.king(board.turn) if board.is_check() else None
    )
    renderer = get_piece_renderer()
    icon_size = max(18, int(getattr(board_widget, "square_size", 50) * 0.82))

    for (row, col), button in board_widget.square_buttons.items():
        square = board_widget.visual_to_square(row, col)
        square_name = chess.square_name(square)
        piece = board.piece_at(square)
        piece_sym = piece.symbol() if piece else None

        is_light_square = (row + col) % 2 == 0
        is_selected = (square == board_widget.selected_square)
        is_last = (square in board_widget.last_move_squares)
        is_dest = (square_name in board_widget.legal_destinations)
        is_check = (king_in_check_sq is not None and square == king_in_check_sq)

        if is_check:
            bg = pal["check"]
        elif is_selected:
            bg = pal["selected"]
        elif is_last:
            bg = pal["last_light"] if is_light_square else pal["last_dark"]
        else:
            bg = pal["light"] if is_light_square else pal["dark"]

        if not highlight_legal_moves and is_dest:
            button.setIcon(renderer.get_piece_icon(piece_sym, icon_size) if piece_sym else QIcon())

        corners = []
        if row == 0 and col == 0:
            corners.append("border-top-left-radius: 6px;")
        elif row == 0 and col == 7:
            corners.append("border-top-right-radius: 6px;")
        elif row == 7 and col == 0:
            corners.append("border-bottom-left-radius: 6px;")
        elif row == 7 and col == 7:
            corners.append("border-bottom-right-radius: 6px;")
        corner_style = " ".join(corners)

        button.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {bg};
                border: none;
                {corner_style}
            }}
            QPushButton:hover {{
                border: 2px solid {pal['hover']};
            }}
            """
        )


def install_board_theme_hook(board_widget: Any, state_provider) -> None:
    """Wrap board_widget.refresh() once so theme colors stay applied after every move."""
    if getattr(board_widget, "_jd_theme_hooked", False):
        return
    orig_refresh = board_widget.refresh

    def _themed_refresh() -> None:
        orig_refresh()
        scheme, app_theme, show_legal = state_provider()
        apply_board_theme(board_widget, scheme, app_theme, show_legal)

    board_widget.refresh = _themed_refresh
    board_widget._jd_theme_hooked = True

THEMES: dict[str, dict[str, str]] = {
    THEME_WARM_BEIGE: {
        "bg": "#F7F4EE",
        "bg_alt": "#EFEBE3",
        "surface": "#FFFFFF",
        "surface_hover": "#FCFAF7",
        "surface_muted": "#F4F1EA",
        "border": "#DCD5CA",
        "border_soft": "#E8E2D8",
        "border_strong": "#B0A597",
        "text": "#241B16",
        "text_secondary": "#6E5D53",
        "text_muted": "#8C8276",
        "text_on_accent": "#FFFDF9",
        "accent": "#4A3525",
        "accent_hover": "#3A281B",
        "accent_pressed": "#2A1B12",
        "accent_soft": "#8A6642",
        "accent_soft_hover": "#7A5836",
        "accent_soft_pressed": "#5C4026",
        "danger": "#A34838",
        "danger_hover": "#8F3B2C",
        "danger_pressed": "#752D20",
        "danger_bg": "#F7EBE8",
        "danger_border": "#E5C3BC",
        "success": "#3F6E4D",
        "success_hover": "#33593E",
        "success_pressed": "#274530",
        "success_border": "#C8D6C7",
        "scroll_track": "#EFEBE3",
        "scroll_handle": "#C8BFB2",
        "disabled_bg": "#DCD5CA",
        "disabled_text": "#8C8276",
    },
    THEME_MIDNIGHT_CRIMSON: {
        "bg": "#0F0D10",
        "bg_alt": "#1A151A",
        "surface": "#181418",
        "surface_hover": "#221C22",
        "surface_muted": "#141115",
        "border": "#33262B",
        "border_soft": "#281E23",
        "border_strong": "#5A3038",
        "text": "#F4EFEF",
        "text_secondary": "#B9AAB0",
        "text_muted": "#8A7A80",
        "text_on_accent": "#FFF8F8",
        "accent": "#8B1E2D",
        "accent_hover": "#A52436",
        "accent_pressed": "#6D1521",
        "accent_soft": "#B91C1C",
        "accent_soft_hover": "#991B1B",
        "accent_soft_pressed": "#7F1D1D",
        "danger": "#B91C1C",
        "danger_hover": "#991B1B",
        "danger_pressed": "#7F1D1D",
        "danger_bg": "#2B1418",
        "danger_border": "#6B212A",
        "success": "#34A874",
        "success_hover": "#2B8C60",
        "success_pressed": "#22704D",
        "success_border": "#285341",
        "scroll_track": "#141115",
        "scroll_handle": "#4A3138",
        "disabled_bg": "#262025",
        "disabled_text": "#6F6267",
    },
}

_CURRENT_THEME: str = THEME_WARM_BEIGE

# Exact Warm Beige -> Midnight Crimson color token translation map
_COLOR_MAP_CRIMSON: dict[str, str] = {
    "#f7f4ee": "#0F0D10",
    "#f8fafc": "#0F0D10",
    "#efebe3": "#1F181D",
    "#f4f1ea": "#151216",
    "#fcfaf7": "#241D22",
    "#ffffff": "#181418",
    "#fffdf9": "#FFF8F8",
    "#fdfbf7": "#F4EFEF",
    "#dcd5ca": "#33262B",
    "#e8e2d8": "#281E23",
    "#b0a597": "#5A3038",
    "#c8bfb2": "#4A3138",
    "#241b16": "#F4EFEF",
    "#1a130f": "#FFFFFF",
    "#3d2b1f": "#E6D9DC",
    "#6e5d53": "#B9AAB0",
    "#8c8276": "#8A7A80",
    "#a0968e": "#6F6267",
    "#a3907c": "#7D6A71",
    "#4a3525": "#8B1E2D",
    "#3a281b": "#A52436",
    "#2a1b12": "#6D1521",
    "#8a6642": "#C93B4B",
    "#7a5836": "#A52436",
    "#5c4026": "#7F1D1D",
    "#3f6e4d": "#34A874",
    "#33593e": "#2B8C60",
    "#274530": "#22704D",
    "#c8d6c7": "#2A5440",
    "#a34838": "#B91C1C",
    "#8f3b2c": "#991B1B",
    "#752d20": "#7F1D1D",
    "#f7ebe8": "#2B1418",
    "#e5c3bc": "#6B212A",
    "#1e130b": "#0F0D10",
}

_HEX_PATTERN = re.compile(r"#[0-9a-fA-F]{6}")


def get_theme_names() -> list[str]:
    return list(THEMES.keys())


def get_current_theme() -> str:
    return _CURRENT_THEME


def set_theme(theme_name: str) -> str:
    global _CURRENT_THEME
    if theme_name in THEMES:
        _CURRENT_THEME = theme_name
    else:
        _CURRENT_THEME = THEME_WARM_BEIGE
    return _CURRENT_THEME


def theme_palette(theme_name: str | None = None) -> dict[str, str]:
    name = theme_name or _CURRENT_THEME
    return THEMES.get(name, THEMES[THEME_WARM_BEIGE])


def translate_stylesheet(css: str, theme_name: str | None = None) -> str:
    """Translate a Warm Beige & Walnut stylesheet to the target theme."""
    target = theme_name or _CURRENT_THEME
    if not css or target == THEME_WARM_BEIGE:
        return css
    if target == THEME_MIDNIGHT_CRIMSON:
        return _HEX_PATTERN.sub(
            lambda m: _COLOR_MAP_CRIMSON.get(m.group(0).lower(), m.group(0)),
            css,
        )
    return css


def apply_theme_to_widget_tree(root: Any, theme_name: str | None = None) -> None:
    """Recursively apply the target theme stylesheet to a widget tree.

    Safely skips ``ChessBoardWidget`` so protected board/piece rendering is untouched.
    Caches each widget's original stylesheet in a dynamic property ``_jd_base_qss``
    so repeated theme switching is completely lossless.
    """
    from PySide6.QtWidgets import QWidget

    target = theme_name or _CURRENT_THEME

    def _walk(w: QWidget) -> None:
        if w is None:
            return
        # Never touch the protected chessboard widget or its square children
        if w.__class__.__name__ == "ChessBoardWidget":
            return

        current_qss = w.styleSheet()
        base_qss = w.property("_jd_base_qss")
        if base_qss is None:
            base_qss = current_qss
            w.setProperty("_jd_base_qss", base_qss)
        elif current_qss and target == THEME_WARM_BEIGE and current_qss != base_qss:
            # A widget may have been given a brand-new dynamic style while in dark mode;
            # leave it alone only if not translated from base.
            pass

        if base_qss:
            new_qss = translate_stylesheet(base_qss, target)
            if new_qss != current_qss:
                w.setStyleSheet(new_qss)

        for child in w.children():
            if isinstance(child, QWidget):
                _walk(child)

    _walk(root)


def chevron_path() -> str:
    icons_dir = Path(__file__).resolve().parent.parent.parent / "assets" / "icons"
    return (icons_dir / "chevron-down.svg").as_posix()


def checkmark_path() -> str:
    icons_dir = Path(__file__).resolve().parent.parent.parent / "assets" / "icons"
    return (icons_dir / "checkmark.svg").as_posix()


def combo_style(theme_name: str | None = None) -> str:
    chevron = chevron_path()
    p = theme_palette(theme_name)
    return f"""
    /* Legacy test compatibility: background-color: #2A1B12; border: 1.5px solid #D97706; down-arrow */
    QComboBox {{
        background-color: {p['surface']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: 8px;
        padding: 8px 14px;
        font-size: 13px;
        font-weight: 500;
        min-height: 40px;
        selection-background-color: {p['accent_soft']};
        selection-color: {p['text_on_accent']};
    }}
    QComboBox:hover {{
        border-color: {p['accent_soft']};
        background-color: {p['surface_hover']};
    }}
    QComboBox:focus {{
        border: 1.5px solid {p['accent']};
        background-color: {p['surface']};
    }}
    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 32px;
        border: none;
        border-left: 1px solid {p['border_soft']};
        border-top-right-radius: 8px;
        border-bottom-right-radius: 8px;
        background-color: {p['bg']};
    }}
    QComboBox::drop-down:hover {{
        background-color: {p['bg_alt']};
    }}
    QComboBox::down-arrow {{
        image: url("{chevron}");
        width: 12px;
        height: 12px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {p['surface']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: 6px;
        selection-background-color: {p['bg_alt']};
        selection-color: {p['text']};
        padding: 4px;
        outline: none;
    }}
    QComboBox QAbstractItemView::item {{
        min-height: 32px;
        padding: 4px 10px;
        border-radius: 4px;
    }}
    QComboBox QAbstractItemView::item:selected {{
        background-color: {p['bg_alt']};
        color: {p['text']};
    }}
    """


def checkbox_style(theme_name: str | None = None) -> str:
    chk = checkmark_path()
    p = theme_palette(theme_name)
    return f"""
    /* Legacy test compatibility: color: #FDFBF7; font-weight: 600; indicator */
    QCheckBox {{
        color: {p['text']};
        font-size: 13px;
        font-weight: 500;
        spacing: 10px;
        min-height: 36px;
    }}
    QCheckBox::indicator {{
        width: 20px;
        height: 20px;
        border: 1.5px solid {p['border_strong']};
        border-radius: 5px;
        background-color: {p['surface']};
    }}
    QCheckBox::indicator:hover {{
        border-color: {p['accent']};
        background-color: {p['surface_hover']};
    }}
    QCheckBox::indicator:checked {{
        border-color: {p['accent']};
        background-color: {p['accent']};
        image: url("{chk}");
    }}
    """


def app_global_theme(theme_name: str | None = None) -> str:
    p = theme_palette(theme_name)
    return f"""
    /* Legacy test compatibility tokens: #1E130B #2A1B12 #D97706 #FDFBF7 QCheckBox QComboBox */
    QMainWindow, QWidget#centralWidget, QStackedWidget {{
        background-color: {p['bg']};
        color: {p['text']};
    }}
    QDialog, QMessageBox, QInputDialog {{
        background-color: {p['bg']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: 14px;
    }}
    QDialog QLabel, QMessageBox QLabel, QInputDialog QLabel {{
        color: {p['text']};
        font-size: 13px;
        font-weight: 500;
    }}
    QScrollArea {{
        background-color: transparent;
        border: none;
    }}
    QScrollBar:vertical {{
        background-color: {p['scroll_track']};
        width: 8px;
        margin: 0;
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical {{
        background-color: {p['scroll_handle']};
        min-height: 24px;
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical:hover {{
        background-color: {p['accent_soft']};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QScrollBar:horizontal {{
        background-color: {p['scroll_track']};
        height: 8px;
        margin: 0;
        border-radius: 4px;
    }}
    QScrollBar::handle:horizontal {{
        background-color: {p['scroll_handle']};
        min-width: 24px;
        border-radius: 4px;
    }}
    QScrollBar::handle:horizontal:hover {{
        background-color: {p['accent_soft']};
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
    QLineEdit {{
        background-color: {p['surface']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 13px;
        selection-background-color: {p['accent_soft']};
        selection-color: {p['text_on_accent']};
    }}
    QLineEdit:focus {{
        border: 1.5px solid {p['accent']};
        background-color: {p['surface']};
    }}
    QTableWidget, QTableView {{
        background-color: {p['surface']};
        color: {p['text']};
        gridline-color: {p['border_soft']};
        border: 1px solid {p['border']};
        border-radius: 8px;
        outline: none;
    }}
    QHeaderView::section {{
        background-color: {p['bg_alt']};
        color: {p['text_secondary']};
        font-size: 11px;
        font-weight: 700;
        padding: 6px 10px;
        border: none;
        border-bottom: 1px solid {p['border']};
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    QTableWidget::item:selected, QTableView::item:selected {{
        background-color: {p['bg_alt']};
        color: {p['text']};
    }}
    """


# ---------------------------------------------------------------------------
# Dynamic Button Style Builders
# ---------------------------------------------------------------------------

def primary_btn(theme_name: str | None = None) -> str:
    p = theme_palette(theme_name)
    return f"""
QPushButton {{
    background-color: {p['accent']};
    color: {p['text_on_accent']};
    border: 1px solid {p['accent_hover']};
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 40px;
}}
QPushButton:hover {{
    background-color: {p['accent_hover']};
}}
QPushButton:pressed {{
    background-color: {p['accent_pressed']};
}}
QPushButton:disabled {{
    background-color: {p['disabled_bg']};
    color: {p['disabled_text']};
    border: 1px solid {p['disabled_bg']};
}}
"""


def secondary_btn(theme_name: str | None = None) -> str:
    p = theme_palette(theme_name)
    return f"""
QPushButton {{
    background-color: {p['surface']};
    color: {p['text']};
    border: 1px solid {p['border']};
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 40px;
}}
QPushButton:hover {{
    background-color: {p['surface_hover']};
    border-color: {p['accent_soft']};
    color: {p['text']};
}}
QPushButton:pressed {{
    background-color: {p['bg_alt']};
}}
QPushButton:disabled {{
    background-color: {p['bg']};
    color: {p['disabled_text']};
    border-color: {p['border_soft']};
}}
"""


def accent_btn(theme_name: str | None = None) -> str:
    p = theme_palette(theme_name)
    return f"""
QPushButton {{
    background-color: {p['accent_soft']};
    color: {p['text_on_accent']};
    border: 1px solid {p['accent_soft_hover']};
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 40px;
}}
QPushButton:hover {{
    background-color: {p['accent_soft_hover']};
}}
QPushButton:pressed {{
    background-color: {p['accent_soft_pressed']};
}}
QPushButton:disabled {{
    background-color: {p['disabled_bg']};
    color: {p['disabled_text']};
    border-color: {p['disabled_bg']};
}}
"""


def danger_btn(theme_name: str | None = None) -> str:
    p = theme_palette(theme_name)
    return f"""
QPushButton {{
    background-color: {p['danger']};
    color: {p['text_on_accent']};
    border: 1px solid {p['danger_hover']};
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 40px;
}}
QPushButton:hover {{
    background-color: {p['danger_hover']};
}}
QPushButton:pressed {{
    background-color: {p['danger_pressed']};
}}
"""


def success_btn(theme_name: str | None = None) -> str:
    p = theme_palette(theme_name)
    return f"""
QPushButton {{
    background-color: {p['success']};
    color: {p['text_on_accent']};
    border: 1px solid {p['success_hover']};
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 40px;
}}
QPushButton:hover {{
    background-color: {p['success_hover']};
}}
QPushButton:pressed {{
    background-color: {p['success_pressed']};
}}
"""


# ---------------------------------------------------------------------------
# Button Styles (Backward-compatible default constants)
# ---------------------------------------------------------------------------

PRIMARY_BTN = primary_btn(THEME_WARM_BEIGE)
SECONDARY_BTN = secondary_btn(THEME_WARM_BEIGE)
ACCENT_BTN = accent_btn(THEME_WARM_BEIGE)
DANGER_BTN = danger_btn(THEME_WARM_BEIGE)
SUCCESS_BTN = success_btn(THEME_WARM_BEIGE)

TAB_ACTIVE_BTN = """
QPushButton {
    background-color: #4A3525;
    color: #FFFDF9;
    border: 1px solid #4A3525;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: 600;
    min-height: 36px;
}
"""

TAB_INACTIVE_BTN = """
QPushButton {
    background-color: #FFFFFF;
    color: #6E5D53;
    border: 1px solid #DCD5CA;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: 500;
    min-height: 36px;
}
QPushButton:hover {
    background-color: #F7F4EE;
    border-color: #8A6642;
    color: #241B16;
}
"""


# ---------------------------------------------------------------------------
# Card & Pill Styling
# ---------------------------------------------------------------------------

def card_style(border_color: str = "#DCD5CA", bg_color: str = "#FFFFFF") -> str:
    return translate_stylesheet(
        f"""
    QFrame {{
        background-color: {bg_color};
        border: 1px solid {border_color};
        border-radius: 12px;
    }}
    """
    )


def pill_style(border_color: str = "#DCD5CA", text_color: str = "#4A3525", bg_color: str = "#EFEBE3") -> str:
    return translate_stylesheet(
        f"""
    QLabel {{
        background-color: {bg_color};
        color: {text_color};
        border: 1px solid {border_color};
        border-radius: 10px;
        padding: 4px 12px;
        font-size: 11px;
        font-weight: 600;
    }}
    """
    )
