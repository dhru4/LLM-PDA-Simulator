# TASK-0007 - Repository Memory v1: Verified Project Experience and Decision Memory

**Status:** USER_ACCEPTED
**Created:** 2026-09-10
**Owner:** Orchestrator
**Baseline:** accepted TASK-0002 R2, TASK-0005, and TASK-0006 at commit `200f079`

## 1. Researcher request

Create one bounded governance/harness enhancement that extends Harness Efficiency v1 with small,
deterministic, auditable, repository-native retrieval of verified historical project knowledge. Organize
retrieval aids for Task, Experience, Decision, and Validation Memory; generate bounded role-specific context
packets; support failure-signature lookup; apply version/staleness safety; and backfill only a small set of
high-value accepted lessons and decisions. Existing Git, task manifests, approved architecture, QA evidence,
researcher decisions, Pre-QA anchors, checkpoints, and CLASS A state remain authoritative.

Do not add vector search, embeddings, RAG, databases, cloud services, autonomous learning, another agent or
QA system, automatic code changes, pattern activation, PASS reuse authority, or broad historical summaries.
Do not modify simulator runtime behavior, scenes, physics, traffic, scientific semantics, HMI, AI,
participant data, TASK-0002 implementation state, or begin F1. Use Harness Efficiency v1, deterministic
Pre-QA, and independent offline QA. Do not commit or push. Stop at
`AWAITING_RESEARCHER_MEMORY_REVIEW`.

## 2. Purpose / user value

Reduce repeated repository rereading, rediscovery, broad Research work, and specialist context usage by
making a small set of verified, applicable project lessons and decisions cheaply retrievable without
creating new authority or replacing current-task evidence.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** No ACTIVE CLASS A pattern exists. The task is offline governance tooling using
standard-library/repository formats, but its schemas, authority checks, staleness behavior, retrieval keys,
packet bounds, and initial evidence-backed backfill require bounded design review before Implementation.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** governance, qa_harness-adjacent deterministic tooling, developer tests/documentation
**protected_domains:** simulator_runtime, scenes, traffic, ego/physics, HMI, AI/providers, scientific
semantics, participant_data, TASK-0002 roadmap state, CLASS A activation, Pre-QA/QA authority
**expected_file_scope:** new `docs/memory/README.md`, `docs/memory/repository_memory_v1.json`,
`docs/memory/repository_memory_v1.schema.json`, `tools/memory/repository_memory.py`,
`tests/test_repository_memory.py`, this task manifest; Orchestrator-owned
`docs/qa/pre_qa_anchors/TASK-0007-v1.json` is read-only to Implementation
**known_pattern_reused:** `None`

### In scope

- Compact schemas/records for task index, verified experiences, decisions, and validation references.
- Deterministic indexed retrieval by task/domain/path/test/failure/component/environment/version/decision.
- Bounded Research, Implementation, and QA context-packet generation.
- Fail-safe stale/version/conflict handling and informational-only authority barriers.
- Small evidence-backed backfill from accepted TASK-0001, TASK-0004, TASK-0006, and approved TASK-0002 R2.
- Standard-library CLI/API and deterministic unit/adversarial tests.

### Out of scope

- Simulator/runtime or scientific behavior; F1 or later TASK-0002 phases.
- Vector/semantic search, RAG, embeddings, databases/services, knowledge graphs, self-learning, or AI retrieval.
- Replacing or editing historical evidence, task manifests, Git history, checkpoints, baseline registry,
  CLASS A registry/activation, or accepted decisions.
- Memory-driven Research bypass, implementation/QA approval, PASS_REUSED, requirement mutation, or automatic
  application of prior solutions.

## 4. Protected baseline behavior

- Current Harness Efficiency classification, CLASS A safeguards, Pre-QA trust anchors, QA checkpointing,
  repair invalidation, evidence reuse, approval boundaries, and fail-closed behavior remain authoritative.
- Only `VERIFIED` applicable experiences may be supplied as trusted prior experience; even then they remain
  advice, not proof or authorization.
- Conflicting/stale/version-uncertain memory is excluded from trusted results and reported as
  `STALE`/`REQUIRES_REVALIDATION` as applicable.
- Retrieval is deterministic, bounded, and relevance-filtered; no full-history dump.
- No existing accepted artifact or participant data is overwritten.

## 5. Researcher-controlled decisions

- Approval of the final Repository Memory v1 design/implementation and any future backfill or schema change.
- Any change to human approval, CLASS A, QA, PASS reuse, scientific/runtime, or migration authority.
- Commit/push and authorization to begin F1.

## 6. Acceptance criteria

- [ ] AC-1 Repo-native structured Task, Experience, Decision, and Validation Memory indexes existing
  authoritative sources without becoming a competing source of truth.
- [ ] AC-2 Experience records include signature/domain/symptom/root cause/verified solution/source task and
  commit/QA reference/environment/applicability/status; only applicable `VERIFIED` entries are trusted.
- [ ] AC-3 Experience promotion cannot become VERIFIED from agent assertion alone and preserves required
  independent QA/researcher-acceptance boundaries.
- [ ] AC-4 Decision records are concise, source-linked, status-aware, and support supersession without copying
  TASK-0002 wholesale.
- [ ] AC-5 Task index deterministically answers domain/artifact/task/accepted-commit relationships without
  duplicating every manifest.
- [ ] AC-6 Validation Memory exposes compact references only; it cannot independently authorize PASS reuse.
- [ ] AC-7 Retrieval is deterministic, supports the approved keys, returns high-relevance matches only, and
  safely returns no useful match when none exists.
- [ ] AC-8 Role-specific packets contain only relevant requirements/decisions/verified experiences/validation
  references and default to at most 5 experiences and 5 decisions (prefer 3-5).
- [ ] AC-9 Failure-signature lookup returns an applicable verified lesson and never auto-applies it.
- [ ] AC-10 Version/environment mismatch or authoritative-state conflict prevents trusted presentation and
  yields stale/revalidation treatment.
- [ ] AC-11 Memory cannot activate/make CLASS A, bypass Research by itself, approve implementation/QA,
  authorize PASS_REUSED, mutate frozen requirements/decisions, or reinstate patterns.
- [ ] AC-12 Initial experience backfill is small and supported by accepted TASK-0001/TASK-0004/TASK-0006
  evidence; initial decision backfill is small and supported by approved TASK-0002 R2/accepted governance.
- [ ] AC-13 Existing Harness Efficiency self-tests and release-blocking offline checks pass; no applicable
  regression is hidden by memory.
- [ ] AC-14 Independent QA verifies deterministic ordering, relevance filtering, status/authority/staleness,
  bounded packets, no-match behavior, signature lookup, and governance non-escalation.
- [ ] AC-15 No runtime/protected-domain/F1 change, no Omniverse execution unless unexpected runtime impact is
  proven, no commit/push, and final route is `AWAITING_RESEARCHER_MEMORY_REVIEW`.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator, approved TASK-0007 Research Design R2
**pre_qa_task_revision:** `V1-R2`
**pre_qa_source_commit:** `200f07993a3619afb5899071eb90c22bac48140a`
**pre_qa_researcher_approval_reference:** `REPOSITORY-MEMORY-V1-REQUEST-2026-09-10`
**pre_qa_obligation_digest:** `0d50b691d49cc488bf42ee486a0ddac38265fd9a9bc292f0b0bb2b2e87eeb418`

