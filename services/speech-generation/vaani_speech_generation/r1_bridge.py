"""Bridge between VAANI S2S runtime and the preserved R1 TTS scaffold archive."""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from vaani_common.offline import repo_root
from vaani_contracts.events import SpeechPlanEvent
from vaani_voice_registry import VoiceProfileRecord


@dataclass(frozen=True, slots=True)
class R1BridgeStatus:
    r1_archive_present: bool
    reconstruct_script: str
    expected_sha256: str


def inspect_r1_scaffold() -> R1BridgeStatus:
    root = repo_root()
    script = root / "services" / "speech-generation" / "tts" / "scripts" / "reconstruct_r1.py"
    sha = ""
    if script.is_file():
        for line in script.read_text(encoding="utf-8").splitlines():
            if line.startswith("EXPECTED_SHA256"):
                sha = line.split("=", 1)[1].strip().strip('"')
                break
    return R1BridgeStatus(
        r1_archive_present=script.is_file(),
        reconstruct_script=str(script.relative_to(root)),
        expected_sha256=sha,
    )


def to_r1_speech_plan_dict(event: SpeechPlanEvent, profile: VoiceProfileRecord) -> dict[str, object]:
    """Convert a VAANI S2S SpeechPlanEvent + VoiceProfileRecord into R1 TTS contract fields."""
    profile.validate_for_cloning(require_reference_file=False)
    return {
        "utterance_id": event.utterance_id,
        "source_text": event.text_chunk,
        "normalized_text": event.normalized_text,
        "model_text": f"{event.model_tag} {event.normalized_text}".strip() if event.model_tag else event.normalized_text,
        "language": event.language,
        "voice_profile_id": profile.profile_id,
        "emotion": event.emotion,
        "pause_after_sentence_ms": event.pause_after_ms,
    }


def load_r1_package_from_extracted(extracted_project_dir: str | Path) -> bool:
    """Verify an extracted R1 project directory exposes vaani_tts contracts."""
    src_dir = Path(extracted_project_dir).resolve() / "src"
    if not (src_dir / "vaani_tts" / "__init__.py").is_file():
        return False
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))
    import vaani_tts  # type: ignore[import-not-found]

    return hasattr(vaani_tts, "TTSOrchestrator")
