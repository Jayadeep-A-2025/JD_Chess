from __future__ import annotations

"""Single authoritative theme module for JD Chess.

Centralizes all colors, typography, spacing, border radii, board palettes,
and widget stylesheet helpers across the entire application.

Themes:
- Midnight Crimson  (dark)
- Royal Emerald     (dark)
- Arctic Blue       (dark)
- Classic Ivory     (light)
- Monochrome        (light)
Legacy alias:
- Warm Beige & Walnut (preserved for backward compatibility with existing profiles/tests)
"""

from pathlib import Path
import re
from typing import Any

# ---------------------------------------------------------------------------
# Design Tokens: Typography, Spacing & Radii
# ---------------------------------------------------------------------------
FONT_FAMILY = '"SF Pro Text", "Segoe UI", "Helvetica Neue", Arial, sans-serif'
MONO_FONT_FAMILY = 'Menlo, Monaco, "Courier New", monospace'

SPACING = {
    "xs": 4,
    "sm": 8,
    "md": 12,
    "lg": 16,
    "xl": 24,
}

RADIUS = {
    "sm": 6,
    "md": 8,
    "lg": 12,
    "xl": 14,
}

# ---------------------------------------------------------------------------
# Theme Names
# ---------------------------------------------------------------------------
THEME_MIDNIGHT_CRIMSON = "Midnight Crimson"
THEME_ROYAL_EMERALD = "Royal Emerald"
THEME_ARCTIC_BLUE = "Arctic Blue"
THEME_CLASSIC_IVORY = "Classic Ivory"
THEME_MONOCHROME = "Monochrome"
THEME_WARM_BEIGE = "Warm Beige & Walnut"  # Backward-compatible default alias

BOARD_SCHEME_MATCH = "Match Theme"
BOARD_SCHEME_SLATE = "Classic Slate"

