# MARK 38 — VAANI S2S Project Rules

These rules define the identity and repository boundary of MARK 38.

1. **Project identity:** This repository is MARK 38 — VAANI S2S (Speech-to-Speech). It is a real-time speech-to-speech interaction project.
2. **Strict MARK 39 separation:** MARK 39 — CHITRA TTS (Text-to-Speech) is a separate project and repository: https://github.com/thevloger2024/CHITRA-TTS-MODEL. Never treat VAANI and CHITRA as the same model, product, codebase, or development stream.
3. **No cross-project mixing:** Do not copy, merge, combine, or silently reuse source code, datasets, transcripts, recordings, model weights, checkpoints, embeddings, configurations, dependencies, runtime services, build artifacts, documentation, issue history, or development logs between MARK 38 and MARK 39.
4. **Repository boundary:** VAANI work belongs in this repository only. Do not modify the CHITRA repository during VAANI tasks. Any cross-repository action requires a separate, explicit owner instruction identifying both repositories and the exact permitted change.
5. **Runtime boundary:** VAANI must not depend on CHITRA as a runtime service or silently substitute CHITRA for a VAANI S2S capability. Any future integration requires a separate written owner-approved architecture decision and must preserve both projects' independent identities and release gates.
6. **VAANI scope:** VAANI owns its end-to-end S2S pipeline and its own audio input, speech understanding, turn-taking, dialogue, speech planning, and response-audio implementation. The presence of a speech-generation stage inside the S2S pipeline does not make VAANI the CHITRA TTS project.
7. **CHITRA scope:** CHITRA remains the independent MARK 39 TTS project. Its TTS-specific research, datasets, model decisions, configurations, checkpoints, tests, and release status remain under the CHITRA repository and its own rules.
8. **Evidence and status:** Do not claim a feature, trained model, voice, backend, real-time capability, or release is implemented or verified without reproducible code and test evidence in the VAANI repository.
9. **Permission and privacy:** Keep private recordings, transcripts, voice-derived artifacts, credentials, and local environment data out of public Git unless a specific item is explicitly approved for publication and all relevant rights checks pass.
10. **Preservation:** Preserve Git history and existing work. Make additive, reviewable changes; never force-push or silently rewrite project decisions.
11. **Mixed-archive rule:** Do not keep or restore a combined legacy archive containing both VAANI S2S and separate MARK 39 TTS execution assets in the active tree. Historical files may be restored only after file-level provenance and VAANI-only scope are verified.
12. **Legacy import disposition:** The mixed R3 S2S + R4/R5 TTS research import bundle was removed from the active tree on 2026-12-26. Its previous commit remains in Git history. Do not restore that bundle as active VAANI content.
13. **Voice-asset boundary:** If the same speaker/asset identifier is referenced in both projects, that identifier alone is not permission to share media. Never copy the source recording, crop, transcript, embedding, generated audio, access key, or consent record between repositories or project workspaces.
14. **Conflict resolution:** If any instruction, file, or automation appears to mix MARK 38 and MARK 39, stop that cross-project change and follow the strict separation rules above. Ask for a specific owner-approved exception before proceeding.
