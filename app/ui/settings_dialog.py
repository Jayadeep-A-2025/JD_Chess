from __future__ import annotations

"""Main menu Settings dialog for theme, board colours, audio, and gameplay assistance."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QStyleFactory,
    QVBoxLayout,
    QWidget,
)

from app.ui.styles import (
    PRIMARY_BTN,
    SECONDARY_BTN,
    apply_theme_to_widget_tree,
    checkbox_style,
    combo_style,
    get_board_scheme_names,
    get_theme_names,
)


class SettingsDialog(QDialog):
    """Unified settings dialog accessible from the Home Screen before starting a match."""

    settings_applied = Signal(dict)

    def __init__(self, current_settings: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("JD Chess — Settings")
        self.setModal(True)
        self.setMinimumWidth(420)
        self.setMaximumWidth(520)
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
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        title = QLabel("Preferences & Settings")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #241B16;")
        layout.addWidget(title)

        desc = QLabel("Customize your appearance, chessboard colors, audio, and gameplay assistance.")
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 12px; color: #6E5D53;")
        layout.addWidget(desc)

        cb_css = combo_style()
        chk_css = checkbox_style()

        def _section(text: str) -> QLabel:
            lbl = QLabel(text)
            lbl.setStyleSheet("font-size: 11px; font-weight: 700; color: #6E5D53; letter-spacing: 0.7px; margin-top: 4px;")
            return lbl

        def _label(text: str) -> QLabel:
            lbl = QLabel(text)
            lbl.setStyleSheet("font-size: 12px; font-weight: 600; color: #241B16;")
            return lbl

        # --- Appearance ---
        layout.addWidget(_section("APPEARANCE"))
        layout.addWidget(_label("Application Theme"))
        self.theme_combo = QComboBox()
        self.theme_combo.setStyle(QStyleFactory.create("Fusion"))
        self.theme_combo.addItems(get_theme_names())
        self.theme_combo.setCurrentText(current_settings.get("theme", get_theme_names()[0]))
        self.theme_combo.setStyleSheet(cb_css)
        layout.addWidget(self.theme_combo)

        layout.addWidget(_label("Chessboard Colour Scheme"))
        self.board_theme_combo = QComboBox()
        self.board_theme_combo.setStyle(QStyleFactory.create("Fusion"))
        self.board_theme_combo.addItems(get_board_scheme_names())
        self.board_theme_combo.setCurrentText(current_settings.get("board_theme", "Match Theme"))
        self.board_theme_combo.setStyleSheet(cb_css)
        layout.addWidget(self.board_theme_combo)

        # --- Audio ---
        layout.addWidget(_section("AUDIO & SOUND EFFECTS"))
        self.sound_checkbox = QCheckBox("Sound Effects (Master ON/OFF)")
        self.sound_checkbox.setChecked(bool(current_settings.get("sound_enabled", True)))
        self.sound_checkbox.setStyleSheet(chk_css)
        layout.addWidget(self.sound_checkbox)

        vol_row = QHBoxLayout()
        vol_row.addWidget(_label("Move Sound Volume"))
        self.volume_value_lbl = QLabel(f"{int(current_settings.get('sound_volume', 60))}%")
        self.volume_value_lbl.setStyleSheet("font-size: 12px; font-weight: 600; color: #6E5D53;")
        vol_row.addStretch(1)
        vol_row.addWidget(self.volume_value_lbl)
        layout.addLayout(vol_row)

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(int(current_settings.get("sound_volume", 60)))
        self.volume_slider.valueChanged.connect(lambda v: self.volume_value_lbl.setText(f"{v}%"))
        layout.addWidget(self.volume_slider)

        self.computer_sound_checkbox = QCheckBox("Computer Move Sounds")
        self.computer_sound_checkbox.setChecked(bool(current_settings.get("computer_sound_enabled", True)))
        self.computer_sound_checkbox.setStyleSheet(chk_css)
        layout.addWidget(self.computer_sound_checkbox)

        # --- Gameplay ---
        layout.addWidget(_section("GAMEPLAY & ASSISTANCE"))
        self.legal_moves_checkbox = QCheckBox("Highlight Legal Moves & Captures")
        self.legal_moves_checkbox.setChecked(bool(current_settings.get("highlight_legal_moves", True)))
        self.legal_moves_checkbox.setStyleSheet(chk_css)
        layout.addWidget(self.legal_moves_checkbox)

        self.assist_checkbox = QCheckBox("Beginner Assistance (Show Move Hints)")
        self.assist_checkbox.setChecked(bool(current_settings.get("beginner_assistance", True)))
        self.assist_checkbox.setStyleSheet(chk_css)
        layout.addWidget(self.assist_checkbox)

        layout.addWidget(_label("Preferred Computer Difficulty"))
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.setStyle(QStyleFactory.create("Fusion"))
        self.difficulty_combo.addItems(["Novice", "Beginner", "Easy", "Medium", "Hard"])
        self.difficulty_combo.setCurrentText(current_settings.get("preferred_difficulty", "Novice"))
        self.difficulty_combo.setStyleSheet(cb_css)
        layout.addWidget(self.difficulty_combo)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setStyleSheet("color: #E8E2D8; margin-top: 4px;")
        layout.addWidget(div)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.addStretch(1)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.setStyleSheet(SECONDARY_BTN)
        self.cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(self.cancel_btn)

        self.save_btn = QPushButton("Save Settings")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setStyleSheet(PRIMARY_BTN)
        self.save_btn.clicked.connect(self._on_save)
        btn_row.addWidget(self.save_btn)

        layout.addLayout(btn_row)
        apply_theme_to_widget_tree(self)

    def get_settings(self) -> dict:
        return {
            "theme": self.theme_combo.currentText(),
            "board_theme": self.board_theme_combo.currentText(),
            "sound_enabled": self.sound_checkbox.isChecked(),
            "sound_volume": self.volume_slider.value(),
            "computer_sound_enabled": self.computer_sound_checkbox.isChecked(),
            "highlight_legal_moves": self.legal_moves_checkbox.isChecked(),
            "beginner_assistance": self.assist_checkbox.isChecked(),
            "preferred_difficulty": self.difficulty_combo.currentText(),
        }

    def _on_save(self) -> None:
        self.settings_applied.emit(self.get_settings())
        self.accept()