Approved read-only anchor: `docs/qa/pre_qa_anchors/TASK-0007-v1.json`. Externally supplied canonical
SHA-256: `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`.
Implementation must not edit or recreate the anchor.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0007","obligations":[{"requirement_id":"PREQA-001","description":"Repository Memory catalog exists","verification_type":"file_exists","target":"docs/memory/repository_memory_v1.json","required":true},{"requirement_id":"PREQA-002","description":"Repository Memory schema exists","verification_type":"file_exists","target":"docs/memory/repository_memory_v1.schema.json","required":true},{"requirement_id":"PREQA-003","description":"Read-only memory CLI exists","verification_type":"file_exists","target":"tools/memory/repository_memory.py","required":true},{"requirement_id":"PREQA-004","description":"Repository Memory tests exist","verification_type":"file_exists","target":"tests/test_repository_memory.py","required":true},{"requirement_id":"PREQA-005","description":"Exact catalog schema identifier is V1","verification_type":"value_equals","target":"docs/memory/repository_memory_v1.json#schema","expected":"llm_pda_repository_memory_v1","required":true},{"requirement_id":"PREQA-006","description":"All Repository Memory offline and adversarial tests pass","verification_type":"test_passes","target":"tests.test_repository_memory","required":true},{"requirement_id":"PREQA-007","description":"Authority non-escalation regression passes","verification_type":"test_passes","target":"tests.test_repository_memory.AuthorityBoundaryTests.test_memory_cannot_grant_governance_authority","required":true},{"requirement_id":"PREQA-008","description":"Bounded deterministic packet regression passes","verification_type":"test_passes","target":"tests.test_repository_memory.PacketTests.test_default_and_hard_maximum_bounds_are_enforced","required":true},{"requirement_id":"PREQA-009","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true},{"requirement_id":"PREQA-010","description":"Approved TASK-0002 R2 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"200f07993a3619afb5899071eb90c22bac48140a","required":true},{"requirement_id":"PREQA-011","description":"Accepted TASK-0001 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0001-runtime-qa-environment.md","reference":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","required":true},{"requirement_id":"PREQA-012","description":"Accepted TASK-0004 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","reference":"9451ec2eafcdacabb479e4d95426090889d3d081","required":true},{"requirement_id":"PREQA-013","description":"Accepted TASK-0006 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0006-harness-integrity-repair.md","reference":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","required":true},{"requirement_id":"PREQA-014","description":"Accepted TASK-0005 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0005-condition-snapshot-provenance-correctness.md","reference":"047e4bc7cc1f3c61d25d93c995c009286154e813","required":true},{"requirement_id":"PREQA-015","description":"Repository Memory authority and curation README exists","verification_type":"file_exists","target":"docs/memory/README.md","required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### 7.1 Recommended bounded V1

Implement Repository Memory as one standard-library-only, read-only retrieval module over one small,
version-controlled JSON catalog. The catalog is an advisory index into existing Git/task/QA authority; it
is never an authority itself. Retrieval validates the catalog, verifies every returned record against its
exact authoritative repository references, applies explicit applicability filters, and returns a bounded
packet or an explicit no-match/stale result. There is no writer, learner, promotion command, database,
vector/substring search, or runtime integration.

Storage is exactly:

- `docs/memory/repository_memory_v1.json`: sole V1 catalog, UTF-8, LF, two-space indentation, final newline;
  lists persisted in ID order.
- `docs/memory/repository_memory_v1.schema.json`: Draft 2020-12 JSON Schema. No third-party package; the
  bounded validator enforces the same required fields/enums/types/uniqueness.
- `docs/memory/README.md`: authority, curation, lifecycle, and CLI contract only; no duplicated history.
- `tools/memory/repository_memory.py`: pure functions plus read-only CLI.
- `tests/test_repository_memory.py`: offline/adversarial coverage.

The catalog root is an object with `schema="llm_pda_repository_memory_v1"`, `schema_version=1`,
`catalog_id="repository-memory-v1"`, `built_against_commit` (exact 40-lowercase-hex Git commit), and arrays
`tasks`, `experiences`, `decisions`, and `validations`. `additionalProperties` is false at every schema
object. IDs are ASCII lower-kebab-case with prefixes `task-`, `exp-`, `dec-`, and `val-`; each array has
unique IDs and is persisted ascending by ID.

Every source/authority reference is exactly `{path,commit,blob_oid,sha256,section}`: normalized forward-slash
repository-relative path; exact 40-hex commit; exact 40-hex Git blob OID; exact 64-hex SHA-256 of current
authoritative file bytes; and a nonempty heading/JSON-pointer locator. The blob proves historical
provenance; SHA-256/path prove current working-tree authority still matches the curated fact. Every
authority reference on a returned record must pass.

Record shapes are exact and reject unknown fields:

- **Task:** `task_id`, `title`, `task_class` (`CLASS_A|CLASS_B|CLASS_C|UNSPECIFIED_LEGACY`), `authority_status`
  (`USER_ACCEPTED|APPROVED_DESIGN`), `accepted_or_approved_commit`, sorted unique `domains`, `artifacts`,
  `source_refs`, and `validation_ids`. It indexes relationships only; it does not copy manifests.
- **Experience:** `experience_id`, `status` (`CANDIDATE|VERIFIED|REQUIRES_REVALIDATION|RETIRED`),
  `signatures`, sorted unique `domains`, `components`, `paths`, `tests`, concise `symptom`, `root_cause`,
  `verified_solution`, `source_task_id`, `source_commit`, `source_refs`, `validation_ids`, `environment`,
  `applicability`, and `promotion`. `environment` has string-or-null `os`, `python`, `kit_application`, and
  `kit_version`. `applicability` has sorted exact allowlists `task_classes`, `domains`, `components`,
  `environment_tags`, `versions`, plus `notes`; empty means unconstrained. A VERIFIED `promotion` requires
  `authority="RESEARCHER_ACCEPTED_TASK_WITH_INDEPENDENT_QA_PASS"`, `task_id`, `accepted_commit`, and nonempty
  `qa_validation_ids`.
- **Decision:** `decision_id`, stable `decision_key`, `status`
  (`CURRENT|SUPERSEDED|REQUIRES_REVALIDATION|RETIRED`), concise `statement`, `rationale`, sorted `constraints`,
  `domains`, `components`, `paths`, `source_task_id`, `source_commit`, `source_refs`, `validation_ids`,
  `applicability`, and nullable `supersedes`/`superseded_by`. It never copies requirements wholesale.
- **Validation:** `validation_id`, `source_task_id`, `source_commit`, integer `qa_cycle`, `verdict`
  (`PASS|FAIL`), `execution` (`EXECUTED|NOT_EXECUTED|PASS_REUSED`), sorted `checks`, `environment`,
  `evidence_refs` (the same exact reference shape), and literal `authorizes_reuse=false`. It is only a compact pointer; existing
  checkpoint/fingerprint/QA rules remain mandatory.

A failure signature is exactly `{signature_id,kind,code,tokens}`. `signature_id` is stable lower-kebab-case;
`kind` and `code` are case-sensitive; `tokens` is sorted/unique with run IDs, PIDs, timestamps, absolute user
paths, and volatile values removed. Lookup accepts exact `signature_id` or the complete canonical tuple;
partial/fuzzy matching is prohibited.

### 7.2 Authority, conflict, staleness, and promotion

Load and retrieval fail closed but do not modify files:

1. Reject an invalid schema/version, unknown field/status, duplicate/unsorted ID, dangling reference,
   malformed/absolute/traversing path, cyclic supersession graph, or catalog `built_against_commit` that is
   not an ancestor of current `HEAD`.
2. For a candidate result, verify `git cat-file` resolves every `commit:path` to the recorded blob, then
   hash the current working-tree authority file and require the recorded SHA-256. A missing Git object,
   changed/deleted/untracked authority, dirty authority path, or commit/blob/hash mismatch makes that record
   `REQUIRES_REVALIDATION` for presentation and excludes it from trusted results. Unrelated dirty files do
   not invalidate it.
3. Current repository state wins over memory. If one `decision_key` has zero or more than one applicable
   `CURRENT` record, a supersession link is inconsistent, or current authoritative content conflicts with a
   record, exclude all records for that key and emit `AUTHORITY_CONFLICT`; never choose a winner.
   `SUPERSEDED`, `RETIRED`, `CANDIDATE`, stale, and environment/version-mismatched records may appear only
   in `notices`, never trusted entries.
4. Applicability requires every nonempty allowlist for which the query supplies a value to contain that exact
   value. If the query omits a constrained dimension, or supplies an unlisted value, exclude the record as
   `REQUIRES_REVALIDATION`; do not assume compatibility.
5. Experience promotion is a reviewed catalog edit in a separately approved task only. The validator
   permits `VERIFIED` only when the source task is indexed `USER_ACCEPTED`, every promotion/validation/task
   reference agrees, the referenced QA verdict is `PASS`, and the exact accepted commit is recorded. Agent
   assertion, implementation tests alone, Orchestrator review alone, `NOT_EXECUTED`, or `PASS_REUSED` cannot
   promote experience. There is no CLI/API promotion or catalog-write operation.
