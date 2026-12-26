# VAANI Implementation Checklist

This checklist tracks work that must be evidenced. Checking an item in this plan is not a test result; update it only when the implementation and evidence exist.

## Requirements and environment
- [ ] User scenarios approved
- [ ] Target voice rights/consent confirmed
- [ ] Hardware preflight captured
- [ ] Clean environment install reproduced
- [ ] Dependency lock committed
- [ ] CPU tests pass
- [ ] Model cache/offline policy documented

## VAANI TTS R1 scaffold\n- [x] Modular contracts, frontend/prosody, backend interfaces and local Maya adapter scaffold packaged\n- [x] 12 CPU-only contract/architecture tests pass locally\n- [x] Repository Python 3.10/3.12 R1 CI workflow passes — run #2, SHA verification and 12 tests per interpreter\n- [ ] Clean package installation and offline adapter preflight on target machine\n- [ ] Actual local Maya inference produces a valid WAV\n- [ ] Human listening, pronunciation and target-speaker acceptance\n\n## First Hindi speech
- [ ] Standalone Hindi WAV generated
- [ ] WAV integrity report passes
- [ ] Human listening review recorded
- [ ] Model ID/hash/config captured
- [ ] Maya 2 Native Hindi inference independently tested
- [ ] TTS baseline comparison completed

## Hindi listening and reasoning
- [ ] Qwen3-ASR 0.6B offline benchmark
- [ ] Qwen3-ASR 1.7B offline benchmark
- [ ] Qwen3-ASR streaming benchmark
- [ ] IndicConformer comparison
- [ ] Hindi/Hinglish error buckets reviewed
- [ ] Local LLM Hindi multi-turn benchmark
- [ ] Response context and repetition evaluation

## Real-time conversation
- [ ] Audio capture / AEC / noise suppression tested
- [ ] VAD and adaptive endpointing tested
- [ ] ASR partial/final contract tested
- [ ] First end-to-end local voice call works
- [ ] TTS chunks are ordered and cancellable
- [ ] Barge-in stops current audio
- [ ] No stale chunks after cancellation
- [ ] Long pause and disfluency tests pass
- [ ] Backchannel policy passes human review

## Target voice
- [ ] Speaker permission documented
- [ ] Reference audio processed and protected
- [ ] Baseline voice similarity test
- [ ] Short-turn identity test
- [ ] Long-form identity test
- [ ] Hindi / Hinglish pronunciation review
- [ ] Human ABX approval
- [ ] Voice profile version lock tested

## Native duplex
- [ ] Manushya inference reproduced
- [ ] Model restrictions reviewed
- [ ] IndicFDB/FDB test report
- [ ] Reply quality and completion report
- [ ] Hardware/latency report
- [ ] Native-vs-cascade decision recorded

## Release
- [ ] Offline test
- [ ] Security scan
- [ ] License/data/voice audit
- [ ] 30-minute soak test
- [ ] Regression suite
- [ ] Rollback procedure tested
- [ ] Zero known P0/P1 defects
- [ ] Owner release approval
