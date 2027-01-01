from __future__ import annotations

"""Window 1: Main Home Menu with User Profile, companion CM, and 4 primary options.
Redesigned in Warm Beige & Walnut theme: clean, elegant, minimal, and traditional.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStyleFactory,
    QVBoxLayout,
    QWidget,
)

from app.services.curriculum import get_curriculum
from app.services.history_manager import HistoryManager
from app.services.save_manager import SaveManager
from app.services.user_profile_manager import UserProfileManager
from app.ui.styles import (
    PRIMARY_BTN,
    SECONDARY_BTN,
    THEME_MIDNIGHT_CRIMSON,
    THEME_WARM_BEIGE,
    apply_theme_to_widget_tree,
    combo_style,
    get_current_theme,
    get_theme_names,
)
from app.version import __version__


class EditUsernameDialog(QDialog):
    """Refined, traditional dialog to edit custom username styled in Warm Beige & Walnut."""

    def __init__(self, current_name: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Change Username")
        self.setModal(True)
        self.setMinimumWidth(320)
        self.setMaximumWidth(420)
        self.setStyleSheet(
            """
            QDialog {
                background-color: #F7F4EE;
                color: #241B16;
                border: 1px solid #DCD5CA;
                border-radius: 12px;
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Edit Player Name")
        title.setStyleSheet("font-size: 16px; font-weight: 700; color: #241B16;")
        layout.addWidget(title)

        desc = QLabel("Enter your username for companion CM dialogues and match records:")
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 12px; color: #6E5D53; font-weight: 400;")
        layout.addWidget(desc)

        self.input_field = QLineEdit()
        self.input_field.setText(current_name)
        self.input_field.selectAll()
        self.input_field.setMinimumHeight(40)
        self.input_field.setStyleSheet(
            """
            QLineEdit {
                background-color: #FFFFFF;
                color: #241B16;
                border: 1px solid #DCD5CA;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                font-weight: 500;
            }
            QLineEdit:focus {
                border: 1.5px solid #4A3525;
            }
            """
        )
        layout.addWidget(self.input_field)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.setMinimumHeight(38)
        self.cancel_btn.setStyleSheet(SECONDARY_BTN)
        self.cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(self.cancel_btn)

        self.save_btn = QPushButton("Save Name")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setMinimumHeight(38)
        self.save_btn.setStyleSheet(PRIMARY_BTN)
        self.save_btn.clicked.connect(self.accept)
        btn_row.addWidget(self.save_btn)

        self.cancel_button = self.cancel_btn
        self.save_button = self.save_btn

        layout.addLayout(btn_row)
        apply_theme_to_widget_tree(self)

    def get_username(self) -> str:
        username = self.input_field.text().strip()
        return username if username else "Grandmaster"


class HomeScreen(QWidget):
    """Main Home Menu with User Profile, companion CM, and 4 main options."""

    new_game_clicked = Signal()
    play_computer_clicked = Signal()
    two_players_clicked = Signal()
    continue_game_clicked = Signal()
    learn_chess_clicked = Signal()
    history_clicked = Signal()
    username_changed = Signal(str)
    theme_changed = Signal(str)
    settings_clicked = Signal()

    def __init__(
        self,
        save_manager: SaveManager,
        profile_manager: UserProfileManager | None = None,
        history_manager: HistoryManager | None = None,
        engine_ready: bool = True,
        engine_path: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.save_manager = save_manager
        self.profile_manager = profile_manager or UserProfileManager()
        self.history_manager = history_manager or HistoryManager()
        self.engine_ready = engine_ready
        self.engine_path = engine_path
        self._is_mobile_grid = False

        self.setStyleSheet("QWidget { background-color: #F7F4EE; color: #241B16; }")

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Scroll area wrapping all home content for small screen / mobile adaptability
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setStyleSheet("QScrollArea { background-color: #F7F4EE; border: none; }")
        self.scroll_area.viewport().setStyleSheet("background-color: #F7F4EE;")

        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background-color: #F7F4EE;")
        self.main_layout = QVBoxLayout(self.scroll_content)
        self.main_layout.setContentsMargins(28, 16, 28, 20)
        self.main_layout.setSpacing(12)

        # -------------------------------------------------------------
        # TOP BAR: Slim profile chip + Theme selector + Settings
        # -------------------------------------------------------------
        self.profile_card = self._build_profile_card()
        self.main_layout.addWidget(self.profile_card)

        # Vertically centred container that widens cleanly with the window
        self.main_layout.addStretch(1)

        self.center_container = QWidget()
        self.center_container.setStyleSheet("background: transparent;")
        self.center_container.setMaximumWidth(1100)
        self.center_container.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
        )
        self.center_layout = QVBoxLayout(self.center_container)
        self.center_layout.setContentsMargins(0, 0, 0, 0)
        self.center_layout.setSpacing(18)

        # HERO HEADER: App Title, subtle CM greeting, and Status Pill
        self.hero_layout = QVBoxLayout()
        self.hero_layout.setSpacing(6)
        self.hero_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title_lbl = QLabel("♔  JD CHESS  ♛")
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl.setStyleSheet(
            "font-size: 32px; font-weight: 800; color: #241B16; letter-spacing: 3px;"
        )
        self.hero_layout.addWidget(self.title_lbl)

        self.sub_lbl = QLabel("A Classical Desktop Chess Studio & Companion")
        self.sub_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sub_lbl.setStyleSheet("font-size: 13px; color: #6E5D53; font-weight: 500;")
        self.hero_layout.addWidget(self.sub_lbl)

        # Subtle one-line CM greeting below the title
        self.cm_greeting_lbl = QLabel()
        self.cm_greeting_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cm_greeting_lbl.setWordWrap(True)
        self.cm_greeting_lbl.setStyleSheet(
            "font-size: 12px; color: #8C8276; font-weight: 400; margin-top: 2px;"
        )
        self.hero_layout.addWidget(self.cm_greeting_lbl)

        # Small Engine Status Pill with clear spacing before the cards
        self.hero_layout.addSpacing(6)
        self.engine_badge = QLabel()
        self.engine_badge.setObjectName("engineStatusPill")
        self.engine_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.set_engine_status(self.engine_ready, self.engine_path)
        self.hero_layout.addWidget(self.engine_badge, 0, Qt.AlignmentFlag.AlignCenter)
        self.hero_layout.addSpacing(6)

        self.center_layout.addLayout(self.hero_layout)

        # -------------------------------------------------------------
        # 4 PRIMARY CHOICES (Equal-size responsive 2x2 Grid)
        # -------------------------------------------------------------
        self.grid = QGridLayout()
        self.grid.setSpacing(16)

        # 1. PLAY COMPUTER (also keeps homeNewGameBtn id for backward compatibility)
        self.new_game_card = self._create_card(
            title_text="Play Computer",
            desc_text="Challenge the AI across Beginner, Easy, Medium, and Hard levels with hints & takebacks.",
            btn_text="New Game →",
            btn_id="homeNewGameBtn",
            badge_text="AI Match",
            badge_color=("#4A3525", "#EFEBE3", "#DCD5CA"),
            on_click=self.play_computer_clicked.emit,
            is_primary=True,
        )

        # 2. TWO PLAYERS (local pass-and-play)
        self.two_players_card = self._create_card(
            title_text="Two Players",
            desc_text="Play a classic local match on one screen with full rules, castling, and move history.",
            btn_text="Play Local →",
            btn_id="homeTwoPlayersBtn",
            badge_text="Local 2P",
            badge_color=("#4A3525", "#EFEBE3", "#DCD5CA"),
            on_click=self.two_players_clicked.emit,
            is_primary=False,
        )

        # 3. CONTINUE GAME (shown prominently when at least one save exists)
        self.continue_game_card, self.save_status_badge, self.continue_btn = (
            self._create_continue_card()
        )

        # 4. ACADEMY (Learn Chess with CM)
        self.learn_card, self.learn_badge = self._create_learn_card()

        # 5. MATCH HISTORY & RATING
        self.history_card, self.history_badge = self._create_history_card()

        self._apply_grid_layout(is_mobile=False)
        self.center_layout.addLayout(self.grid)

        # FOOTER INFO
        self.footer_lbl = QLabel(
            f"JD Chess v{__version__} • AI Companion CM • 3 Active Save Slots • Offline Match Analysis & Elo Rating"
        )
        self.footer_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer_lbl.setWordWrap(True)
        self.footer_lbl.setStyleSheet("font-size: 11px; color: #8C8276; font-weight: 500; margin-top: 4px;")
        self.center_layout.addWidget(self.footer_lbl)

        # Wrap in an HBox so center_container expands smoothly up to 1100px and stays centred
        center_row = QHBoxLayout()
        center_row.setContentsMargins(0, 0, 0, 0)
        center_row.addStretch(0)
        center_row.addWidget(self.center_container, 1)
        center_row.addStretch(0)
        self.main_layout.addLayout(center_row)
        self.main_layout.addStretch(1)

        self.scroll_area.setWidget(self.scroll_content)
        root_layout.addWidget(self.scroll_area)

        self.update_save_status()
        self.update_profile_ui()

    # -------------------------------------------------------------
    # Responsive Grid Layout for Mobile & Desktop
    # -------------------------------------------------------------
    def _apply_grid_layout(self, is_mobile: bool) -> None:
        """Dynamically re-layout primary cards into 1 column (mobile) or equal 2x2 (desktop)."""
        while self.grid.count():
            self.grid.takeAt(0)

        for col in range(2):
            self.grid.setColumnStretch(col, 0)
        for row in range(6):
            self.grid.setRowStretch(row, 0)

        has_save = self.save_manager.active_save_count() > 0
        cards = [self.new_game_card, self.two_players_card, self.learn_card]
        if has_save:
            cards.append(self.continue_game_card)
        cards.append(self.history_card)

        self.continue_game_card.setVisible(has_save)

        if is_mobile:
            self.grid.setColumnStretch(0, 1)
            for idx, card in enumerate(cards):
                self.grid.addWidget(card, idx, 0)
                self.grid.setRowStretch(idx, 1)
        else:
            self.grid.setColumnStretch(0, 1)
            self.grid.setColumnStretch(1, 1)
            for idx, card in enumerate(cards):
                r, c = idx // 2, idx % 2
                self.grid.addWidget(card, r, c)
                self.grid.setRowStretch(r, 1)

        self._is_mobile_grid = is_mobile
        self._grid_columns = 1 if is_mobile else 2

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        w = self.width()
        h = self.height()
        should_be_mobile = (w < 640)
        if should_be_mobile != self._is_mobile_grid:
            self._apply_grid_layout(is_mobile=should_be_mobile)

        is_compact = (h < 720 or w < 760)
        if is_compact != getattr(self, "_is_compact", None):
            self._is_compact = is_compact
            if is_compact:
                self.main_layout.setContentsMargins(16, 10, 16, 12)
                self.center_layout.setSpacing(12)
                self.title_lbl.setStyleSheet(
                    "font-size: 24px; font-weight: 800; color: #241B16; letter-spacing: 2px;"
                )
                self.grid.setSpacing(12)
            else:
                self.main_layout.setContentsMargins(28, 16, 28, 20)
                self.center_layout.setSpacing(18)
                self.title_lbl.setStyleSheet(
                    "font-size: 32px; font-weight: 800; color: #241B16; letter-spacing: 3px;"
                )
                self.grid.setSpacing(16)
            apply_theme_to_widget_tree(self.title_lbl)

    # -------------------------------------------------------------
    # Slim Top Bar: single profile chip + theme combo + settings
    # -------------------------------------------------------------
    def _build_profile_card(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("homeTopBar")
        bar.setStyleSheet("QFrame#homeTopBar { background: transparent; border: none; }")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Single clickable profile chip (avatar + name, click to edit)
        self.edit_user_btn = QPushButton("👤  Grandmaster")
        self.edit_user_btn.setObjectName("homeProfileChip")
        self.edit_user_btn.setToolTip("Click to edit your player name")
        self.edit_user_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.edit_user_btn.setMinimumHeight(38)
        self.edit_user_btn.setStyleSheet(SECONDARY_BTN)
        self.edit_user_btn.clicked.connect(self._prompt_edit_username)
        layout.addWidget(self.edit_user_btn)

        # Keep username_label attribute synced for backward compatibility
        self.username_label = QLabel()
        self.username_label.setVisible(False)

        layout.addStretch(1)

        # Theme Selector wide enough for the longest theme name
        self.theme_combo = QComboBox()
        self.theme_combo.setStyle(QStyleFactory.create("Fusion"))
        self.theme_combo.setObjectName("homeThemeCombo")
        self.theme_combo.setToolTip("Switch application and board theme")
        self.theme_combo.setMinimumHeight(38)
        self.theme_combo.setMinimumWidth(210)
        self.theme_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToContents
        )
        self.theme_combo.addItems(get_theme_names())
        self.theme_combo.setCurrentText(get_current_theme())
        self.theme_combo.setStyleSheet(combo_style())
        self.theme_combo.currentTextChanged.connect(self.theme_changed.emit)
        layout.addWidget(self.theme_combo)

        # Quick Theme Switch Button (kept hidden for backward compatibility)
        self.theme_toggle_btn = QPushButton("🌙 Crimson")
        self.theme_toggle_btn.setObjectName("homeThemeToggleBtn")
        self.theme_toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_toggle_btn.setMinimumHeight(38)
        self.theme_toggle_btn.setStyleSheet(SECONDARY_BTN)
        self.theme_toggle_btn.clicked.connect(self._toggle_theme)
        self.theme_toggle_btn.setVisible(False)
        layout.addWidget(self.theme_toggle_btn)

        # Compact Settings button
        self.settings_btn = QPushButton("⚙ Settings")
        self.settings_btn.setObjectName("homeSettingsBtn")
        self.settings_btn.setToolTip("Configure theme, chessboard colors, sound effects, and gameplay preferences")
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.setMinimumHeight(38)
        self.settings_btn.setStyleSheet(SECONDARY_BTN)
        self.settings_btn.clicked.connect(self.settings_clicked.emit)
        layout.addWidget(self.settings_btn)

        return bar

    def _toggle_theme(self) -> None:
        current = get_current_theme()
        next_theme = (
            THEME_MIDNIGHT_CRIMSON
            if current == THEME_WARM_BEIGE
            else THEME_WARM_BEIGE
        )
        self.theme_changed.emit(next_theme)

    def apply_theme(self, theme_name: str) -> None:
        if hasattr(self, "theme_combo") and self.theme_combo.currentText() != theme_name:
            self.theme_combo.blockSignals(True)
            self.theme_combo.setCurrentText(theme_name)
            self.theme_combo.blockSignals(False)
        apply_theme_to_widget_tree(self, theme_name)
        if hasattr(self, "theme_toggle_btn"):
            if theme_name == THEME_MIDNIGHT_CRIMSON:
                self.theme_toggle_btn.setText("☀ Warm Beige")
            else:
                self.theme_toggle_btn.setText("🌙 Crimson")

    def _prompt_edit_username(self) -> None:
        current_name = self.profile_manager.get_username()
        dlg = EditUsernameDialog(current_name, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            new_name = dlg.get_username()
            if new_name:
                clean = self.profile_manager.set_username(new_name)
                self.update_profile_ui()
                self.username_changed.emit(clean)

    def update_profile_ui(self) -> None:
        """Update username label/chip and CM's subtle one-line greeting."""
        username = self.profile_manager.get_username()
        self.username_label.setText(username)
        if hasattr(self, "edit_user_btn"):
            self.edit_user_btn.setText(f"👤  {username}")

        # Subtle one-line greeting from CM below the title
        self.cm_greeting_lbl.setText(
            f"CM: Welcome back, {username} — ready for a match or a quick lesson?"
        )

        # Update Learn badge
        total_lessons = len(get_curriculum())
        completed = len(self.profile_manager.get_profile().completed_lessons)
        self.learn_badge.setText(f"{completed} / {total_lessons} Mastered")

        # Update History rating badge
        rating = self.history_manager.get_rating()
        self.history_badge.setText(f"⭐ {rating} Rating")

    # -------------------------------------------------------------
    # Choice Cards
    # -------------------------------------------------------------
    def _create_card(
        self,
        title_text: str,
        desc_text: str,
        btn_text: str,
        btn_id: str,
        badge_text: str,
        badge_color: tuple[str, str, str],
        on_click,
        is_primary: bool = False,
    ) -> QFrame:
        card = QFrame()
        card.setObjectName("homeCard")
        card.setStyleSheet(
            """
            QFrame#homeCard {
                background-color: #FFFFFF;
                border: 1px solid #DCD5CA;
                border-radius: 12px;
            }
            QFrame#homeCard:hover {
                border-color: #8A6642;
                background-color: #FCFAF7;
            }
            """
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        fg, bg, border = badge_color
        top_row = QHBoxLayout()
        badge = QLabel(badge_text)
        badge.setStyleSheet(
            f"font-size: 11px; font-weight: 600; color: {fg}; "
            f"background-color: {bg}; border: 1px solid {border}; "
            "border-radius: 6px; padding: 2px 8px;"
        )
        top_row.addWidget(badge)
        top_row.addStretch(1)
        layout.addLayout(top_row)

        card_title = QLabel(title_text)
        card_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #241B16;")
        layout.addWidget(card_title)

        card_desc = QLabel(desc_text)
        card_desc.setWordWrap(True)
        card_desc.setStyleSheet("font-size: 11px; color: #6E5D53; line-height: 1.35; font-weight: 400;")
        layout.addWidget(card_desc)

        layout.addStretch(1)

        btn = QPushButton(btn_text)
        btn.setObjectName(btn_id)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(44)
        if is_primary:
            btn.setStyleSheet(PRIMARY_BTN)
        else:
            btn.setStyleSheet(SECONDARY_BTN)
        btn.clicked.connect(on_click)
        layout.addWidget(btn)

        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return card

    def _create_continue_card(self) -> tuple[QFrame, QLabel, QPushButton]:
        card = QFrame()
        card.setObjectName("homeCard")
        card.setStyleSheet(
            """
            QFrame#homeCard {
                background-color: #FFFFFF;
                border: 1px solid #DCD5CA;
                border-radius: 12px;
            }
            QFrame#homeCard:hover {
                border-color: #8A6642;
                background-color: #FCFAF7;
            }
            """
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        top_row = QHBoxLayout()
        status_badge = QLabel("0 / 3 Slots")
        status_badge.setObjectName("saveStatusBadge")
        status_badge.setStyleSheet(
            "font-size: 11px; font-weight: 600; color: #4A3525; "
            "background-color: #EFEBE3; border: 1px solid #DCD5CA; "
            "border-radius: 6px; padding: 2px 8px;"
        )
        top_row.addWidget(status_badge)
        top_row.addStretch(1)
        layout.addLayout(top_row)

        card_title = QLabel("Continue Game")
        card_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #241B16;")
        layout.addWidget(card_title)

        card_desc = QLabel("Resume a saved match where you left off from one of your active slots.")
        card_desc.setWordWrap(True)
        card_desc.setStyleSheet("font-size: 11px; color: #6E5D53; line-height: 1.35; font-weight: 400;")
        layout.addWidget(card_desc)

        layout.addStretch(1)

        btn = QPushButton("Continue Game →")
        btn.setObjectName("homeContinueGameBtn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(44)
        btn.setStyleSheet(SECONDARY_BTN)
        btn.clicked.connect(self.continue_game_clicked.emit)
        layout.addWidget(btn)

        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return card, status_badge, btn

    def _create_learn_card(self) -> tuple[QFrame, QLabel]:
        card = QFrame()
        card.setObjectName("homeCard")
        card.setStyleSheet(
            """
            QFrame#homeCard {
                background-color: #FFFFFF;
                border: 1px solid #DCD5CA;
                border-radius: 12px;
            }
            QFrame#homeCard:hover {
                border-color: #8A6642;
                background-color: #FCFAF7;
            }
            """
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        top_row = QHBoxLayout()
        total_lessons = len(get_curriculum())
        badge = QLabel(f"0 / {total_lessons} Mastered")
        badge.setStyleSheet(
            "font-size: 11px; font-weight: 600; color: #3F6E4D; "
            "background-color: #EFEBE3; border: 1px solid #C8D6C7; "
            "border-radius: 6px; padding: 2px 8px;"
        )
        top_row.addWidget(badge)
        top_row.addStretch(1)
        layout.addLayout(top_row)

        card_title = QLabel("Learn Chess with CM")
        card_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #241B16;")
        layout.addWidget(card_title)

        card_desc = QLabel("Interactive lessons guided by your AI buddy CM, from piece movements to pro tactics.")
        card_desc.setWordWrap(True)
        card_desc.setStyleSheet("font-size: 11px; color: #6E5D53; line-height: 1.35; font-weight: 400;")
        layout.addWidget(card_desc)

        layout.addStretch(1)

        btn = QPushButton("Start Learning →")
        btn.setObjectName("homeLearnBtn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(44)
        btn.setStyleSheet(PRIMARY_BTN)
        btn.clicked.connect(self.learn_chess_clicked.emit)
        layout.addWidget(btn)

        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return card, badge

    def _create_history_card(self) -> tuple[QFrame, QLabel]:
        card = QFrame()
        card.setObjectName("homeCard")
        card.setStyleSheet(
            """
            QFrame#homeCard {
                background-color: #FFFFFF;
                border: 1px solid #DCD5CA;
                border-radius: 12px;
            }
            QFrame#homeCard:hover {
                border-color: #8A6642;
                background-color: #FCFAF7;
            }
            """
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        top_row = QHBoxLayout()
        badge = QLabel("⭐ 1200 Rating")
        badge.setStyleSheet(
            "font-size: 11px; font-weight: 600; color: #8A6642; "
            "background-color: #EFEBE3; border: 1px solid #DCD5CA; "
            "border-radius: 6px; padding: 2px 8px;"
        )
        top_row.addWidget(badge)
        top_row.addStretch(1)
        layout.addLayout(top_row)

        card_title = QLabel("Match History & Analytics")
        card_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #241B16;")
        layout.addWidget(card_title)

        card_desc = QLabel("Review past games, win rates, opening patterns, and track your Elo rating progression.")
        card_desc.setWordWrap(True)
        card_desc.setStyleSheet("font-size: 11px; color: #6E5D53; line-height: 1.35; font-weight: 400;")
        layout.addWidget(card_desc)

        layout.addStretch(1)

        btn = QPushButton("View History →")
        btn.setObjectName("homeHistoryBtn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(44)
        btn.setStyleSheet(SECONDARY_BTN)
        btn.clicked.connect(self.history_clicked.emit)
        layout.addWidget(btn)

        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return card, badge

    def update_save_status(self) -> None:
        """Query SaveManager and show Continue Game card only when saves exist."""
        active_count = self.save_manager.active_save_count()
        self.save_status_badge.setText(f"{active_count} / 3 Slots Active")

        if active_count > 0:
            self.continue_btn.setEnabled(True)
            self.continue_btn.setText(f"Continue Game ({active_count} Active) →")
            self.continue_btn.setStyleSheet(PRIMARY_BTN)
        else:
            self.continue_btn.setEnabled(False)
            self.continue_btn.setText("Continue Game")
            self.continue_btn.setStyleSheet(SECONDARY_BTN)

        if hasattr(self, "grid"):
            self._apply_grid_layout(self._is_mobile_grid)

    def set_engine_status(self, ready: bool, path: str | None = None) -> None:
        self.engine_ready = ready
        self.engine_path = path

        if ready:
            self.engine_badge.setText("● Computer Active")
            self.engine_badge.setStyleSheet(
                "color: #3F6E4D; background-color: #EFEBE3; "
                "border: 1px solid #C8D6C7; border-radius: 12px; "
                "font-size: 11px; font-weight: 600; padding: 4px 12px;"
            )
        else:
            self.engine_badge.setText("○ Computer Standby")
            self.engine_badge.setStyleSheet(
                "color: #8C8276; background-color: #EFEBE3; "
                "border: 1px solid #DCD5CA; border-radius: 12px; "
                "font-size: 11px; font-weight: 600; padding: 4px 12px;"
            )
