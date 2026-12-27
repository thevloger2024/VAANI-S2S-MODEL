"""Multi-turn conversation context manager and ephemeral/opt-in retention store."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True, slots=True)
class TurnRecord:
    turn_id: str
    role: str  # user | assistant | tool
    text: str
    language: str
    generation_id: int
    committed: bool
    timestamp_iso: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ConversationMemory:
    """Stores strictly committed turns by default; provisional text never enters long-term context."""

    def __init__(self, *, max_turns: int = 24, persist_path: Path | None = None) -> None:
        self.max_turns = max_turns
        self.persist_path = persist_path
        self._turns: list[TurnRecord] = []
        self._provisional_user_text: str = ""

    def set_provisional_user(self, text: str) -> None:
        self._provisional_user_text = text

    def clear_provisional_user(self) -> None:
        self._provisional_user_text = ""

    def commit_turn(self, turn: TurnRecord) -> None:
        if not turn.committed:
            raise ValueError("Only committed turns may be persisted into conversation memory.")
        self._turns.append(turn)
        if len(self._turns) > self.max_turns:
            self._turns = self._turns[-self.max_turns :]
        self._provisional_user_text = ""
        if self.persist_path is not None:
            self.persist_path.parent.mkdir(parents=True, exist_ok=True)
            with self.persist_path.open("a", encoding="utf-8") as handle:
                handle.write(
                    json.dumps(
                        {
                            "turn_id": turn.turn_id,
                            "role": turn.role,
                            "text": turn.text,
                            "language": turn.language,
                            "generation_id": turn.generation_id,
                            "timestamp_iso": turn.timestamp_iso,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )

    def committed_history(self) -> list[TurnRecord]:
        return list(self._turns)

    def last_assistant_text(self) -> str:
        for turn in reversed(self._turns):
            if turn.role == "assistant":
                return turn.text
        return ""

    def delete_all(self) -> int:
        count = len(self._turns)
        self._turns.clear()
        self._provisional_user_text = ""
        if self.persist_path is not None and self.persist_path.is_file():
            self.persist_path.unlink()
        return count