6. Memory outputs carry literal flags `may_classify_task=false`, `may_activate_class_a=false`,
   `may_approve_implementation=false`, `may_approve_qa=false`, `may_authorize_pass_reused=false`,
   `may_mutate_requirements=false`, and `may_override_repository_authority=false`. Any true value is invalid.

Memory can suggest where to inspect, but cannot bypass Research, classify a task, activate/reinstate CLASS A,
change an approval/requirement, authorize Implementation or QA, issue/reuse PASS, change retry accounting,
or override the current manifest, Git, Pre-QA anchor, checkpoint, registry, QA evidence, Orchestrator, or
researcher decision.

### 7.3 Exact initial backfill - current decisions and validation references

**Current decisions**

- `dec-r2-target-and-phase-authority` / key `target-architecture-roadmap`: TASK-0002 R2 is the approved
  target architecture; child work is bounded/sequential `C0 -> F1 -> F2 -> F3 -> F4 -> U1 -> U2`; R2
  authorizes no big-bang implementation, C0 alone was authorized then, and F1+ require separate tasks and
  approval. Source TASK-0002 sections 14.19-14.20 and 17.
- `dec-pre-qa-independent-anchor` / key `pre-qa-trust-anchor`: frozen Pre-QA obligations are accepted only
  against a separately protected approved anchor, externally supplied canonical digest, and exact approval
  tuple; the candidate cannot self-attest a changed set. Source TASK-0004 QA cycles 4-5 and researcher
  decision; validation `val-task-0004-qa5`.
- `dec-class-a-separate-exact-approval` / key `class-a-activation-authority`: accepting a task never
  activates/reinstates CLASS A; only an independently verified exact ACTIVE registry entry with researcher
  approval for that exact pattern/version can. Repository Memory cannot supply this authority. Source
  accepted TASK-0004 sections 5, 11-13 plus `AGENTS.md` at `200f07993a3619afb5899071eb90c22bac48140a`
  (blob `98542c7604a1e74d7dae60c48471e3569f54940f`, current SHA-256
  `5a27a2b4242a4a54361fb0cb6e0966cab118532ced9409cfa41a832c0d988818`); either authority reference
  drifting excludes the decision.

**Validation references**

- `val-task-0001-qa4`: QA cycle 4 `PASS`, `EXECUTED`, accepted commit above; references TASK-0001 sections
  27-29 and three `wrapper_evidence.json` files: smoke run
  `20260910T020716926Z-c8b0c6f8df884c4f96d0e611923cfe21` (blob
  `c16158ca2512824df04338096c1a6c52b6ce5d10`, SHA-256
  `d92d9258f33f98230610e02143609dcf699d7243d87665100e5d1d9aaad17b8b`), acceptance run
  `20260910T020820205Z-3a2d261043ad4e5b89da18d44212829f` (blob
  `4fd14ded5039ab536ca62ef7b06405661baa66af`, SHA-256
  `772b3aea8a6308f9e5bfecbee1523b6fe6e37ced5aed16c9049d80862823cb48`), and invalid-path run
  `20260910T021030909Z-2e91369b5a6b4268a858de543aff099a` (blob
  `ccd32608bbfead6ec583694c09d35381bd82d916`, SHA-256
  `bfe035d6e48ee8076d4e351a686f730bd6c26a4b8204da36ecd944579741bc02`). All are under
  `docs/qa/evidence/TASK-0001/<run-id>/wrapper_evidence.json`.
- `val-task-0004-qa5`: QA cycle 5 `PASS`, `EXECUTED`, accepted commit above; reference TASK-0004 QA cycle 5
  and researcher decision. Omniverse is `NOT_EXECUTED` inside its checks because runtime was inapplicable;
  the pointer must not present runtime as PASS.
- `val-task-0006-qa1`: QA cycle 1 `PASS`, `EXECUTED`, accepted commit above; reference TASK-0006 sections
  10-13. Omniverse is `NOT_EXECUTED` as inapplicable and not a PASS.

### 7.4 Implementation sequence and exact scope

1. Add schema/catalog/README with exactly the entries above and immutable authority flags.
2. Implement strict validation, existing-style path normalization, Git/blob/current-file verification,
   applicability/supersession conflict handling, and canonical signature normalization.
3. Implement exact scoring, failure lookup, bounded role packets, and four read-only CLI commands. Keep logic
   in one module; do not modify `tools/qa/qa_harness.py` unless Orchestrator separately approves a
   demonstrated Pre-QA compatibility need.
4. Add offline tests and run applicable repository gates. Update only assigned sections of this manifest.

Exact proposed scope: new `docs/memory/README.md`, `docs/memory/repository_memory_v1.schema.json`,
`docs/memory/repository_memory_v1.json`, `tools/memory/repository_memory.py`,
`tests/test_repository_memory.py`; this manifest; and an Orchestrator-created read-only
`docs/qa/pre_qa_anchors/TASK-0007-v1.json`. No other governance/config/test, accepted task/evidence, harness,
runtime, scene, condition, participant-data, TASK-0002, registry, checkpoint, or history file is in scope.

### 7.5 Required offline and adversarial tests

- Valid exact catalog/backfill; unknown fields/statuses, malformed hashes/paths, unsorted/duplicate IDs,
  dangling refs, invalid promotion evidence, supersession cycles, multiple CURRENT decisions, and any true
  authority capability fail closed.
- Exact commit/blob/current SHA validation; missing object, non-ancestor build commit, committed drift,
  uncommitted authority edit, delete/rename, and mismatched source/current hash cause exclusion and
  `REQUIRES_REVALIDATION`/`AUTHORITY_CONFLICT`, never trusted advice.
- Exact score matrix, repeated-key non-amplification, stable ID tie-break, permutation independence, minimum
  relevance, hard 0..5 limits, deterministic truncation/canonical output, and valid NO_USEFUL_MATCH.
- Failure signatures reject partial tokens, volatile-field smuggling, case mismatch, fuzzy/substring match,
  stale/unverified/inapplicable entries, and never invoke/emit apply/change actions; exact TASK-0001/0004/
  0006 signatures return only their verified entries.
- Applicability rejects omitted constrained version/environment and exact mismatches. CANDIDATE,
  SUPERSEDED, RETIRED, REQUIRES_REVALIDATION, FAIL, NOT_EXECUTED, and PASS_REUSED facts cannot become trusted
  VERIFIED/PASS/current authority.
- Promotion adversaries: agent-only assertion, Orchestrator-only approval, QA PASS without researcher
  acceptance, acceptance without independent QA PASS, cross-task/commit/validation substitution, forged links.
- Role packets contain only allowed projection, default 3/3 and max 5/5, current-task authority refs and
  false flags, never raw logs/full manifests, and cannot classify/activate/approve/reuse/mutate/override even
  when malicious catalog/query fields request it.
- Assert backfill/source hashes exactly; accepted tasks, TASK-0002, CLASS A registry, Harness Efficiency
  tool/config/tests, protected runtime/scenes/scientific/data paths, and historical evidence remain unchanged.
- Run memory validate, focused tests, full discovery, both validators, extension build, and `git diff --check`.

### 7.6 Omniverse applicability, risks, and alternatives

Omniverse/runtime is `NOT_APPLICABLE`: all artifacts are offline repository governance/indexing files; no
extension, Kit probe, scene, runtime config, physics, or participant path may change. QA records Omniverse
`NOT_EXECUTED` with this reason and not as PASS. Any protected-domain diff is a scope failure, not a reason to
launch Kit.

Risks/controls: curated prose overstates evidence (exact bounded backfill/review); stale advice survives
evolution (current authority hashes/conservative exclusion); generic domains overmatch (minimum score and
strong-key rule); packets become approval channels (literal-false flags and no writer/promotion/approval API);
Git unavailable (fail closed); full-manifest hashes stale entries after unrelated edits (acceptable V1 safety
bias; revalidate through reviewed work rather than semantic parsing).

Rejected: four writable stores create consistency hazards; SQLite/services add state/authority ambiguity;
embeddings/RAG/fuzzy search are nondeterministic/out of scope; auto-mining/promotion cannot verify truth;
coupling to `qa_harness.py` risks advisory memory influencing CLASS A/PASS/Pre-QA; copying manifests/raw logs
defeats bounded context and competes with authoritative history.

