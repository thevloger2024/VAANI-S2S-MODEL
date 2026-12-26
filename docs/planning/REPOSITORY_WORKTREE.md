# VAANI Planned Repository Worktree and File Tree

This is the target structure. It describes the intended ownership and location of modules; it is not a claim that the runtime code already exists. Directories are created when their milestone begins. The current repository no longer contains the mixed legacy R3 S2S + R4/R5 TTS archive in its active tree; the old commit remains in Git history. MARK 38 TTS scaffold source is versioned under services/speech-generation/tts.

    VAANI-S2S-MODEL/
    ├── README.md
    ├── MARK-38-MASTER-PLAN.md
    ├── GIT-WORKFLOW.md
    ├── CHANGELOG.md
    ├── pyproject.toml                    # created at M1 after dependency qualification
    ├── uv.lock                           # generated and committed after clean install
    ├── .python-version
    ├── .gitignore
    ├── .gitattributes
    ├── .pre-commit-config.yaml
    ├── .env.example                      # placeholders only; no secrets
    ├── LICENSE
    ├── THIRD_PARTY_NOTICES.md
    ├── SECURITY.md
    ├── configs/
    │   ├── audio/
    │   │   ├── capture.example.yaml
    │   │   ├── aec.example.yaml
    │   │   ├── vad.example.yaml
    │   │   └── playback.example.yaml
    │   ├── models/
    │   │   ├── model-registry.example.yaml
    │   │   ├── asr-profiles.yaml
    │   │   ├── llm-profiles.yaml
    │   │   ├── tts-profiles.yaml
    │   │   └── duplex-profiles.yaml
    │   ├── languages/
    │   │   ├── hi-IN.yaml
    │   │   ├── en-IN.yaml
    │   │   └── language-matrix.yaml
    │   ├── runtime/
    │   │   ├── dev.yaml
    │   │   ├── local-gpu.yaml
    │   │   ├── cpu-test.yaml
    │   │   └── offline.yaml
    │   └── policies/
    │       ├── tool-safety.yaml
    │       ├── voice-policy.yaml
    │       └── retention.yaml
    ├── apps/
    │   ├── desktop-client/
    │   │   ├── audio/
    │   │   ├── session/
    │   │   ├── ui/
    │   │   └── tests/
    │   ├── web-client/
    │   │   ├── src/audio/
    │   │   ├── src/session/
    │   │   ├── src/components/
    │   │   └── tests/
    │   └── cli/
    │       ├── commands/
    │       └── tests/
    ├── services/
    │   ├── realtime-gateway/
    │   │   ├── api/
    │   │   ├── websocket/
    │   │   ├── webrtc/
    │   │   ├── auth/
    │   │   └── tests/
    │   ├── session-manager/
    │   │   ├── state/
    │   │   ├── lifecycle/
    │   │   └── tests/
    │   ├── audio-ingress/
    │   │   ├── capture/
    │   │   ├── resample/
    │   │   ├── aec/
    │   │   ├── noise-suppression/
    │   │   ├── gain-control/
    │   │   └── tests/
    │   ├── speech-perception/
    │   │   ├── vad/
    │   │   ├── asr/
    │   │   ├── language-detection/
    │   │   ├── speaker-events/
    │   │   └── tests/
    │   ├── conversation-controller/
    │   │   ├── state-machine/
    │   │   ├── turn-taking/
    │   │   ├── interruption/
    │   │   ├── backchannel/
    │   │   └── tests/
    │   ├── cognition/
    │   │   ├── llm/
    │   │   ├── context/
    │   │   ├── memory/
    │   │   ├── response-policy/
    │   │   ├── tools/
    │   │   └── tests/
    │   ├── speech-planner/
    │   │   ├── normalization/
    │   │   ├── pronunciation/
    │   │   ├── chunking/
    │   │   ├── prosody/
    │   │   └── tests/
    │   ├── voice-registry/
    │   │   ├── profiles/
    │   │   ├── consent/
    │   │   ├── validation/
    │   │   └── tests/
    │   ├── speech-generation/
    │   │   ├── tts/
    │   │   ├── audio-decoder/
    │   │   ├── stream-assembler/
    │   │   └── tests/
    │   ├── audio-egress/
    │   │   ├── buffering/
    │   │   ├── playback/
    │   │   ├── cancellation/
    │   │   └── tests/
    │   └── native-duplex-lab/
    │       ├── moshi-adapter/
    │       ├── manushya-adapter/
    │       ├── candidate-adapters/
    │       └── tests/
    ├── packages/
    │   ├── contracts/
    │   ├── audio-core/
    │   ├── text-core/
    │   ├── model-adapters/
    │   ├── metrics/
    │   ├── logging/
    │   └── common/
    ├── models/
    │   ├── registry.yaml
    │   ├── model-card-templates/
    │   ├── manifests/
    │   └── README.md                     # weights live outside Git
    ├── data/
    │   ├── README.md
    │   ├── manifests/
    │   ├── schemas/
    │   ├── splits/
    │   └── reports/
    ├── experiments/
    │   ├── asr/
    │   ├── tts/
    │   ├── target-voice/
    │   ├── native-duplex/
    │   ├── latency/
    │   └── configs/
    ├── evaluation/
    │   ├── golden/
    │   │   ├── hindi/
    │   │   ├── hinglish/
    │   │   ├── names-numbers/
    │   │   └── accents-noise/
    │   ├── duplex/
    │   │   ├── indicfdb/
    │   │   ├── full-duplex-bench/
    │   │   └── vaani-scenarios/
    │   ├── voice-identity/
    │   ├── human-review/
    │   └── reports/
    ├── tests/
    │   ├── unit/
    │   ├── contract/
    │   ├── integration/
    │   ├── realtime/
    │   ├── regression/
    │   ├── security/
    │   └── soak/
    ├── scripts/
    │   ├── preflight/
    │   ├── model-download/
    │   ├── smoke/
    │   ├── benchmark/
    │   ├── dataset-audit/
    │   ├── release/
    │   └── recovery/
    ├── deployment/
    │   ├── docker/
    │   ├── systemd/
    │   ├── windows-wsl/
    │   ├── local/
    │   └── packaging/
    ├── docs/
    │   ├── plans/
    │   ├── architecture/
    │   ├── research/
    │   ├── environments/
    │   ├── workflows/
    │   ├── planning/
    │   ├── testing/
    │   ├── governance/
    │   ├── operations/
    │   └── decisions/
    ├── .github/
    │   ├── workflows/
    │   │   ├── lint-test.yml
    │   │   ├── security-scan.yml
    │   │   ├── model-smoke-manual.yml
    │   │   └── nightly-benchmark.yml
    │   ├── ISSUE_TEMPLATE/
    │   └── PULL_REQUEST_TEMPLATE.md
    └── research/
    └── (no combined R3 S2S + R4/R5 TTS import archive in the active tree)

## Tree rules

- Source code belongs in services/packages/apps, not notebooks.
- Notebooks are exploratory only and must export reusable code into tests/services/scripts.
- Model weights, training checkpoints, raw voice recordings, and private datasets never belong in Git.
- configs contain safe defaults and examples, never credentials.
- each service owns its tests and typed contracts.
- native-duplex experiments cannot alter the cascade release path without an ADR and regression report.
- create directories progressively; this plan is not a request to add empty placeholder files everywhere.


## VAANI TTS R1 scaffold — current tracked location

- `services/speech-generation/tts/README.md` — package ownership, reconstruction and limitations.
- `services/speech-generation/tts/r1-archive/part00.b64` through `part05.b64` — pinned source archive parts; do not edit independently.
- `services/speech-generation/tts/scripts/reconstruct_r1.py` — checksum-verified, path-safe reconstruction.
- `docs/architecture/TTS_MODEL_ARCHITECTURE.md` — design and implementation-vs-pending status.
- `.github/workflows/vaani-tts-r1-tests.yml` — CPU-only Python 3.10/3.12 contract test workflow.
