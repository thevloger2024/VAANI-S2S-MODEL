# Models Directory — MARK 38 VAANI S2S

No model weights, checkpoints, tokenizers, or binary artifacts belong in Git.

- `registry.yaml` tracks approved/candidate model metadata, licenses, restrictions, and honest download/verification flags.
- `manifests/` holds pinned local verification manifests (hashes and revisions only).
- Actual model caches live outside the repository (configured via `VAANI_MODEL_CACHE_DIR`).

Verify your local cache offline with:

```bash
python3 scripts/model-download/verify_manifest.py --registry models/registry.yaml
```