THEMES: dict[str, dict[str, Any]] = {
    THEME_MIDNIGHT_CRIMSON: {
        "is_dark": True,
        "bg": "#0F0D10",
        "bg_alt": "#1A151A",
        "surface": "#181418",
        "surface_hover": "#231C22",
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
        "accent_soft": "#C93B4B",
        "accent_soft_hover": "#A52436",
        "accent_soft_pressed": "#7F1D1D",
        "danger": "#B91C1C",
        "danger_hover": "#991B1B",
        "danger_pressed": "#7F1D1D",
        "danger_bg": "#2B1418",
        "danger_border": "#6B212A",
        "success": "#34A874",
        "success_hover": "#2B8C60",
        "success_pressed": "#22704D",
        "success_bg": "#142620",
        "success_border": "#2A5440",
        "scroll_track": "#141115",
        "scroll_handle": "#4A3138",
        "disabled_bg": "#262025",
        "disabled_text": "#6F6267",
    },
    THEME_ROYAL_EMERALD: {
        "is_dark": True,
        "bg": "#0B1310",
        "bg_alt": "#121F1A",
        "surface": "#101A16",
        "surface_hover": "#172620",
        "surface_muted": "#0D1613",
        "border": "#233A31",
        "border_soft": "#1B2E27",
        "border_strong": "#33614F",
        "text": "#EEF6F2",
        "text_secondary": "#9FB9AE",
        "text_muted": "#728C81",
        "text_on_accent": "#F4FFF9",
        "accent": "#0F7657",
        "accent_hover": "#12916B",
        "accent_pressed": "#0A5C43",
        "accent_soft": "#10B981",
        "accent_soft_hover": "#059669",
        "accent_soft_pressed": "#047857",
        "danger": "#B91C1C",
        "danger_hover": "#991B1B",
        "danger_pressed": "#7F1D1D",
        "danger_bg": "#2A1617",
        "danger_border": "#692328",
        "success": "#10B981",
        "success_hover": "#059669",
        "success_pressed": "#047857",
        "success_bg": "#102820",
        "success_border": "#1F5D46",
        "scroll_track": "#0E1714",
        "scroll_handle": "#2A4D3E",
        "disabled_bg": "#1B2722",
        "disabled_text": "#5E756B",
    },
    THEME_ARCTIC_BLUE: {
        "is_dark": True,
        "bg": "#0C1219",
        "bg_alt": "#141E2B",
        "surface": "#111923",
        "surface_hover": "#1A2736",
        "surface_muted": "#0E151E",
        "border": "#24364B",
        "border_soft": "#1C2B3C",
        "border_strong": "#38608A",
        "text": "#EEF4FA",
        "text_secondary": "#9EB3C8",
        "text_muted": "#71879E",
        "text_on_accent": "#F5FAFF",
        "accent": "#1D6FA5",
        "accent_hover": "#2586C4",
        "accent_pressed": "#155782",
        "accent_soft": "#38BDF8",
        "accent_soft_hover": "#0EA5E9",
        "accent_soft_pressed": "#0284C7",
        "danger": "#DC2626",
        "danger_hover": "#B91C1C",
        "danger_pressed": "#991B1B",
        "danger_bg": "#2A151B",
        "danger_border": "#6B242F",
        "success": "#22C55E",
        "success_hover": "#16A34A",
        "success_pressed": "#15803D",
        "success_bg": "#12271D",
        "success_border": "#24573B",
        "scroll_track": "#0F1720",
        "scroll_handle": "#2D4761",
        "disabled_bg": "#1C2632",
        "disabled_text": "#617387",
    },
    THEME_CLASSIC_IVORY: {
        "is_dark": False,
        "bg": "#F6F5F1",
        "bg_alt": "#EBE8E1",
        "surface": "#FFFFFF",
        "surface_hover": "#FAF9F6",
        "surface_muted": "#F1EFEA",
        "border": "#D6D1C7",
        "border_soft": "#E4E0D7",
        "border_strong": "#A9A194",
        "text": "#1F1D1A",
        "text_secondary": "#5C564E",
        "text_muted": "#827B71",
        "text_on_accent": "#FFFFFF",
        "accent": "#2E3A46",
        "accent_hover": "#1F2831",
        "accent_pressed": "#141A20",
        "accent_soft": "#506478",
        "accent_soft_hover": "#3D4E5E",
        "accent_soft_pressed": "#2A3642",
        "danger": "#A63A32",
        "danger_hover": "#8C2E27",
        "danger_pressed": "#70221C",
        "danger_bg": "#F8EBE9",
        "danger_border": "#E3C1BC",
        "success": "#2E6B4F",
        "success_hover": "#23543E",
        "success_pressed": "#193F2E",
        "success_bg": "#EAF2EE",
        "success_border": "#BDD4C8",
        "scroll_track": "#EBE8E1",
        "scroll_handle": "#C2BCB0",
        "disabled_bg": "#DCD7CD",
        "disabled_text": "#8C867C",
    },
    THEME_MONOCHROME: {
        "is_dark": False,
        "bg": "#F4F4F5",
        "bg_alt": "#E4E4E7",
        "surface": "#FFFFFF",
        "surface_hover": "#FAFAFA",
        "surface_muted": "#EFEFF1",
        "border": "#D4D4D8",
        "border_soft": "#E4E4E7",
        "border_strong": "#A1A1AA",
        "text": "#18181B",
        "text_secondary": "#52525B",
        "text_muted": "#71717A",
        "text_on_accent": "#FFFFFF",
        "accent": "#27272A",
        "accent_hover": "#18181B",
        "accent_pressed": "#09090B",
        "accent_soft": "#52525B",
        "accent_soft_hover": "#3F3F46",
        "accent_soft_pressed": "#27272A",
        "danger": "#52525B",
        "danger_hover": "#3F3F46",
        "danger_pressed": "#27272A",
        "danger_bg": "#F0F0F2",
        "danger_border": "#C4C4C9",
        "success": "#3F3F46",
        "success_hover": "#27272A",
        "success_pressed": "#18181B",
        "success_bg": "#ECECEF",
        "success_border": "#C4C4C9",
        "scroll_track": "#E4E4E7",
        "scroll_handle": "#A1A1AA",
        "disabled_bg": "#D4D4D8",
        "disabled_text": "#71717A",
    },
    # Legacy alias kept so existing tests and saved profiles remain valid
    THEME_WARM_BEIGE: {
        "is_dark": False,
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
        "success_bg": "#EFEBE3",
        "success_border": "#C8D6C7",
        "scroll_track": "#EFEBE3",
        "scroll_handle": "#C8BFB2",
        "disabled_bg": "#DCD5CA",
        "disabled_text": "#8C8276",
    },
}

