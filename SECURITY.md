# Security Policy — MARK 38 VAANI S2S

## Local-first and voice-safety posture

- **Default bind address:** `127.0.0.1` only. Never bind to `0.0.0.0` without explicit configuration, authentication, origin controls, and a threat-model review.
- **No secrets, model weights, or private voice media in Git:** Run `python3 scripts/preflight/repo_boundary_audit.py` before pushing.
- **Fail-closed voice registry:** No cloning or synthesis runs without `permission.verified == true`, a private `permission.record_id`, `synthetic_speech` in `allowed_purposes`, non-revoked/non-expired status, and matching reference audio SHA-256.
- **No voice cloning on Manushya-7B:** Enforced in code by `Manushya7BAdapter`.
- **No tool execution from provisional speech:** Tool calls are rejected unless sourced from committed turns and authorized/confirmed for high-impact actions.
- **Offline enforcement:** Model adapters set `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` before importing ML libraries and fail closed when local artifacts are missing.
- **Log redaction:** Raw audio payloads, API keys, tokens, and secrets are automatically redacted by `vaani_logging`.

## Reporting vulnerabilities

Do not publish private recordings, keys, tokens, or personal transcripts in public issues. Open a private report directly with the repository owner (`thevloger2024`).
