from __future__ import annotations

import sys
import time
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, Qt, QUrl
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWidgets import QAbstractButton


class SoundManager(QObject):
    """Centralized, optional sound effects for JD Chess."""

    SOUND_FILES = {
        "click": "click.wav",
        "move": "move.wav",
        "computer_move": "computer_move.wav",
        "capture": "capture.wav",
        "castle": "castle.wav",
        "check": "check.wav",
        "checkmate": "checkmate.wav",
        "game_start": "game_start.wav",
        "success": "success.wav",
        "game_over": "game_over.wav",
    }

    def __init__(
        self,
        enabled: bool = True,
        volume: float = 0.60,
        computer_enabled: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        self.enabled = bool(enabled)
        self.computer_enabled = bool(computer_enabled)
        self.volume = max(0.0, min(1.0, float(volume)))
        self.effects: dict[str, QSoundEffect] = {}
        self.last_played: str | None = None
        self.played_events: list[str] = []
        self._suppress_next_board_move: bool = False
        self._last_move_ts: float = 0.0
        self._last_move_ply: int | None = None

        # Support both development and PyInstaller builds.
        if getattr(sys, "_MEIPASS", None):
            asset_root = Path(sys._MEIPASS)
        else:
            asset_root = Path(__file__).resolve().parents[2]

        sound_dir = asset_root / "assets" / "sounds"

        for name, filename in self.SOUND_FILES.items():
            path = sound_dir / filename
            if not path.is_file():
                continue

            try:
                effect = QSoundEffect(self)
                effect.setSource(QUrl.fromLocalFile(str(path.resolve())))
                effect.setLoopCount(1)
                effect.setVolume(self.volume * (0.35 if name == "click" else 1.0))
                self.effects[name] = effect
            except Exception:
                # Audio must never prevent the chess app from starting.
                continue

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)

    def set_computer_enabled(self, enabled: bool) -> None:
        self.computer_enabled = bool(enabled)

    def set_volume(self, volume: float) -> None:
        self.volume = max(0.0, min(1.0, float(volume)))
        for name, effect in self.effects.items():
            try:
                effect.setVolume(self.volume * (0.35 if name == "click" else 1.0))
            except Exception:
                pass

    def suppress_next_move_sound(self) -> None:
        """Prevent duplicate generic move/capture sound from legacy board click call."""
        self._suppress_next_board_move = True

    def reset_move_dedup(self) -> None:
        self._last_move_ply = None
        self._suppress_next_board_move = False

    def play(self, name: str, *, is_computer: bool = False) -> bool:
        if not self.enabled or self.volume <= 0.0:
            return False

        if is_computer and not self.computer_enabled:
            return False

        if name in ("move", "capture") and self._suppress_next_board_move:
            self._suppress_next_board_move = False
            return False

        effect = self.effects.get(name)
        self.last_played = name
        self.played_events.append(name)
        if len(self.played_events) > 50:
            del self.played_events[:-50]

        if effect is not None:
            try:
                effect.play()
                return True
            except Exception:
                return False
        return False

    def play_move_event(
        self,
        *,
        ply: int,
        is_capture: bool = False,
        is_castle: bool = False,
        is_check: bool = False,
        is_checkmate: bool = False,
        is_game_over: bool = False,
        is_computer: bool = False,
    ) -> str | None:
        """Play exactly one context-appropriate sound for a completed move."""
        if self._last_move_ply == ply and (time.monotonic() - self._last_move_ts) < 0.25:
            return None

        self._last_move_ply = ply
        self._last_move_ts = time.monotonic()

        if is_checkmate:
            sound_name = "checkmate"
        elif is_game_over:
            sound_name = "game_over"
        elif is_check:
            sound_name = "check"
        elif is_castle:
            sound_name = "castle"
        elif is_capture:
            sound_name = "capture"
        elif is_computer:
            sound_name = "computer_move"
        else:
            sound_name = "move"

        played = self.play(sound_name, is_computer=is_computer)
        return sound_name if played or (self.enabled and self.volume > 0 and (not is_computer or self.computer_enabled)) else None

    def play_game_start(self) -> None:
        self.reset_move_dedup()
        self.play("game_start")

    def play_game_end(self, is_checkmate: bool = False) -> None:
        self.play("checkmate" if is_checkmate else "game_over")

    def eventFilter(self, watched, event) -> bool:
        """Play clicks for UI buttons, excluding disabled controls."""
        if not self.enabled or not isinstance(watched, QAbstractButton):
            return False

        if not watched.isEnabled():
            return False

        if event.type() == QEvent.Type.MouseButtonRelease:
            self.play("click")
        elif event.type() == QEvent.Type.KeyRelease and event.key() in (
            Qt.Key.Key_Space,
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
        ):
            self.play("click")

        return False