### 7.7 Deterministic retrieval and packets

The query object has `task_id`, sorted/deduplicated arrays `domains`, `paths`, `tests`, `components`,
`environment_tags`, `versions`, `decision_ids`, and `failure_signatures`, plus optional `requirement_refs`.
Paths use the existing fail-closed path normalization. Matching is exact and case-sensitive except IDs,
which normalize to lowercase. A stored path ending in `/**` uses existing `fnmatchcase`; other paths match
exactly. There is no free-text query.

After authority/applicability filtering, score each record once per category: exact failure signature 100;
exact decision ID 90; exact task ID 80; exact test 70; exact path 60; declared path glob 50; exact component
40; exact domain 30; exact environment tag 10; exact version 10. Sort by descending score, then ascending
record ID. Require score at least 30 and at least one failure/decision/task/test/path/component/domain match;
environment/version alone never matches. Invalid input/authority returns nonzero structured `INVALID`; a
valid query with no eligible score returns exit 0, `result="NO_USEFUL_MATCH"`, empty entries, and notices.
Limits apply after sorting and output includes `eligible_count` and `truncated`.

Failure lookup performs exact canonical signature lookup, then the same authority/applicability filters. It
returns at most three experiences by default and never auto-applies a solution; zero exact applicable
VERIFIED matches is `NO_USEFUL_MATCH`. Equal matches use the same ID tie-break.

`make_role_packet(catalog, role, context, experience_limit=3, decision_limit=3)` supports only `RESEARCH`,
`IMPLEMENTATION`, and `QA`. Defaults are 3 experiences/3 decisions; each limit must be 0..5 and larger values
are rejected, not clipped. Task/validation refs also default to 3 and hard-max at 5. Fields are `schema`,
`role`, `generated_against_head`, `current_task` (task ID, manifest path/SHA-256, sorted requirement refs
echoed from authoritative input), `authority_notice`, `query`, `tasks`, `experiences`, `decisions`,
`validations`, `notices`, `limits`, and the seven literal-false authority flags. Projection is:

- `RESEARCH`: current requirement refs, current decisions, applicable verified experiences, compact
  validation/source pointers; no prior decision permits skipping Research.
- `IMPLEMENTATION`: current requirement refs, only applicable CURRENT decisions and VERIFIED experiences,
  relevant validation pointers; no approval or PASS claim.
- `QA`: current requirement refs, decisions as expected constraints, verified failure lessons, validation
  pointers; no verdict inheritance or PASS_REUSED authority.

Packets contain concise stored facts/references, never full history/raw logs. Canonical JSON uses the
existing `json.dumps(sort_keys=True,separators=(",",":"),ensure_ascii=False)` rule, so identical catalog,
HEAD, context, and limits produce byte-identical output.

### 7.8 CLI and Python API

The only entry point is `python tools/memory/repository_memory.py`; JSON goes to stdout, diagnostics to
stderr, exit 0 means `VALID`, `MATCH`, or `NO_USEFUL_MATCH`, and invalid/stale-authority command failure is
nonzero:

- `validate --catalog docs/memory/repository_memory_v1.json --root .`
- `query --catalog ... --query query.json --kind task|experience|decision|validation --limit 3 --root .`
- `failure-lookup --catalog ... --signature signature.json --context query.json --limit 3 --root .`
- `packet --catalog ... --context context.json --role RESEARCH|IMPLEMENTATION|QA --experience-limit 3
  --decision-limit 3 --task-limit 3 --validation-limit 3 --root .`

The importable API is only `load_and_validate`, `verify_authority`, `rank_records`,
`lookup_failure_signature`, and `make_role_packet`. All accept explicit Path/mapping inputs and return JSON-
compatible values; none writes catalog, manifests, evidence, registry, anchors, checkpoints, or source files.

### 7.9 Exact initial backfill - task and experience records (and no more)

Implementation should encode exactly four Task, three Experience, three Decision, and three Validation
records. The concise prose below is the approved content; source locators/digests are mandatory and no
additional historical inference is authorized.

**Task records**

- `task-0001`: `USER_ACCEPTED`, `UNSPECIFIED_LEGACY` (its manifest predates task classification); Runtime
  QA environment; accepted commit
  `516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4`; source blob
  `e4420b5f9858e21a1b75f2095a818b33a2223e1c`, current SHA-256
  `b0f4c003e3872adcedc198be51fb0262414405d2e3b865d934cd26a329a8f975`; validation `val-task-0001-qa4`.
- `task-0004`: `USER_ACCEPTED`, `CLASS_B`; Harness Efficiency v1; accepted commit
  `9451ec2eafcdacabb479e4d95426090889d3d081`; source blob
  `35def4f608f24d9f2021d75b6f0d9d84023aec51`, current SHA-256
  `718bc767b851af16edc3e49becd2e0c48783dc295536040610072d2e39b77a82`; validation
  `val-task-0004-qa5`.
- `task-0006`: `USER_ACCEPTED`, `CLASS_B`; Harness Integrity Repair; accepted commit
  `2a92cf8587861857c0d6ec6599e09cd6f18fd96a`; source blob
  `bd47741ea823601068c8b5729cc84c0ee00f3c5c`, current SHA-256
  `e4f1e1f9679f2b0e7373dc1a92db8a5b70667ef07d959e824a17818e99db6669`; validation
  `val-task-0006-qa1`.
- `task-0002-r2`: `APPROVED_DESIGN`, `UNSPECIFIED_LEGACY` (R2 records no task classification); target
  architecture R2, not implementation authorization;
  approval commit `200f07993a3619afb5899071eb90c22bac48140a`; source blob
  `43738467a3e129b863bbdc16cb6125d32e97d4e5`, current SHA-256
  `e0e5a211fd09afd74826d4d440264af1b50e22a9de835050585d200ec908f75c`; no validation because
  Implementation/QA were explicitly not invoked for R2.

**Verified experiences**

- `exp-locked-kit-log-acquisition`: signature `kit-log-file-in-use`, kind `python_exception`, code
  `OSError:file_in_use`, tokens `["OpenText","being used by another process"]`; TASK-0001 QA cycle 3
  failed opening the current Kit log although Kit lifecycle passed. Root cause: incompatible log-sharing/
  lifecycle assumption. Verified solution: writer-compatible read sharing, bounded retry/deadline/copy, and
  snapshot-stability gates without weakening size/marker/error/finalization. Source TASK-0001 sections 22-27,
  validation `val-task-0001-qa4`, Windows / `llmpda.sim` 0.1.0 / Kit
  `110.2.0+feature.342835.698af100.gl` only.
- `exp-pre-qa-colocated-digest-bypass`: signature `pre-qa-colocated-digest-bypass`, kind
  `governance_integrity`, code `FROZEN_OBLIGATION_SELF_ATTESTATION`, tokens
  `["PRE_QA_READY","deleted required obligation","recomputed digest"]`; TASK-0004 QA cycle 4 could delete
  PREQA-006, recompute the co-located digest, and still receive READY. Root cause: candidate controlled both
  obligations and integrity value. Verified solution: separately protected anchor, caller-supplied canonical
  SHA-256, exact approval tuple, and candidate-to-anchor equality. Source TASK-0004 QA cycles 4-5 and
  researcher decision; validation `val-task-0004-qa5`.
- `exp-harness-lifecycle-path-and-exact-domain-map`: signature `harness-stale-task-path`, kind
  `offline_harness`, code `STALE_PATH_OR_UNKNOWN_DOMAIN`, tokens
  `["docs/tasks/active","docs/tasks/completed","unknown_domain"]`; stale TASK-0004 active-path fixtures and
  an unmapped logger test blocked harness use. Root cause: accepted task relocation was absent from two
  fixtures and the exact test lacked a domain map. Verified solution: two exact active-to-completed changes
  plus only `logging_provenance:["tests/test_experiment_logger.py"]`, retaining a negative unmapped-path
  regression. Source TASK-0006 sections 7, 9, 10, 13; validation `val-task-0006-qa1`.

### 7.10 Proposed compact frozen Pre-QA obligations

