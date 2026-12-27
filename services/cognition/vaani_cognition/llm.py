"""Dialogue LLM protocol, offline Qwen local adapter, and deterministic CPU rule backend."""
from __future__ import annotations

import importlib.util
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from vaani_common.offline import enforce_offline_env
from vaani_contracts.errors import ErrorCode, VaaniError
from vaani_contracts.tokens import CancellationToken

from .context import TurnRecord


@dataclass(frozen=True, slots=True)
class LLMBackendStatus:
    ready: bool
    model_id: str
    offline_only: bool
    is_test_double: bool
    message: str


@dataclass(frozen=True, slots=True)
class LLMDelta:
    index: int
    text_delta: str
    committed: bool = False


@runtime_checkable
class DialogueLLMBackend(Protocol):
    def status(self) -> LLMBackendStatus: ...

    def stream_reply(
        self,
        user_text: str,
        history: list[TurnRecord],
        cancel_token: CancellationToken,
    ) -> Iterator[LLMDelta]: ...


class QwenLocalLLMAdapter:
    """Offline-only adapter for local Qwen3.5-4B (requires GPU qualification and license review)."""

    def __init__(
        self,
        *,
        model_id: str = "Qwen/Qwen3.5-4B",
        local_model_dir: str | Path | None = None,
    ) -> None:
        self.model_id = model_id
        self.local_model_dir = Path(local_model_dir) if local_model_dir else None

    def status(self) -> LLMBackendStatus:
        if importlib.util.find_spec("torch") is None or importlib.util.find_spec("transformers") is None:
            return LLMBackendStatus(
                False, self.model_id, True, False,
                "PyTorch/transformers not installed; local LLM unavailable."
            )
        if self.local_model_dir is None or not self.local_model_dir.exists():
            return LLMBackendStatus(
                False, self.model_id, True, False,
                "Local dialogue LLM weights missing; pending owner GPU download & Hindi benchmark."
            )
        return LLMBackendStatus(True, self.model_id, True, False, "Local Qwen LLM files found.")

    def stream_reply(
        self,
        user_text: str,
        history: list[TurnRecord],
        cancel_token: CancellationToken,
    ) -> Iterator[LLMDelta]:
        enforce_offline_env()
        st = self.status()
        raise VaaniError(ErrorCode.LLM_BACKEND_UNAVAILABLE, st.message, recoverable=True)


class ScriptedRuleDialogueBackend:
    """Honest deterministic Hindi/Hinglish dialogue backend for CPU-only pipeline tests."""

    MODEL_ID = "vaani/rule-dialogue-test-double"

    def status(self) -> LLMBackendStatus:
        return LLMBackendStatus(
            True, self.MODEL_ID, True, True,
            "Deterministic rule-based dialogue test-double (not a trained LLM)."
        )

    def _compose_reply(self, user_text: str, history: list[TurnRecord]) -> str:
        cleaned = user_text.strip()
        lower = cleaned.casefold()
        if any(w in lower for w in ("नमस्ते", "hello", "hi ", "namaste")) or lower == "hi":
            return "नमस्ते! मैं वाणी हूँ, आपका लोकल AI वॉइस असिस्टेंट। बताइए, क्या मदद करूँ?"
        if any(w in lower for w in ("कौन हो", "who are you", "इंसान")):
            return "मैं वाणी हूँ, एक AI वॉइस असिस्टेंट — इंसान नहीं। मैं लोकल S2S पाइपलाइन पर चल रही हूँ।"
        if any(w in lower for w in ("समय", "time", "बजे")):
            return "मैं लोकल समय टूल से जानकारी लेकर बता सकती हूँ।"
        if "रुपये" in cleaned or "₹" in cleaned or "rs" in lower:
            clean_body = cleaned.rstrip("।.!? ")
            return f"मैंने यह राशि सुनी है: {clean_body}। कृपया पुष्टि करें कि क्या यही सही है।"
        if any(w in lower for w in ("बंद", "बाय", "bye", "अलविदा")):
            return "ठीक है, जब ज़रूरत हो फिर बात कीजिए। नमस्ते!"
        clean_body = cleaned.rstrip("।.!? ")
        if history:
            return f"समझ गया। आपने कहा: {clean_body}।"
        return f"जी, मैंने सुना: {clean_body}। आगे बताइए।"

    def stream_reply(
        self,
        user_text: str,
        history: list[TurnRecord],
        cancel_token: CancellationToken,
    ) -> Iterator[LLMDelta]:
        reply = self._compose_reply(user_text, history)
        words = reply.split(" ")
        for idx, word in enumerate(words):
            cancel_token.raise_if_cancelled()
            suffix = "" if idx == len(words) - 1 else " "
            yield LLMDelta(index=idx, text_delta=word + suffix, committed=(idx == len(words) - 1))