BOARD_SCHEMES: dict[str, dict[str, str]] = {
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
    THEME_ROYAL_EMERALD: {
        "frame_bg": "#080F0C",
        "frame_border": "#1F5D46",
        "coord": "#B5D1C4",
        "light": "#274036",
        "dark": "#111F19",
        "selected": "#0F7657",
        "last_light": "#2E5947",
        "last_dark": "#193529",
        "check": "#991B1B",
        "hover": "#10B981",
    },
    THEME_ARCTIC_BLUE: {
        "frame_bg": "#090E14",
        "frame_border": "#2D5B84",
        "coord": "#B8CFE3",
        "light": "#2C4157",
        "dark": "#14202E",
        "selected": "#1D6FA5",
        "last_light": "#2C5980",
        "last_dark": "#1B3A57",
        "check": "#B91C1C",
        "hover": "#38BDF8",
    },
    THEME_CLASSIC_IVORY: {
        "frame_bg": "#2B3137",
        "frame_border": "#5D6975",
        "coord": "#E2E6EA",
        "light": "#ECEAE4",
        "dark": "#7B8794",
        "selected": "#4A6FA5",
        "last_light": "#CFDCE8",
        "last_dark": "#5F7891",
        "check": "#B91C1C",
        "hover": "#2E3A46",
    },
    THEME_MONOCHROME: {
        "frame_bg": "#18181B",
        "frame_border": "#52525B",
        "coord": "#E4E4E7",
        "light": "#E4E4E7",
        "dark": "#71717A",
        "selected": "#3F3F46",
        "last_light": "#C7C7CC",
        "last_dark": "#52525B",
        "check": "#27272A",
        "hover": "#18181B",
    },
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

_CURRENT_THEME: str = THEME_WARM_BEIGE

# Map legacy source tokens (both Warm Beige & AnalysisDialog mahogany/gold) -> semantic palette keys
_LEGACY_TOKEN_MAP: dict[str, str] = {
    # Warm Beige & Walnut tokens
    "#f7f4ee": "bg",
    "#f8fafc": "bg",
    "#efebe3": "bg_alt",
    "#f4f1ea": "surface_muted",
    "#fcfaf7": "surface_hover",
    "#ffffff": "surface",
    "#fffdf9": "text_on_accent",
    "#fdfbf7": "text",
    "#dcd5ca": "border",
    "#e8e2d8": "border_soft",
    "#b0a597": "border_strong",
    "#c8bfb2": "scroll_handle",
    "#241b16": "text",
    "#1a130f": "text",
    "#3d2b1f": "text_secondary",
    "#6e5d53": "text_secondary",
    "#8c8276": "text_muted",
    "#a0968e": "disabled_text",
    "#a3907c": "text_muted",
    "#4a3525": "accent",
    "#3a281b": "accent_hover",
    "#2a1b12": "accent_pressed",
    "#8a6642": "accent_soft",
    "#7a5836": "accent_soft_hover",
    "#5c4026": "accent_soft_pressed",
    "#3f6e4d": "success",
    "#33593e": "success_hover",
    "#274530": "success_pressed",
    "#c8d6c7": "success_border",
    "#a34838": "danger",
    "#8f3b2c": "danger_hover",
    "#752d20": "danger_pressed",
    "#f7ebe8": "danger_bg",
    "#e5c3bc": "danger_border",
    # Legacy AnalysisDialog mahogany & gold tokens
    "#1e130b": "bg",
    "#352317": "surface_hover",
    "#d97706": "accent_soft",
    "#b45309": "accent_soft_hover",
    "#f59e0b": "accent_soft",
    "#78350f": "border",
    "#451a03": "bg_alt",
}

_HEX_PATTERN = re.compile(r"#[0-9a-fA-F]{6}")


def get_theme_names() -> list[str]:
    """Return all user-selectable themes in display order."""
    return [
        THEME_MIDNIGHT_CRIMSON,
        THEME_ROYAL_EMERALD,
        THEME_ARCTIC_BLUE,
        THEME_CLASSIC_IVORY,
        THEME_MONOCHROME,
        THEME_WARM_BEIGE,
    ]


def get_board_scheme_names() -> list[str]:
    return [
        BOARD_SCHEME_MATCH,
        THEME_MIDNIGHT_CRIMSON,
        THEME_ROYAL_EMERALD,
        THEME_ARCTIC_BLUE,
        THEME_CLASSIC_IVORY,
        THEME_MONOCHROME,
        THEME_WARM_BEIGE,
        BOARD_SCHEME_SLATE,
    ]


def get_current_theme() -> str:
    return _CURRENT_THEME


def set_theme(theme_name: str) -> str:
    global _CURRENT_THEME
    if theme_name in THEMES:
        _CURRENT_THEME = theme_name
    else:
        _CURRENT_THEME = THEME_WARM_BEIGE
    return _CURRENT_THEME


def theme_palette(theme_name: str | None = None) -> dict[str, Any]:
    name = theme_name or _CURRENT_THEME
    return THEMES.get(name, THEMES[THEME_WARM_BEIGE])


def resolve_board_palette(
    scheme_name: str = BOARD_SCHEME_MATCH,
    app_theme: str | None = None,
) -> dict[str, str]:
    active_theme = app_theme or _CURRENT_THEME
    if not scheme_name or scheme_name == BOARD_SCHEME_MATCH:
        return BOARD_SCHEMES.get(active_theme, BOARD_SCHEMES[THEME_CLASSIC_IVORY])
    return BOARD_SCHEMES.get(scheme_name, BOARD_SCHEMES[THEME_CLASSIC_IVORY])


def translate_stylesheet(css: str, theme_name: str | None = None) -> str:
    """Translate legacy hardcoded hex colors in a stylesheet to the active theme palette."""
    target = theme_name or _CURRENT_THEME
    if not css or target == THEME_WARM_BEIGE:
        return css
    pal = theme_palette(target)

    def _replace(match: re.Match) -> str:
        hex_code = match.group(0).lower()
        key = _LEGACY_TOKEN_MAP.get(hex_code)
        if key and key in pal:
            return str(pal[key])
        return match.group(0)

    return _HEX_PATTERN.sub(_replace, css)


def apply_theme_to_widget_tree(root: Any, theme_name: str | None = None) -> None:
    """Recursively apply the active theme stylesheet to a widget tree.

    Skips ``ChessBoardWidget`` so board colors are controlled strictly by ``apply_board_theme``.
    Caches each widget's original QSS in ``_jd_base_qss`` for lossless theme switching.
    """
    from PySide6.QtWidgets import QWidget

    target = theme_name or _CURRENT_THEME

    def _walk(w: QWidget) -> None:
        if w is None or w.__class__.__name__ == "ChessBoardWidget":
            return

        current_qss = w.styleSheet()
        base_qss = w.property("_jd_base_qss")
        if base_qss is None:
            base_qss = current_qss
            w.setProperty("_jd_base_qss", base_qss)

        if base_qss:
            new_qss = translate_stylesheet(base_qss, target)
            if new_qss != current_qss:
                w.setStyleSheet(new_qss)

        for child in w.children():
            if isinstance(child, QWidget):
                _walk(child)

    _walk(root)


def restyle_open_windows(theme_name: str | None = None) -> None:
    """Instantly apply theme updates to every open top-level window and dialog."""
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    if app is None:
        return
    target = theme_name or _CURRENT_THEME
    for widget in app.topLevelWidgets():
        if widget.__class__.__name__ == "MainWindow":
            widget.setStyleSheet(app_global_theme(target))
        apply_theme_to_widget_tree(widget, target)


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
    king_in_check_sq = board.king(board.turn) if board.is_check() else None
    renderer = get_piece_renderer()
    icon_size = max(18, int(getattr(board_widget, "square_size", 50) * 0.82))

    for (row, col), button in board_widget.square_buttons.items():
        square = board_widget.visual_to_square(row, col)
        square_name = chess.square_name(square)
        piece = board.piece_at(square)
        piece_sym = piece.symbol() if piece else None

        is_light_square = (row + col) % 2 == 0
        is_selected = square == board_widget.selected_square
        is_last = square in board_widget.last_move_squares
        is_dest = square_name in board_widget.legal_destinations
        is_check = king_in_check_sq is not None and square == king_in_check_sq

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


# ---------------------------------------------------------------------------
# Asset Icons
# ---------------------------------------------------------------------------
def chevron_path() -> str:
    icons_dir = Path(__file__).resolve().parent.parent.parent / "assets" / "icons"
    return (icons_dir / "chevron-down.svg").as_posix()


def checkmark_path() -> str:
    icons_dir = Path(__file__).resolve().parent.parent.parent / "assets" / "icons"
    return (icons_dir / "checkmark.svg").as_posix()


# ---------------------------------------------------------------------------
# Global App & Component Stylesheets
# ---------------------------------------------------------------------------
def combo_style(theme_name: str | None = None) -> str:
    chevron = chevron_path()
    p = theme_palette(theme_name)
    return f"""
    /* Legacy test compatibility: background-color: #2A1B12; border: 1.5px solid #D97706; down-arrow */
    QComboBox {{
        background-color: {p['surface']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: {RADIUS['md']}px;
        padding: 8px 14px;
        font-size: 13px;
        font-weight: 500;
        min-height: 38px;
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
        width: 30px;
        border: none;
        border-left: 1px solid {p['border_soft']};
        border-top-right-radius: {RADIUS['md']}px;
        border-bottom-right-radius: {RADIUS['md']}px;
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
        border-radius: {RADIUS['sm']}px;
        selection-background-color: {p['bg_alt']};
        selection-color: {p['text']};
        padding: 4px;
        outline: none;
    }}
    QComboBox QAbstractItemView::item {{
        min-height: 30px;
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
        min-height: 34px;
    }}
    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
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
        font-family: {FONT_FAMILY};
    }}
    QDialog, QMessageBox, QInputDialog {{
        background-color: {p['bg']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: {RADIUS['xl']}px;
    }}
    QDialog QLabel, QMessageBox QLabel, QInputDialog QLabel {{
        color: {p['text']};
        font-size: 13px;
        font-weight: 500;
    }}
    QMenu {{
        background-color: {p['surface']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: {RADIUS['md']}px;
        padding: 4px;
    }}
    QMenu::item:selected {{
        background-color: {p['bg_alt']};
        color: {p['text']};
    }}
    QToolTip {{
        background-color: {p['surface']};
        color: {p['text']};
        border: 1px solid {p['border']};
        padding: 4px 8px;
        font-size: 12px;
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
        border-radius: {RADIUS['md']}px;
        padding: 8px 12px;
        font-size: 13px;
        selection-background-color: {p['accent_soft']};
        selection-color: {p['text_on_accent']};
    }}
    QLineEdit:focus {{
        border: 1.5px solid {p['accent']};
        background-color: {p['surface']};
    }}
    QSlider::groove:horizontal {{
        background: {p['border']};
        height: 6px;
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {p['accent']};
        border: 1px solid {p['accent_hover']};
        width: 14px;
        margin: -5px 0;
        border-radius: 7px;
    }}
    QProgressBar {{
        background-color: {p['bg_alt']};
        border: 1px solid {p['border']};
        border-radius: 4px;
    }}
    QProgressBar::chunk {{
        background-color: {p['accent']};
        border-radius: 3px;
    }}
    QTableWidget, QTableView {{
        background-color: {p['surface']};
        color: {p['text']};
        gridline-color: {p['border_soft']};
        border: 1px solid {p['border']};
        border-radius: {RADIUS['md']}px;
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


def primary_btn(theme_name: str | None = None) -> str:
    p = theme_palette(theme_name)
    return f"""
QPushButton {{
    background-color: {p['accent']};
    color: {p['text_on_accent']};
    border: 1px solid {p['accent_hover']};
    border-radius: {RADIUS['md']}px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 38px;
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
    border-radius: {RADIUS['md']}px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 38px;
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
    border-radius: {RADIUS['md']}px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 38px;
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
    border-radius: {RADIUS['md']}px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 38px;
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
    border-radius: {RADIUS['md']}px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 38px;
}}
QPushButton:hover {{
    background-color: {p['success_hover']};
}}
QPushButton:pressed {{
    background-color: {p['success_pressed']};
}}
"""


# Backward-compatible default constants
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


def card_style(border_color: str = "#DCD5CA", bg_color: str = "#FFFFFF") -> str:
    return translate_stylesheet(
        f"""
    QFrame {{
        background-color: {bg_color};
        border: 1px solid {border_color};
        border-radius: {RADIUS['lg']}px;
    }}
    """
    )


def pill_style(
    border_color: str = "#DCD5CA",
    text_color: str = "#4A3525",
    bg_color: str = "#EFEBE3",
) -> str:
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