At design freeze, Orchestrator should create `docs/qa/pre_qa_anchors/TASK-0007-v1.json`, preserve its
canonical SHA-256 outside Implementation input, and freeze the exact V1 tuple. Proposed required obligations
(all supported by the current gate) are:

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0007","obligations":[{"requirement_id":"PREQA-001","description":"Repository Memory catalog exists","verification_type":"file_exists","target":"docs/memory/repository_memory_v1.json","required":true},{"requirement_id":"PREQA-002","description":"Repository Memory schema exists","verification_type":"file_exists","target":"docs/memory/repository_memory_v1.schema.json","required":true},{"requirement_id":"PREQA-003","description":"Read-only memory CLI exists","verification_type":"file_exists","target":"tools/memory/repository_memory.py","required":true},{"requirement_id":"PREQA-004","description":"Repository Memory tests exist","verification_type":"file_exists","target":"tests/test_repository_memory.py","required":true},{"requirement_id":"PREQA-005","description":"Exact catalog schema identifier is V1","verification_type":"value_equals","target":"docs/memory/repository_memory_v1.json#schema","expected":"llm_pda_repository_memory_v1","required":true},{"requirement_id":"PREQA-006","description":"All Repository Memory offline and adversarial tests pass","verification_type":"test_passes","target":"tests.test_repository_memory","required":true},{"requirement_id":"PREQA-007","description":"Authority non-escalation regression passes","verification_type":"test_passes","target":"tests.test_repository_memory.AuthorityBoundaryTests.test_memory_cannot_grant_governance_authority","required":true},{"requirement_id":"PREQA-008","description":"Bounded deterministic packet regression passes","verification_type":"test_passes","target":"tests.test_repository_memory.PacketTests.test_default_and_hard_maximum_bounds_are_enforced","required":true},{"requirement_id":"PREQA-009","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true},{"requirement_id":"PREQA-010","description":"Approved TASK-0002 R2 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"200f07993a3619afb5899071eb90c22bac48140a","required":true},{"requirement_id":"PREQA-011","description":"Accepted TASK-0001 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0001-runtime-qa-environment.md","reference":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","required":true},{"requirement_id":"PREQA-012","description":"Accepted TASK-0004 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","reference":"9451ec2eafcdacabb479e4d95426090889d3d081","required":true},{"requirement_id":"PREQA-013","description":"Accepted TASK-0006 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0006-harness-integrity-repair.md","reference":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","required":true}]}
```

The final obligation JSON, task revision, approval reference, and external anchor digest remain Orchestrator/
researcher freeze responsibilities; Implementation must not create, edit, or replace the anchor.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

### 7.11 Research / Solution Design Revision R2 - design-review delta

**Research Agent status:** COMPLETE
**Design revision:** R2
**Supersession rule:** R2 preserves the complete R1 record above and supersedes only the record counts,
persisted status enums, and additions explicitly stated below. All other R1 storage, authority, deterministic
ranking, packet bounds, read-only CLI/API, non-escalation, scope, tests, and Omniverse decisions remain
unchanged.

#### R2.1 Status-enum clarification

The persisted Experience status enum is exactly
`PROPOSED|VERIFIED|STALE|REQUIRES_REVALIDATION|RETIRED`; `PROPOSED` replaces R1's unexplained `CANDIDATE`.
Only VERIFIED records can enter trusted results. STALE means a curator has recorded known superseding/drift
evidence; REQUIRES_REVALIDATION means current applicability or authority proof is insufficient. Runtime
authority/hash drift may compute the same STALE/REQUIRES_REVALIDATION exclusions and notices without writing
them back to the catalog.

The persisted Decision status enum is exactly `ACTIVE|SUPERSEDED|REQUIRES_REVIEW`. ACTIVE replaces R1's
CURRENT. RETIRED is removed because no distinct V1 behavior is justified beyond SUPERSEDED or
REQUIRES_REVIEW. Runtime authority conflict/drift maps a candidate decision to an excluded
`AUTHORITY_CONFLICT` or `REQUIRES_REVIEW` notice without mutating its persisted status. All R1 references to
CURRENT decisions mean ACTIVE decisions in R2; all R1 tests/status rejection cases use these R2 enums.

Validation `execution` additionally permits `MIXED_CURRENT_AND_REUSED`, solely to describe a QA record that
contains both independently rerun checks and properly evidenced PASS_REUSED checks. It remains a pointer and
`authorizes_reuse=false` is mandatory.

#### R2.2 Revised exact bounded catalog counts

R2 contains exactly five Task, four Experience, four Decision, and four Validation records. This supersedes
R1's 4/3/3/3 count and remains within the requested small backfill. Add only the records below; all R1 records
remain unchanged except their status labels are translated by R2. Tests must assert exact 5/4/4/4 counts,
unique sorted IDs, and absence of any unapproved extra entry.

#### R2.3 TASK-0005 Task and Validation Memory

Add Task record `task-0005`: title `Condition Snapshot Provenance Correctness Fix`; declared class `CLASS_B`;
authority status `USER_ACCEPTED`; accepted/change commit
`047e4bc7cc1f3c61d25d93c995c009286154e813`; source path
`docs/tasks/completed/TASK-0005-condition-snapshot-provenance-correctness.md`; source blob
`15dfe1bef7d8caaf07c057e5882cdb3e16c00838`; current SHA-256
`387698b6c4d9a2fc0274db0a590dbf55e705f532fd9fad1f3705a3aa984542a9`; source sections 3, 9-13;
changed domain `logging_provenance`; changed paths exactly
`extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py` and
`tests/test_experiment_logger.py`; validation `val-task-0005-qa2`.

Task records therefore add required sorted `changed_domains` and `changed_paths` fields. These are curated
only from the accepted task's exact Git parent-to-accepted-commit diff; ordinary `artifacts` do not imply a
change. The task query supports exact `relation="LAST_CHANGED"`. For
`{"kind":"task","relation":"LAST_CHANGED","domains":["logging_provenance"]}`, filter to authority-valid
task records whose `changed_domains` match, then choose the unique commit that is a descendant of every
other matching change commit using `git merge-base --is-ancestor`; never use author dates. If no match, return
NO_USEFUL_MATCH. If two maximal commits are incomparable, return AUTHORITY_CONFLICT. Against current
repository history, this query must return only `task-0005`; the same rule applies to exact changed-path
queries. This is a historical index answer, not current-task classification or authority.

Add Validation record `val-task-0005-qa2`: source TASK-0005; source/accepted commit and manifest reference
exactly as above; `qa_cycle=2`; `verdict=PASS`; `execution=MIXED_CURRENT_AND_REUSED`; checks record current
scope classification and 74-test discovery plus the manifest's compact reused C0/Pre-QA/project/USD/build
references; evidence locator sections 10 (QA cycle 2), 11, and 13; `authorizes_reuse=false`. Omniverse remains
NOT_EXECUTED/inapplicable inside the referenced record and must never be presented as runtime PASS.

#### R2.4 TASK-0001 repository-extension provenance experience

Add VERIFIED Experience `exp-repository-extension-shadowing` with signature
`{signature_id:"repository-extension-shadowing",kind:"runtime_provenance",code:"DUPLICATE_EXTENSION_ID_SHADOWED_REPOSITORY_SOURCE",tokens:["/app/exts/devPaths","duplicate ID","repository_extension_selected"]}`.
Symptom: TASK-0001 QA cycle 1 proved that `--ext-folder` alone selected the same-ID installed per-user
extension, failed `repository_extension_selected`, and left later runtime checks NOT_EXECUTED. Root cause:
the ordinary extension search-folder mechanism did not establish repository-source precedence in the
presence of the already registered duplicate. Verified solution: pass a one-element `/app/exts/devPaths`
pointing directly to the repository extension, enable exact ID `llm_pda.simulator-0.8.0`, and fail closed
unless configured dev path, enabled ID, resolved extension path, module-resolved path, and loaded module
`__file__` all canonicalize beneath the expected repository root. Do not delete or alter the installed copy.

Source/authority references are accepted TASK-0001 commit/blob/SHA already recorded in R1, manifest sections
10, 14-15, and 27-29; cycle-1 failing probe
`docs/qa/evidence/TASK-0001/20260909T201825254Z-36a123c134a94d24baf56c56a266a013/kit_probe_evidence.json`
(commit `516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4`, blob
`ad65bfcac02062df86f1e6f5e69d9168e819f01c`, SHA-256
`a70ac5cb4c4c5dd341b590143cc03c04950bd9ee9b3d81b835a1d28807e8e423`); and cycle-4 passing smoke probe
`docs/qa/evidence/TASK-0001/20260910T020716926Z-c8b0c6f8df884c4f96d0e611923cfe21/kit_probe_evidence.json`
(same commit, blob `2fc08800f66197ebc3aebcddd60055ed86cdcabb`, SHA-256
`57a20473045f6b4029bd839ca31772bbd5de85a9c9b74835691116861157bc78`). Validation is
`val-task-0001-qa4`; applicability is Windows / `llmpda.sim` 0.1.0 / Kit
`110.2.0+feature.342835.698af100.gl` only.

#### R2.5 Scenario-versus-Condition architecture decision

Add ACTIVE Decision `dec-scenario-condition-separation`, key `scenario-condition-separation`: Scenario
describes the physical world and event sequence; Condition describes the experimental manipulation. They
remain independent concepts; ScenarioRuntime must not own Condition assignment/HMI personalization, and no
Scenario/Condition merger or silent semantic change is allowed. This is a core approved scientific/platform
constraint, not implementation authorization.

Source is TASK-0002 R2 sections 14.1 (platform-unique decisions), 14.3 (`ScenarioRuntime` boundary), 14.12,
14.19, and 17 at approval commit `200f07993a3619afb5899071eb90c22bac48140a`, path
`docs/tasks/active/TASK-0002-target-modular-platform-architecture.md`, blob
`43738467a3e129b863bbdc16cb6125d32e97d4e5`, current SHA-256
`e0e5a211fd09afd74826d4d440264af1b50e22a9de835050585d200ec908f75c`. As with all memory decisions,
authority drift excludes it and it cannot modify current requirements.

#### R2.6 Tests, scope, and Pre-QA delta

Retain R1's exact file scope; no new implementation file is needed. Extend the same offline test module to
prove: exact 5/4/4/4 backfill; new persisted status enums and rejection of R1/unknown labels; TASK-0005 source
commit/blob/SHA and `val-task-0005-qa2`; LAST_CHANGED returns TASK-0005 for logging_provenance and exact logger
path without timestamps, rejects incomparable Git heads, and returns no useful match safely; extension
shadowing lookup returns only the new VERIFIED experience under exact matching environment and excludes it
on Kit/environment mismatch or source drift; Scenario/Condition query returns only the new ACTIVE decision;
and MIXED_CURRENT_AND_REUSED never sets or implies reuse authority.

R1 Pre-QA proposal PREQA-001 through PREQA-013 remains, with its full memory-test obligation covering the
new tests. Add exactly:

```json
{"requirement_id":"PREQA-014","description":"Accepted TASK-0005 remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0005-condition-snapshot-provenance-correctness.md","reference":"047e4bc7cc1f3c61d25d93c995c009286154e813","required":true}
```

The Orchestrator's eventual R2 freeze must place PREQA-001 through PREQA-014 in the independent approved
TASK-0007 anchor and externally preserve its canonical digest. No implementation, anchor, harness, runtime,
scene, scientific, participant-data, accepted history/evidence, CLASS A, F1, Omniverse, commit, or push action
is authorized by this design revision.

### R2 Research handoff

`RECOMMEND_DESIGN_REVIEW R2`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** R2 with Orchestrator interpretation below
**Acceptance criteria frozen:** YES

R2 satisfies the researcher request and repository invariants. Mandatory interpretation: persisted statuses
use R2 vocabulary; backfill is exactly 5 Task / 4 Experience / 4 Decision / 4 Validation records; task
`LAST_CHANGED` uses Git ancestry and must resolve logging to accepted TASK-0005; default packet bounds are
3/3 with hard maximum 5/5; all authority flags remain literal false; no writer/promotion/approval/reuse API
exists. Implementation is limited to the five new files in Section 3 plus its assigned manifest section.
The existing harness, accepted evidence/tasks, runtime, registry, TASK-0002, and protected domains are not
editable. PREQA-015 additionally freezes the required README existence.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- Added `docs/memory/README.md`.
- Added `docs/memory/repository_memory_v1.json`.
- Added `docs/memory/repository_memory_v1.schema.json`.
- Added `tools/memory/repository_memory.py`.
- Added `tests/test_repository_memory.py`.
- Updated only this Implementation record in
  `docs/tasks/active/TASK-0007-repository-memory-v1.md`.

### Implementation summary

Implemented the approved R2 standard-library, read-only Repository Memory validator/API/CLI. The exact
5 Task / 4 Experience / 4 Decision / 4 Validation catalog verifies Git commit/blob and clean current-file
SHA-256 authority, excludes stale/conflicting/inapplicable records, performs deterministic exact-key ranking
and ancestry-based `LAST_CHANGED`, supports exact failure lookup, and emits bounded role packets with all
seven authority capabilities fixed to literal false. No writer, promotion, approval, reuse, or automatic
application operation exists.

### Tests added/updated

- Added 26 offline/adversarial tests covering exact R2 backfill and enums, strict schema/catalog rejection,
  verified-promotion evidence, authority drift, exact deterministic retrieval, TASK-0005 `LAST_CHANGED`,
  incomparable ancestry, failure signature and environment/version exclusion, no-match behavior, bounds,
  canonical packets, CLI behavior, and authority non-escalation.
- Preserved exact frozen test names
  `AuthorityBoundaryTests.test_memory_cannot_grant_governance_authority` and
  `PacketTests.test_default_and_hard_maximum_bounds_are_enforced`.

### Commands executed

- `python tools/memory/repository_memory.py validate --catalog docs/memory/repository_memory_v1.json --root .`
  - PASS (`VALID`).
- `python -m unittest tests.test_repository_memory -v`
  - PASS (26 tests).
- `python -m unittest discover -s tests -v`
  - PASS (100 tests).
- `python tools/validate_project.py`
  - PASS.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`
  - PASS (USDA text fallback).
