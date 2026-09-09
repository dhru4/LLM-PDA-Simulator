# Release Process

## Development gate

1. Orchestrator creates/maintains a task manifest for non-trivial work.
2. Research Agent completes solution design where required.
3. Orchestrator approves the design and acceptance criteria.
4. Implementation Agent implements on a feature branch/worktree and updates tests.
5. Implementation Agent runs relevant offline validation and marks the task `READY_FOR_QA`.

## QA gate

6. QA Agent independently runs required offline validation.
7. QA Agent performs required Omniverse/runtime regression, feature, and edge-case testing.
8. Any FAIL returns to the Orchestrator for classification/routing. After rework, a new QA cycle is required.
9. Only QA PASS moves the task to `QA_PASSED` and permits creation of a researcher-facing release candidate.

## Release-candidate build

For a release candidate:

10. Update `VERSION` and `CHANGELOG.md` as appropriate.
11. Keep `VERSION`, `config/extension.toml`, and runtime version constants synchronized.
12. Build only with:

```bash
python tools/build_extension.py
```

13. Generated extension ZIP must be directly importable by Omniverse/Kit; `config/extension.toml` must be
    at ZIP root.

A GitHub CI artifact created from a push/PR is a **development artifact**, not proof of Omniverse QA.

## Researcher acceptance gate

14. Orchestrator presents the QA-approved release candidate and manual acceptance steps to the researcher.
15. Researcher imports/runs the ZIP in the intended Omniverse/lab setup and accepts or rejects it.
16. Rejection returns to the Orchestrator; any resulting production change requires a new QA cycle.
17. Only researcher-accepted code may be merged/tagged as a validated release.
18. Tag validated `main` as `vX.Y.Z` only after researcher acceptance.

## Release meanings

- **Development artifact** - CI/local package; automated checks may have passed; no runtime QA claim.
- **Release candidate (RC)** - automated validation + independent Omniverse QA PASS; awaiting researcher acceptance.
- **Validated release** - RC accepted by researcher and tagged from `main`.
