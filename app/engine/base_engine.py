from __future__ import annotations

"""Shared minimal interface for JD Chess UCI engine backends."""

from abc import ABC, abstractmethod
import chess


class BaseChessEngine(ABC):
    """Common interface implemented by MaiaEngine and ComputerEngine (Stockfish)."""

    engine_name: str = "Engine"

    @abstractmethod
    def get_best_move(self, board: chess.Board, difficulty: str = "Medium") -> str | None:
        """Return a legal UCI move string for ``board``, or ``None`` if unavailable."""

    @abstractmethod
    def cancel_search(self) -> None:
        """Attempt to abort any in-flight engine search without blocking."""

    @abstractmethod
    def close(self) -> None:
        """Safely shut down the underlying engine subprocess."""