- `python tools/build_extension.py`
  - PASS.
- `git diff --check`
  - PASS.

### Deviations / blockers

- Design deviations: none.
- Blockers: none.
- Omniverse/runtime: `NOT_EXECUTED` and `NOT_APPLICABLE` for this offline-only scope.
- An initial USD validator invocation used a nonexistent stale scene filename; the required
  `scenes/highway_v4_physics.usda` command was then run and passed.
- The approved read-only Pre-QA anchor was not edited or recreated.

### Implementation repair cycle 1

- Status: `IMPLEMENTATION_ERROR` repaired; `READY_FOR_PRE_QA`.
- Change: removed trailing spaces/tabs from the complete TASK-0007 manifest only. The normalized-content
  SHA-256 before cleanup and the post-cleanup file SHA-256 were both
  `879a1f3c987e8f81378c8c96db3f11872021518ee21227c5ff4473db485dad63`, confirming no semantic-content
  change.
- Meaningful candidate whitespace check: each of the five implementation artifacts, this manifest, and the
  protected anchor produced expected no-index difference exit `1` with zero whitespace diagnostics under
  `git diff --no-index --check -- NUL <path>`.
- Ordinary `git diff --check`: PASS (exit `0`).
- The five implementation-artifact raw SHA-256 values remained unchanged:
  `f12c78261aba4ba6409a12f4eaa8e8fefae27ee6eb5628942e117f71db7381fa`,
  `ba4a4eec15519851adfd0ec76c4e67bc88898b44d33b227cd36e9dc371596cfd`,
  `81e83aaa781b32d26d7399007c512961dc724704ee26652755adf97d373d38fa`,
  `892450dd7fa93d85f843219e0ecaa0c89ea0e1c4447c733460a191424e2273f6`, and
  `2d6befb64876a7a2415d07686b475a0d535c67936f7689a50700a71bc6e20617` in the file order recorded above.
- The protected anchor raw SHA-256 remained
  `ca13bd0131ee58d44cf074105d661edd52fb9fc5a6a534b1a4f8d8123ed5a70f`; its externally supplied canonical
  digest remains `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`.
- Design deviations/blockers: none. QA evidence was preserved; Omniverse, F1, commit, and push were not run.

### Implementation repair cycle 2

