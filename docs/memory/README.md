# Repository Memory v1

Repository Memory is a small, deterministic, read-only advisory index into authoritative Git, task, and QA records. It is not a source of approval, classification, validation, requirements, or PASS reuse authority.

The catalog contains exactly five task pointers, four independently verified experiences, four active decisions, and four compact validation pointers. Every returned record is checked against its recorded Git commit/blob and the SHA-256 of the clean current authority file. Missing, dirty, changed, deleted, untracked, or Git-incomparable authority fails closed. Applicability is exact; constrained values that are absent or different are excluded. Retrieval uses exact keys only—there is no fuzzy text search, vector search, RAG, database, autonomous learning, or automatic action.

Persisted experience lifecycle values are `PROPOSED`, `VERIFIED`, `STALE`, `REQUIRES_REVALIDATION`, and `RETIRED`. Only `VERIFIED` records with accepted-task and independent-QA promotion evidence can be trusted results. Persisted decision values are `ACTIVE`, `SUPERSEDED`, and `REQUIRES_REVIEW`; only a unique, authority-valid, applicable `ACTIVE` decision can be returned. Catalog changes, including promotion or revalidation, require a separately approved task and human review. No writer or promotion command exists.

A verified experience is advisory evidence, not an executable rule. When a lesson must remain true across repository lifecycle changes, a deterministic executable invariant, such as exact task-ID resolution across both active and completed manifests, enforces it and fails closed. This distinction does not grant Repository Memory authority, automatic promotion, or permission to change requirements.

Commands, run from the repository root:

```text
python tools/memory/repository_memory.py validate --catalog docs/memory/repository_memory_v1.json --root .
python tools/memory/repository_memory.py query --catalog docs/memory/repository_memory_v1.json --query query.json --kind task --limit 3 --root .
python tools/memory/repository_memory.py failure-lookup --catalog docs/memory/repository_memory_v1.json --signature signature.json --context query.json --limit 3 --root .
python tools/memory/repository_memory.py packet --catalog docs/memory/repository_memory_v1.json --context context.json --role IMPLEMENTATION --experience-limit 3 --decision-limit 3 --task-limit 3 --validation-limit 3 --root .
```

JSON results are written to stdout and diagnostics to stderr. `VALID`, `MATCH`, and `NO_USEFUL_MATCH` exit successfully; invalid input or authority failure exits nonzero. Limits are 0 through 5 and values above 5 are rejected. Packets always carry literal-false governance capability flags and concise references, never raw logs or full manifests.