- Status: QA cycle 2 `IMPLEMENTATION_ERROR` repaired; `READY_FOR_PRE_QA`.
- Tool change at `tools/memory/repository_memory.py:558`: when an authority-invalid ranked record is a
  Decision, preserve the authority detail/path but map its notice code to `REQUIRES_REVIEW`. Non-Decision
  records continue forwarding `REQUIRES_REVALIDATION`; the earlier explicit `AUTHORITY_CONFLICT` branch
  remains unchanged.
- Regression added at
  `tests/test_repository_memory.py:153`:
  `AuthorityTests.test_active_decision_authority_drift_maps_to_requires_review` mutates only the ACTIVE
  Scenario/Condition source SHA-256, proves exclusion and `NO_USEFUL_MATCH`, and requires the notice for that
  exact decision to be `REQUIRES_REVIEW`, never `REQUIRES_REVALIDATION`.
- Focused decision-drift, Experience-drift, and conflict regressions: PASS (3 tests). The first run exposed
  an over-broad new assertion that included unrelated applicability notices; the assertion was narrowed to
  the exact drifted decision and the same focused set then passed.
- Complete Repository Memory suite: PASS (27 tests).
- Full offline discovery: PASS (101 tests).
- Repository Memory CLI validation: PASS (`VALID`).
- `python tools/validate_project.py`: PASS.
- Catalog, schema, README, backfill, protected anchor, and all other files were not changed.
- Design deviations/blockers: none. QA cycles 1-2 evidence was preserved; Omniverse, F1, commit, and push were
  not run.

### Implementation handoff

`READY_FOR_PRE_QA: YES`
`READY_FOR_QA: YES`

### Orchestrator repair-cycle-2 Pre-QA gate

- Result: `PRE_QA_READY`; PREQA-001 through PREQA-015 PASS; no failed required IDs.
- The Decision-only drift mapping and its regression are within approved scope; catalog, schema, README,
  backfill, anchor, and protected files remain unchanged.
- Frozen anchor and caller-supplied canonical digest remain
  `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`.

### Orchestrator repair-cycle-1 Pre-QA gate

- Result: `PRE_QA_READY`; PREQA-001 through PREQA-015 PASS; no failed required IDs.
- Protected anchor and caller-supplied canonical digest remain unchanged:
  `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`.
- All seven untracked candidate paths were checked with no-index whitespace diagnostics: zero diagnostics
  for every path. Ordinary `git diff --check` also passes.
- Five implementation artifacts and the anchor remained byte-identical across the repair; only manifest
  trailing whitespace and the required repair record changed.

### Orchestrator Pre-QA readiness gate

- Result: `PRE_QA_READY`; PREQA-001 through PREQA-015 PASS; failed required IDs: none.
- Protected anchor: `docs/qa/pre_qa_anchors/TASK-0007-v1.json`.
- Caller-supplied canonical anchor SHA-256:
  `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`.
- Candidate obligation-record digest:
  `0d50b691d49cc488bf42ee486a0ddac38265fd9a9bc292f0b0bb2b2e87eeb418`.
- Exact catalog counts: 5 Task / 4 Experience / 4 Decision / 4 Validation records.
- Actual candidate scope contains only the five approved new implementation files, this manifest, and the
  untouched Orchestrator-owned anchor. Protected TASK-0002 and accepted TASK-0001/0004/0005/0006 passed
  anchored unchanged checks.

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 3
**Overall verdict:** PASS

### QA cycle 1 evidence

- Classification: `IMPLEMENTATION_ERROR`.
- Pre-QA readiness: independently reran the frozen gate with protected anchor
  `docs/qa/pre_qa_anchors/TASK-0007-v1.json` and caller-supplied canonical SHA-256
  `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`; observed
  `PRE_QA_READY`, exact approval tuple match, candidate obligation digest
  `0d50b691d49cc488bf42ee486a0ddac38265fd9a9bc292f0b0bb2b2e87eeb418`, and PREQA-001 through
  PREQA-015 PASS.
- Exact scope: PASS. Candidate paths are only the five approved new implementation files, this task
  manifest, and the protected Orchestrator-owned anchor. No protected runtime, scene, harness, accepted
  task/evidence, registry, TASK-0002, participant-data, or F1 path is changed.
- Failing Tier 1 check: exact-candidate `git diff --check` integrity.
- Expected: the complete candidate patch, including new/untracked files, has no whitespace errors and the
  required diff check meaningfully covers every candidate artifact.
- Observed: the candidate consists entirely of untracked files, so ordinary `git diff --check` inspects an
  empty tracked diff. Running `git diff --check --no-index -- NUL
  docs/tasks/active/TASK-0007-repository-memory-v1.md` against the actual new manifest exits 1 and reports
  trailing whitespace, including lines 3-5, 32, 35-38, 40, 44, 115, 117-120, 453-454, 581-582, 654,
  and 672-673.
- Reproduction: from repository root run `git status --short`, confirm all seven candidate paths are
  untracked, then run the exact no-index command above.
- Tier-stop result: release-blocking validators, focused/full unit suites, extension build, CLI/API
  adversarial checks, and acceptance criteria not already covered by Pre-QA/scope are `NOT_EXECUTED` after
  the first Tier 1 failure, as required by the tiered QA protocol.
- Omniverse/runtime: `NOT_EXECUTED` / `NOT_APPLICABLE`; the exact scope contains no runtime artifact, and
  Tier 1 failure independently prohibits launch.
- Recommended route: return to the responsible candidate owner to remove the manifest whitespace errors,
  ensure the complete untracked candidate is included in a meaningful diff-integrity check, rerun Pre-QA
  if any obligation-relevant artifact changes, then delegate QA cycle 2.

### QA cycle 2 evidence

- Classification: `IMPLEMENTATION_ERROR`.
- Repair-resume check: PASS. Each of the seven untracked candidate paths returned the expected no-index
  difference exit `1` with zero whitespace diagnostics under `git diff --no-index --check -- NUL <path>`;
  ordinary `git diff --check` exited `0`.
- Repair scope/integrity: PASS. The five implementation artifacts and protected anchor exactly match the
  cycle-1 candidate hashes recorded by Implementation. Only the manifest whitespace cleanup plus authorized
  Implementation/Orchestrator repair records changed; no runtime or protected-domain path changed.
- Frozen Pre-QA rerun: `PRE_QA_READY` using protected anchor
  `docs/qa/pre_qa_anchors/TASK-0007-v1.json` and independently supplied canonical SHA-256
  `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`; exact tuple and PREQA-001 through
  PREQA-015 passed.
- Tier 1 PASS: memory CLI validation; 26 focused repository-memory tests; 100-test full discovery including
  Harness Efficiency tests; `tools/validate_project.py`; USD-path validation for
  `scenes/highway_v4_physics.usda`; and `tools/build_extension.py` all exited `0`.
- Authority/backfill checks: all 23 catalog source/evidence references matched their cited Git commit/blob
  and current SHA-256. TASK-0005 is an ancestor of HEAD and its accepted-commit diff confirms the two exact
  curated logging paths. Exact 5/4/4/4 counts, R2 statuses, literal-false authority flags, and validation
  `authorizes_reuse=false` values passed.
- CLI/API checks before failure: PASS for read-only public exports, byte/status non-mutation, TASK-0005
  `LAST_CHANGED` by domain/path, deterministic no-match, exact Scenario/Condition decision retrieval, exact
  failure lookup with `auto_apply=false`, version mismatch exclusion, default 3/3 packets for RESEARCH,
  IMPLEMENTATION, and QA, and fail-closed invalid query/catalog/status/true-authority inputs.
- Failing adversarial check: ACTIVE decision authority-drift notice semantics (`R2.1`, AC-4, AC-10, AC-14).
- Expected: if an ACTIVE decision's source authority/hash drifts, exclude it from trusted results and emit
  `REQUIRES_REVIEW` or `AUTHORITY_CONFLICT`; `REQUIRES_REVALIDATION` is the Experience lifecycle/revalidation
  treatment and is not a persisted or computed Decision status in R2.
- Observed: after loading the valid catalog, change only
  `dec-scenario-condition-separation.source_refs[0].sha256` to 64 zeroes and call `rank_records` for that exact
  decision/domain/component. The result is `NO_USEFUL_MATCH`, but its drift notice is
  `{"code":"REQUIRES_REVALIDATION","detail":"current SHA-256 mismatch",...}` rather than the required
  Decision notice. The cause is `rank_records` forwarding generic `verify_authority` notices without mapping
  decision authority drift to the R2 Decision vocabulary.
- Tier stop: later acceptance/adversarial checks are `NOT_EXECUTED` after this first failure.
- Omniverse/runtime: `NOT_EXECUTED` / `NOT_APPLICABLE`; exact scope remains offline-only and contains no
  runtime artifact.
- Recommended route: Implementation should map decision authority/hash drift to `REQUIRES_REVIEW` (or
  `AUTHORITY_CONFLICT` where an actual authority conflict exists), add an exact regression, rerun the frozen
  Pre-QA gate because tool/tests are obligation-relevant, then delegate QA cycle 3. No broader change is
  indicated.

### QA cycle 3 evidence

- Overall verdict: `PASS`; failure classification: not applicable.
- Exact resumed failure: PASS. Mutating only
  `dec-scenario-condition-separation.source_refs[0].sha256` to 64 zeroes and querying that exact ACTIVE
  decision produces `NO_USEFUL_MATCH`, no trusted entry, and target notice `REQUIRES_REVIEW`; the target
  emits no `REQUIRES_REVALIDATION` notice.
- Frozen Pre-QA rerun: `PRE_QA_READY` using protected anchor
  `docs/qa/pre_qa_anchors/TASK-0007-v1.json` and independently supplied canonical SHA-256
  `667c1da9fa70dfde034bfdedc1644891685fd43672e606fe6d09a00176b892ed`; exact tuple, candidate-obligation
  equality, and PREQA-001 through PREQA-015 passed.
- Invalidated checks rerun: 27 focused Repository Memory tests PASS and 101-test full discovery PASS,
  including Harness Efficiency, the new decision-drift regression, Experience drift, conflict, promotion,
  authority, deterministic retrieval, packet, CLI, and non-escalation regressions.
- Release-blocking/offline commands PASS: Repository Memory CLI validation, `tools/validate_project.py`,
  USD-path validation for `scenes/highway_v4_physics.usda`, and `tools/build_extension.py`; all exited `0`.
- Decision/Experience staleness semantics PASS: ACTIVE authority/hash drift maps to `REQUIRES_REVIEW`;
  decision applicability/version mismatch remains excluded with the approved applicability notice
  `REQUIRES_REVALIDATION`; Experience authority drift remains excluded with `REQUIRES_REVALIDATION`; two
  ACTIVE records for one key fail closed with `AUTHORITY_CONFLICT`.
- Determinism/relevance PASS: exact TASK-0005 `LAST_CHANGED` domain/path queries use Git ancestry; no-match
  and incomparable-head behavior fail safely; exact-key scoring, repeated-key deduplication, stable ID ties,
  permutation independence, exact failure signatures, environment/version exclusion, and no history dump
  are covered by passing focused tests and independent API/CLI probes.
- Packets/non-escalation PASS: RESEARCH, IMPLEMENTATION, and QA projections are relevant and deterministic;
  defaults are 3/3, hard maxima are 5/5, limit 6 is rejected, current-task authority is verified, and all
  seven capability flags remain literal false. No writer/promotion command exists; `promote` is rejected by
  the CLI. Validation pointers retain `authorizes_reuse=false` and cannot authorize PASS reuse.
- Catalog/backfill authority PASS: exact 5 Task / 4 Experience / 4 Decision / 4 Validation records and R2
  statuses remain unchanged. All 23 source/evidence references match their cited Git commit/blob and current
  SHA-256. TASK-0005 is ancestral to HEAD and its accepted-commit diff confirms the exact two logging paths.
- Targeted reuse provenance: cycle-2 invalid-catalog/query CLI outcomes are `PASS_REUSED` only because the
  catalog, schema, README, anchor, strict validator, and query-normalization paths are unchanged; cycle 3's
  101-test discovery reran their dependent regressions. All decision-ranking, packet, authority, scope, and
  release-blocking checks affected or potentially affected by the repair were rerun in cycle 3.
- Scope/whitespace PASS: the candidate remains exactly the five approved implementation files, this
  manifest, and the protected anchor. Every untracked path has expected no-index difference exit `1` with
  zero whitespace diagnostics; ordinary `git diff --check` exits `0`. No runtime, scene, accepted history,
  TASK-0002, CLASS A registry, participant-data, F1, commit, or push change exists.
- Omniverse/runtime: `NOT_EXECUTED` / `NOT_APPLICABLE`; the candidate is offline-only, and no unexpected
  runtime artifact change exists. This is not recorded as runtime PASS.
- Recommended route: Orchestrator may route the candidate to `AWAITING_RESEARCHER_MEMORY_REVIEW`; QA PASS
  does not authorize a validated tag, CLASS A activation, PASS reuse, F1, commit, or push.

## 11. Orchestrator routing decision

**Route:** USER_ACCEPTED

**QA-triggered repair/retry cycles used:** 2 / 3

**Retry circuit breaker:** OPEN

Final Orchestrator decision: QA cycle 3 PASS is accepted for researcher handoff. Cycles 1-2 and both repair
records remain preserved; 2/3 repair cycles were used. The final candidate is limited to the approved five
implementation artifacts, this manifest, and the Orchestrator-owned anchor. Repository Memory remains
read-only/informational and creates no CLASS A, Research-bypass, implementation, QA, PASS_REUSED, frozen-
requirement, or researcher-decision authority. Omniverse was not applicable and was not executed. No F1,
commit, or push is authorized by this handoff.

Reason/evidence: QA cycle 1 issued FAIL at Tier 1 with `IMPLEMENTATION_ERROR`. All candidate artifacts are
new/untracked, so the ordinary `git diff --check` inspected an empty tracked diff; a no-index check exposed
trailing whitespace in the TASK-0007 manifest. Repair cycle 1 is limited to removing trailing whitespace
from the manifest, recording repair evidence, and verifying every untracked candidate file with a meaningful
no-index whitespace check. No design, catalog, tool, schema, test, anchor, runtime, or protected-file change
is authorized.

QA cycle 2 cleared the cycle-1 failure, returned `PRE_QA_READY`, and passed Tier 1, 100-test discovery,
authority references, scope, and initial adversarial checks. It then issued FAIL with
`IMPLEMENTATION_ERROR`: authority drift for an ACTIVE Decision is excluded but emits the Experience status
`REQUIRES_REVALIDATION`; approved R2.1 requires Decision drift notice `REQUIRES_REVIEW` or
`AUTHORITY_CONFLICT`. Repair cycle 2 is limited to the decision-specific notice mapping in
`tools/memory/repository_memory.py`, one focused regression in `tests/test_repository_memory.py`, and assigned
manifest evidence. Catalog/schema/backfill/anchor and protected files must not change.

## 12. Researcher handoff

**Ready for researcher:** YES

Repository Memory v1 is ready for researcher review. It provides deterministic Task, Experience, Decision,
and Validation retrieval; exact failure-signature lookup; and bounded role packets over a small verified
backfill. All authoritative sources remain external to memory and win every conflict. Final QA cycle 3 PASS
includes 27 focused tests, 101 full-discovery tests, all release-blocking offline checks, 23 authority
references, adversarial non-escalation/staleness/bounds checks, and exact-scope validation.

## 13. Researcher decision

`USER_ACCEPTED`

**Decision:** ACCEPTED
**Accepted:** 2026-09-10

The researcher accepts the exact TASK-0007 Repository Memory v1 implementation and preserved QA history:
QA cycle 3 PASS, 2/3 repair cycles used, PREQA-001 through PREQA-015 PASS, 27/27 memory tests, 101/101 full
discovery, 23/23 authority references verified, and Omniverse `NOT_EXECUTED` because runtime validation was
not applicable.

Repository Memory remains read-only and informational. It cannot classify tasks; activate or reinstate
CLASS A; bypass Research by itself; approve implementation or QA; authorize `PASS_REUSED`; mutate frozen
requirements or human decisions; or override Git, task manifests, QA evidence, or researcher authority.
Stale, version-inapplicable, drifted, and conflicting entries remain excluded and fail closed. This
acceptance does not authorize F1, change TASK-0002 implementation state, or approve any runtime, scene,
physics, traffic, HMI, AI, scientific-semantic, or participant-data change.
