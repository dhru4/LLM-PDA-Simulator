# TASK-0026 - Approved Task 0 catalog-reference follow-up

**Status:** QA_PASSED
**Created:** 2026-10-02  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0; `ed505ed37ea917c95188d1f9576020e803150406`

This is a separately approved **Task 0 metadata follow-up**, not XR workstream
Task 2. XR Task 1 (TASK-0025) was held until this repair passed independent QA,
then resumed. The researcher explicitly
approved the proposed one-reference update and resuming XR Task 1 on the same
`xr/task-01-app-foundation` branch; no new branch is created.

## 1. Researcher request

After being shown the stale AGENTS.md catalog-reference failure and a request
for a separately approved narrow repair, the researcher said:
"yes update that referece" and "i authorize the changes".
Update only its commit/blob/SHA-256, preserving policy, statuses, tests, and core.

## 2. Purpose / user value

Restore current-authority validation after the accepted Task 0 governance link
changed AGENTS.md. The full XR Task 1 suite currently fails two memory tests.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** Bounded catalog-reference revalidation, separately approved and human-reviewed; no CLASS A match claimed.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** One repository-memory decision source reference.
**protected_domains:** Every other catalog value/status, policy/governance, simulator/scientific data, tests, memory implementation.
**expected_file_scope:** One line in `docs/memory/repository_memory_v1.json`, this manifest, and task-specific evidence.
**known_pattern_reused:** `None`

### In scope

The `AGENTS.md` reference under `dec-class-a-separate-exact-approval` receives
accepted Task 0 commit `ed505ed37ea917c95188d1f9576020e803150406`,
blob `47bd6badce4ff90688c9e5ef15cc1ee4d73d3b95`, and SHA-256
`96f66917af4dce466cde7fe539b8c0c3edf2f20ced4e774ff3e0da964679f3ab`.

### Out of scope

No promotion, status update, historical approval/QA rewrite, policy change,
test weakening, writer API, science change, or XR functionality.

## 4. Protected baseline behavior

Memory remains read-only/advisory and fails closed on authority drift.
All lifecycle/device/logging/scientific implementations remain unchanged.

## 5. Researcher-controlled decisions

The separately approved catalog revalidation and human review are supplied by
the explicit response above. It does not approve a new memory experience,
CLASS A pattern, future task, XR runtime capability, or release.

## 6. Acceptance criteria

- [ ] AC-1: Entire catalog equals the pre-implementation frozen expected value;
  only the three fields of the one approved source reference differ.
- [ ] AC-2: Current and accepted AGENTS.md bytes match, and cited Task control
  text is identical before/after Task 0.
- [ ] AC-3: Memory validator and existing targeted tests pass; full regression passes.
- [ ] AC-4: No memory code/test/policy changes; independent QA verifies the repair.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator
**pre_qa_task_revision:** `task0-reference-r1`
**pre_qa_source_commit:** `ed505ed37ea917c95188d1f9576020e803150406`
**pre_qa_researcher_approval_reference:** `2026-10-02-explicit-approval-of-one-AGENTS-reference-repair`
**pre_qa_obligation_digest:** `2b9a0ad47db824062047f33f7a222eacc9f7e35d1d54d277e3362bfe98373263`

Approved read-only anchor: `C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/task0-reference-preqa-anchor.json`.
Canonical SHA-256 independently supplied by Orchestrator:
`f6fbeba35393f3de915155767fbba206b8204030edd5506da5215a09ac04afb4`.
The candidate metadata is an audit reference, not the caller's trust source.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0026","obligations":[{"requirement_id":"TASK0-REF-EXACT-CATALOG","verification_type":"value_equals","target":"docs/memory/repository_memory_v1.json","expected":{"schema":"llm_pda_repository_memory_v1","schema_version":1,"catalog_id":"repository-memory-v1","built_against_commit":"200f07993a3619afb5899071eb90c22bac48140a","tasks":[{"task_id":"task-0001","title":"Runtime QA Environment","task_class":"UNSPECIFIED_LEGACY","authority_status":"USER_ACCEPTED","accepted_or_approved_commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","domains":["runtime_qa"],"artifacts":["docs/tasks/completed/TASK-0001-runtime-qa-environment.md"],"changed_domains":[],"changed_paths":[],"source_refs":[{"path":"docs/tasks/completed/TASK-0001-runtime-qa-environment.md","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"e4420b5f9858e21a1b75f2095a818b33a2223e1c","sha256":"b0f4c003e3872adcedc198be51fb0262414405d2e3b865d934cd26a329a8f975","section":"Sections 27-29"}],"validation_ids":["val-task-0001-qa4"]},{"task_id":"task-0002-r2","title":"Target Modular Platform Architecture R2","task_class":"UNSPECIFIED_LEGACY","authority_status":"APPROVED_DESIGN","accepted_or_approved_commit":"200f07993a3619afb5899071eb90c22bac48140a","domains":["architecture","governance"],"artifacts":["docs/tasks/active/TASK-0002-target-modular-platform-architecture.md"],"changed_domains":[],"changed_paths":[],"source_refs":[{"path":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","commit":"200f07993a3619afb5899071eb90c22bac48140a","blob_oid":"43738467a3e129b863bbdc16cb6125d32e97d4e5","sha256":"e0e5a211fd09afd74826d4d440264af1b50e22a9de835050585d200ec908f75c","section":"R2 sections 14 and 17"}],"validation_ids":[]},{"task_id":"task-0004","title":"Harness Efficiency v1","task_class":"CLASS_B","authority_status":"USER_ACCEPTED","accepted_or_approved_commit":"9451ec2eafcdacabb479e4d95426090889d3d081","domains":["governance","qa_harness"],"artifacts":["docs/tasks/completed/TASK-0004-harness-efficiency-v1.md"],"changed_domains":[],"changed_paths":[],"source_refs":[{"path":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","commit":"9451ec2eafcdacabb479e4d95426090889d3d081","blob_oid":"35def4f608f24d9f2021d75b6f0d9d84023aec51","sha256":"718bc767b851af16edc3e49becd2e0c48783dc295536040610072d2e39b77a82","section":"Sections 5 and 11-13; QA cycles 4-5"}],"validation_ids":["val-task-0004-qa5"]},{"task_id":"task-0005","title":"Condition Snapshot Provenance Correctness Fix","task_class":"CLASS_B","authority_status":"USER_ACCEPTED","accepted_or_approved_commit":"047e4bc7cc1f3c61d25d93c995c009286154e813","domains":["logging_provenance"],"artifacts":["docs/tasks/completed/TASK-0005-condition-snapshot-provenance-correctness.md"],"changed_domains":["logging_provenance"],"changed_paths":["extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","tests/test_experiment_logger.py"],"source_refs":[{"path":"docs/tasks/completed/TASK-0005-condition-snapshot-provenance-correctness.md","commit":"047e4bc7cc1f3c61d25d93c995c009286154e813","blob_oid":"15dfe1bef7d8caaf07c057e5882cdb3e16c00838","sha256":"387698b6c4d9a2fc0274db0a590dbf55e705f532fd9fad1f3705a3aa984542a9","section":"Sections 3 and 9-13"}],"validation_ids":["val-task-0005-qa2"]},{"task_id":"task-0006","title":"Harness Integrity Repair","task_class":"CLASS_B","authority_status":"USER_ACCEPTED","accepted_or_approved_commit":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","domains":["governance","qa_harness"],"artifacts":["docs/tasks/completed/TASK-0006-harness-integrity-repair.md"],"changed_domains":[],"changed_paths":[],"source_refs":[{"path":"docs/tasks/completed/TASK-0006-harness-integrity-repair.md","commit":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","blob_oid":"bd47741ea823601068c8b5729cc84c0ee00f3c5c","sha256":"e4f1e1f9679f2b0e7373dc1a92db8a5b70667ef07d959e824a17818e99db6669","section":"Sections 7, 9, 10, and 13"}],"validation_ids":["val-task-0006-qa1"]}],"experiences":[{"experience_id":"exp-harness-lifecycle-path-and-exact-domain-map","status":"VERIFIED","signatures":[{"signature_id":"harness-stale-task-path","kind":"offline_harness","code":"STALE_PATH_OR_UNKNOWN_DOMAIN","tokens":["docs/tasks/active","docs/tasks/completed","unknown_domain"]}],"domains":["logging_provenance","qa_harness"],"components":["qa_harness"],"paths":["tests/test_experiment_logger.py"],"tests":["tests/test_experiment_logger.py"],"symptom":"Stale TASK-0004 active-path fixtures and an unmapped logger test blocked harness use.","root_cause":"Accepted-task relocation was absent from two fixtures and the exact test lacked a domain map.","verified_solution":"Apply the two exact active-to-completed fixture changes and only logging_provenance:[tests/test_experiment_logger.py], retaining a negative unmapped-path regression.","source_task_id":"task-0006","source_commit":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","source_refs":[{"path":"docs/tasks/completed/TASK-0006-harness-integrity-repair.md","commit":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","blob_oid":"bd47741ea823601068c8b5729cc84c0ee00f3c5c","sha256":"e4f1e1f9679f2b0e7373dc1a92db8a5b70667ef07d959e824a17818e99db6669","section":"Sections 7, 9, 10, and 13"}],"validation_ids":["val-task-0006-qa1"],"environment":{"os":null,"python":null,"kit_application":null,"kit_version":null},"applicability":{"task_classes":[],"domains":["logging_provenance","qa_harness"],"components":["qa_harness"],"environment_tags":[],"versions":[],"notes":"Applicable only on exact matching harness, domain, or logger-test context."},"promotion":{"authority":"RESEARCHER_ACCEPTED_TASK_WITH_INDEPENDENT_QA_PASS","task_id":"task-0006","accepted_commit":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","qa_validation_ids":["val-task-0006-qa1"]}},{"experience_id":"exp-locked-kit-log-acquisition","status":"VERIFIED","signatures":[{"signature_id":"kit-log-file-in-use","kind":"python_exception","code":"OSError:file_in_use","tokens":["OpenText","being used by another process"]}],"domains":["runtime_qa"],"components":["kit_log_acquisition"],"paths":[],"tests":[],"symptom":"TASK-0001 QA cycle 3 could not open the current Kit log although Kit lifecycle checks passed.","root_cause":"The log acquisition used an incompatible file-sharing and lifecycle assumption.","verified_solution":"Use writer-compatible read sharing, bounded retry/deadline/copy, and snapshot-stability gates without weakening size, marker, error, or finalization checks.","source_task_id":"task-0001","source_commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","source_refs":[{"path":"docs/tasks/completed/TASK-0001-runtime-qa-environment.md","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"e4420b5f9858e21a1b75f2095a818b33a2223e1c","sha256":"b0f4c003e3872adcedc198be51fb0262414405d2e3b865d934cd26a329a8f975","section":"Sections 22-27"}],"validation_ids":["val-task-0001-qa4"],"environment":{"os":"Windows","python":null,"kit_application":"llmpda.sim 0.1.0","kit_version":"110.2.0+feature.342835.698af100.gl"},"applicability":{"task_classes":[],"domains":["runtime_qa"],"components":["kit_log_acquisition"],"environment_tags":["Windows"],"versions":["kit:110.2.0+feature.342835.698af100.gl","llmpda.sim:0.1.0"],"notes":"Windows, llmpda.sim 0.1.0, and the exact recorded Kit build only."},"promotion":{"authority":"RESEARCHER_ACCEPTED_TASK_WITH_INDEPENDENT_QA_PASS","task_id":"task-0001","accepted_commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","qa_validation_ids":["val-task-0001-qa4"]}},{"experience_id":"exp-pre-qa-colocated-digest-bypass","status":"VERIFIED","signatures":[{"signature_id":"pre-qa-colocated-digest-bypass","kind":"governance_integrity","code":"FROZEN_OBLIGATION_SELF_ATTESTATION","tokens":["PRE_QA_READY","deleted required obligation","recomputed digest"]}],"domains":["governance","qa_harness"],"components":["pre_qa_gate"],"paths":[],"tests":[],"symptom":"TASK-0004 QA cycle 4 could delete PREQA-006, recompute the co-located digest, and still receive READY.","root_cause":"The candidate controlled both the frozen obligations and their integrity value.","verified_solution":"Use a separately protected anchor, caller-supplied canonical SHA-256, exact approval tuple, and candidate-to-anchor equality.","source_task_id":"task-0004","source_commit":"9451ec2eafcdacabb479e4d95426090889d3d081","source_refs":[{"path":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","commit":"9451ec2eafcdacabb479e4d95426090889d3d081","blob_oid":"35def4f608f24d9f2021d75b6f0d9d84023aec51","sha256":"718bc767b851af16edc3e49becd2e0c48783dc295536040610072d2e39b77a82","section":"QA cycles 4-5 and researcher decision"}],"validation_ids":["val-task-0004-qa5"],"environment":{"os":null,"python":null,"kit_application":null,"kit_version":null},"applicability":{"task_classes":[],"domains":["governance","qa_harness"],"components":["pre_qa_gate"],"environment_tags":[],"versions":[],"notes":"Applicable to the independently anchored Pre-QA trust boundary."},"promotion":{"authority":"RESEARCHER_ACCEPTED_TASK_WITH_INDEPENDENT_QA_PASS","task_id":"task-0004","accepted_commit":"9451ec2eafcdacabb479e4d95426090889d3d081","qa_validation_ids":["val-task-0004-qa5"]}},{"experience_id":"exp-repository-extension-shadowing","status":"VERIFIED","signatures":[{"signature_id":"repository-extension-shadowing","kind":"runtime_provenance","code":"DUPLICATE_EXTENSION_ID_SHADOWED_REPOSITORY_SOURCE","tokens":["/app/exts/devPaths","duplicate ID","repository_extension_selected"]}],"domains":["runtime_qa"],"components":["extension_provenance"],"paths":[],"tests":[],"symptom":"TASK-0001 QA cycle 1 showed that --ext-folder selected the same-ID installed per-user extension, failed repository_extension_selected, and left later runtime checks NOT_EXECUTED.","root_cause":"The ordinary extension search-folder mechanism did not establish repository-source precedence when a duplicate ID was already registered.","verified_solution":"Pass a one-element /app/exts/devPaths pointing directly to the repository extension, enable exact ID llm_pda.simulator-0.8.0, and fail closed unless configured dev path, enabled ID, resolved extension path, module path, and loaded module __file__ all canonicalize beneath the expected repository root; do not alter the installed copy.","source_task_id":"task-0001","source_commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","source_refs":[{"path":"docs/qa/evidence/TASK-0001/20260909T201825254Z-36a123c134a94d24baf56c56a266a013/kit_probe_evidence.json","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"ad65bfcac02062df86f1e6f5e69d9168e819f01c","sha256":"a70ac5cb4c4c5dd341b590143cc03c04950bd9ee9b3d81b835a1d28807e8e423","section":"/checks/repository_extension_selected"},{"path":"docs/qa/evidence/TASK-0001/20260910T020716926Z-c8b0c6f8df884c4f96d0e611923cfe21/kit_probe_evidence.json","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"2fc08800f66197ebc3aebcddd60055ed86cdcabb","sha256":"57a20473045f6b4029bd839ca31772bbd5de85a9c9b74835691116861157bc78","section":"/checks/repository_extension_selected"},{"path":"docs/tasks/completed/TASK-0001-runtime-qa-environment.md","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"e4420b5f9858e21a1b75f2095a818b33a2223e1c","sha256":"b0f4c003e3872adcedc198be51fb0262414405d2e3b865d934cd26a329a8f975","section":"Sections 10, 14-15, and 27-29"}],"validation_ids":["val-task-0001-qa4"],"environment":{"os":"Windows","python":null,"kit_application":"llmpda.sim 0.1.0","kit_version":"110.2.0+feature.342835.698af100.gl"},"applicability":{"task_classes":[],"domains":["runtime_qa"],"components":["extension_provenance"],"environment_tags":["Windows"],"versions":["kit:110.2.0+feature.342835.698af100.gl","llmpda.sim:0.1.0"],"notes":"Windows, llmpda.sim 0.1.0, and the exact recorded Kit build only."},"promotion":{"authority":"RESEARCHER_ACCEPTED_TASK_WITH_INDEPENDENT_QA_PASS","task_id":"task-0001","accepted_commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","qa_validation_ids":["val-task-0001-qa4"]}}],"decisions":[{"decision_id":"dec-class-a-separate-exact-approval","decision_key":"class-a-activation-authority","status":"ACTIVE","statement":"Accepting a task never activates or reinstates CLASS A; only an independently verified exact ACTIVE registry entry with researcher approval for that exact pattern and version can do so.","rationale":"Task acceptance and reusable low-risk pattern authority are separate decisions, and Repository Memory supplies neither authority.","constraints":["Memory cannot activate or reinstate CLASS A","The exact pattern and version require researcher approval"],"domains":["governance","qa_harness"],"components":["class_a_registry"],"paths":["docs/qa/class_a_patterns.json"],"source_task_id":"task-0004","source_commit":"9451ec2eafcdacabb479e4d95426090889d3d081","source_refs":[{"path":"AGENTS.md","commit":"ed505ed37ea917c95188d1f9576020e803150406","blob_oid":"47bd6badce4ff90688c9e5ef15cc1ee4d73d3b95","sha256":"96f66917af4dce466cde7fe539b8c0c3edf2f20ced4e774ff3e0da964679f3ab","section":"Task control"},{"path":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","commit":"9451ec2eafcdacabb479e4d95426090889d3d081","blob_oid":"35def4f608f24d9f2021d75b6f0d9d84023aec51","sha256":"718bc767b851af16edc3e49becd2e0c48783dc295536040610072d2e39b77a82","section":"Sections 5 and 11-13"}],"validation_ids":["val-task-0004-qa5"],"applicability":{"task_classes":[],"domains":["governance","qa_harness"],"components":["class_a_registry"],"environment_tags":[],"versions":[],"notes":"Applies only as a governance constraint, never as activation authority."},"supersedes":null,"superseded_by":null},{"decision_id":"dec-pre-qa-independent-anchor","decision_key":"pre-qa-trust-anchor","status":"ACTIVE","statement":"Frozen Pre-QA obligations are accepted only against a separately protected approved anchor, externally supplied canonical digest, and exact approval tuple.","rationale":"A candidate must not self-attest a changed obligation set.","constraints":["Candidate-to-anchor equality is mandatory","Expected canonical digest is caller supplied"],"domains":["governance","qa_harness"],"components":["pre_qa_gate"],"paths":["docs/qa/pre_qa_anchors/**"],"source_task_id":"task-0004","source_commit":"9451ec2eafcdacabb479e4d95426090889d3d081","source_refs":[{"path":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","commit":"9451ec2eafcdacabb479e4d95426090889d3d081","blob_oid":"35def4f608f24d9f2021d75b6f0d9d84023aec51","sha256":"718bc767b851af16edc3e49becd2e0c48783dc295536040610072d2e39b77a82","section":"QA cycles 4-5 and researcher decision"}],"validation_ids":["val-task-0004-qa5"],"applicability":{"task_classes":[],"domains":["governance","qa_harness"],"components":["pre_qa_gate"],"environment_tags":[],"versions":[],"notes":"Applies to deterministic Pre-QA trust-anchor validation."},"supersedes":null,"superseded_by":null},{"decision_id":"dec-r2-target-and-phase-authority","decision_key":"target-architecture-roadmap","status":"ACTIVE","statement":"TASK-0002 R2 is the approved target architecture with bounded sequential child work C0 -> F1 -> F2 -> F3 -> F4 -> U1 -> U2.","rationale":"R2 authorizes no big-bang implementation; only C0 was authorized then, while F1 and later phases require separate tasks and approval.","constraints":["F1 and later phases require separate approval","No big-bang implementation is authorized"],"domains":["architecture","governance"],"components":["platform_roadmap"],"paths":["docs/tasks/active/TASK-0002-target-modular-platform-architecture.md"],"source_task_id":"task-0002-r2","source_commit":"200f07993a3619afb5899071eb90c22bac48140a","source_refs":[{"path":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","commit":"200f07993a3619afb5899071eb90c22bac48140a","blob_oid":"43738467a3e129b863bbdc16cb6125d32e97d4e5","sha256":"e0e5a211fd09afd74826d4d440264af1b50e22a9de835050585d200ec908f75c","section":"Sections 14.19-14.20 and 17"}],"validation_ids":[],"applicability":{"task_classes":[],"domains":["architecture","governance"],"components":["platform_roadmap"],"environment_tags":[],"versions":[],"notes":"Approved target and phase boundary only; not implementation authorization."},"supersedes":null,"superseded_by":null},{"decision_id":"dec-scenario-condition-separation","decision_key":"scenario-condition-separation","status":"ACTIVE","statement":"Scenario describes the physical world and event sequence; Condition describes the experimental manipulation, and they remain independent concepts.","rationale":"This is a core approved scientific and platform constraint, not implementation authorization.","constraints":["No Scenario and Condition merger or silent semantic change","ScenarioRuntime must not own Condition assignment or HMI personalization"],"domains":["architecture","scientific_semantics"],"components":["condition","scenario_runtime"],"paths":["docs/tasks/active/TASK-0002-target-modular-platform-architecture.md"],"source_task_id":"task-0002-r2","source_commit":"200f07993a3619afb5899071eb90c22bac48140a","source_refs":[{"path":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","commit":"200f07993a3619afb5899071eb90c22bac48140a","blob_oid":"43738467a3e129b863bbdc16cb6125d32e97d4e5","sha256":"e0e5a211fd09afd74826d4d440264af1b50e22a9de835050585d200ec908f75c","section":"Sections 14.1, 14.3, 14.12, 14.19, and 17"}],"validation_ids":[],"applicability":{"task_classes":[],"domains":["architecture","scientific_semantics"],"components":["condition","scenario_runtime"],"environment_tags":[],"versions":[],"notes":"Applies to Scenario and Condition architecture and scientific semantics."},"supersedes":null,"superseded_by":null}],"validations":[{"validation_id":"val-task-0001-qa4","source_task_id":"task-0001","source_commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","qa_cycle":4,"verdict":"PASS","execution":"EXECUTED","checks":["acceptance wrapper","invalid-path wrapper","smoke wrapper"],"environment":{"os":"Windows","python":null,"kit_application":"llmpda.sim 0.1.0","kit_version":"110.2.0+feature.342835.698af100.gl"},"evidence_refs":[{"path":"docs/qa/evidence/TASK-0001/20260910T020716926Z-c8b0c6f8df884c4f96d0e611923cfe21/wrapper_evidence.json","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"c16158ca2512824df04338096c1a6c52b6ce5d10","sha256":"d92d9258f33f98230610e02143609dcf699d7243d87665100e5d1d9aaad17b8b","section":"/"},{"path":"docs/qa/evidence/TASK-0001/20260910T020820205Z-3a2d261043ad4e5b89da18d44212829f/wrapper_evidence.json","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"4fd14ded5039ab536ca62ef7b06405661baa66af","sha256":"772b3aea8a6308f9e5bfecbee1523b6fe6e37ced5aed16c9049d80862823cb48","section":"/"},{"path":"docs/qa/evidence/TASK-0001/20260910T021030909Z-2e91369b5a6b4268a858de543aff099a/wrapper_evidence.json","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"ccd32608bbfead6ec583694c09d35381bd82d916","sha256":"bfe035d6e48ee8076d4e351a686f730bd6c26a4b8204da36ecd944579741bc02","section":"/"},{"path":"docs/tasks/completed/TASK-0001-runtime-qa-environment.md","commit":"516c9ebd1de0a2f7dd0e8fc65c6c0b218d01c9e4","blob_oid":"e4420b5f9858e21a1b75f2095a818b33a2223e1c","sha256":"b0f4c003e3872adcedc198be51fb0262414405d2e3b865d934cd26a329a8f975","section":"Sections 27-29"}],"authorizes_reuse":false},{"validation_id":"val-task-0004-qa5","source_task_id":"task-0004","source_commit":"9451ec2eafcdacabb479e4d95426090889d3d081","qa_cycle":5,"verdict":"PASS","execution":"EXECUTED","checks":["Omniverse NOT_EXECUTED as inapplicable","independent anchor adversarial checks","offline project gates"],"environment":{"os":"Windows","python":null,"kit_application":null,"kit_version":null},"evidence_refs":[{"path":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","commit":"9451ec2eafcdacabb479e4d95426090889d3d081","blob_oid":"35def4f608f24d9f2021d75b6f0d9d84023aec51","sha256":"718bc767b851af16edc3e49becd2e0c48783dc295536040610072d2e39b77a82","section":"QA cycle 5 and researcher decision"}],"authorizes_reuse":false},{"validation_id":"val-task-0005-qa2","source_task_id":"task-0005","source_commit":"047e4bc7cc1f3c61d25d93c995c009286154e813","qa_cycle":2,"verdict":"PASS","execution":"MIXED_CURRENT_AND_REUSED","checks":["74-test discovery current","C0 checkpoint references reused","Omniverse NOT_EXECUTED as inapplicable","Pre-QA references reused","build references reused","project and USD validation references reused","scope classification current"],"environment":{"os":"Windows","python":null,"kit_application":null,"kit_version":null},"evidence_refs":[{"path":"docs/tasks/completed/TASK-0005-condition-snapshot-provenance-correctness.md","commit":"047e4bc7cc1f3c61d25d93c995c009286154e813","blob_oid":"15dfe1bef7d8caaf07c057e5882cdb3e16c00838","sha256":"387698b6c4d9a2fc0274db0a590dbf55e705f532fd9fad1f3705a3aa984542a9","section":"Sections 10 (QA cycle 2), 11, and 13"}],"authorizes_reuse":false},{"validation_id":"val-task-0006-qa1","source_task_id":"task-0006","source_commit":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","qa_cycle":1,"verdict":"PASS","execution":"EXECUTED","checks":["Omniverse NOT_EXECUTED as inapplicable","harness lifecycle paths","logging provenance domain map","offline project gates"],"environment":{"os":"Windows","python":null,"kit_application":null,"kit_version":null},"evidence_refs":[{"path":"docs/tasks/completed/TASK-0006-harness-integrity-repair.md","commit":"2a92cf8587861857c0d6ec6599e09cd6f18fd96a","blob_oid":"bd47741ea823601068c8b5729cc84c0ee00f3c5c","sha256":"e4f1e1f9679f2b0e7373dc1a92db8a5b70667ef07d959e824a17818e99db6669","section":"Sections 10-13"}],"authorizes_reuse":false}],"may_classify_task":false,"may_activate_class_a":false,"may_approve_implementation":false,"may_approve_qa":false,"may_authorize_pass_reused":false,"may_mutate_requirements":false,"may_override_repository_authority":false},"required":true},{"requirement_id":"TASK0-REF-MEMORY-TESTS","verification_type":"test_passes","target":"discover:tests/test_repository_memory.py","required":true},{"requirement_id":"TASK0-REF-PROTECTED-1","verification_type":"path_unchanged","target":"AGENTS.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"TASK0-REF-PROTECTED-2","verification_type":"path_unchanged","target":"docs/XR_WEBXR_GOVERNANCE.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"TASK0-REF-PROTECTED-3","verification_type":"path_unchanged","target":"tools/memory","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"TASK0-REF-PROTECTED-4","verification_type":"path_unchanged","target":"tests/test_repository_memory.py","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** Existing implementation investigation plus Orchestrator
read-only diagnosis; no renewed technical uncertainty. Task-bounded researcher
approval covers this exact metadata repair.

The catalog expects the AGENTS.md file from commit `200f079`; Task 0's accepted
`ed505ed` added required-reading lines, but did not change the cited Task control
section. Worktree bytes equal accepted Task 0 bytes. The proposal is preserved
at `docs/qa/evidence/TASK-0025/task0_authority_reference_proposal.diff`.
No other source reference or decision text changes. Existing memory tests
provide meaningful verification without new implementation-mirroring tests.

Required offline checks: memory validator, `test_repository_memory.py`,
full unittest discovery, frozen exact-value gate, and protected-path/diff review.
No runtime behavior is changed by this metadata repair; XR runtime remains
separately unverified under TASK-0025.

## 8. Orchestrator design decision

**Decision:** APPROVED following the explicit researcher response  
**Approved design revision:** task0-reference-r1  
**Acceptance criteria frozen:** YES

Apply only the reviewed reference replacement. Do not edit the frozen anchor.

## 9. Implementation record

**Implementation Agent status:** Approved metadata repair implemented and offline validation passed; no runtime or QA self-approval.

### Files changed

- `docs/memory/repository_memory_v1.json`: one source-reference line, three fields only (`commit`, `blob_oid`, `sha256`) beneath `dec-class-a-separate-exact-approval`.
- This manifest section 9 and new task-specific evidence under `docs/qa/evidence/TASK-0026/implementation/20261002T190149Z/`.

### Implementation summary

Applied the human-reviewed reference replacement exactly. The AGENTS.md source reference now records
accepted Task 0 commit `ed505ed37ea917c95188d1f9576020e803150406`, blob
`47bd6badce4ff90688c9e5ef15cc1ee4d73d3b95`, and SHA-256
`96f66917af4dce466cde7fe539b8c0c3edf2f20ced4e774ff3e0da964679f3ab`.
The entire parsed catalog was compared against the prior value with only those approved three field
replacements; every other field/status/approval/QA/history value is unchanged. Read-only Git proof confirms
accepted AGENTS.md bytes equal current worktree bytes, the cited Task control section is identical before
and after Task 0, and all protected paths have an empty diff against the accepted baseline.

XR Task 1 source remains unchanged, and its original failed regression/diagnosis evidence is preserved.
No new branch, XR Task 2, runtime launch, package install, commit, push, or policy change occurred.

### Tests added/updated

None. Existing authority/memory tests and all existing simulator/XR tests were rerun without changes.

### Commands executed

- Reviewed `git apply --check` proposal attempt: rejected CRLF patch context before mutation. The exact original
  proposal was then supplied as LF-normalized read-only input to `git apply --check -` and `git apply -`: PASS.
  Original proposal bytes were not edited.
- `python tools/memory/repository_memory.py validate --catalog docs/memory/repository_memory_v1.json --root .`: PASS.
- `python -m unittest discover -s tests -p test_repository_memory.py -v`: PASS, 30 tests.
- `python -m unittest discover -s tests -v`: PASS, 347 tests including 17 XR foundation tests.
- Exact parsed-catalog delta, accepted/current AGENTS.md, cited Task control, and protected-path Git checks: PASS.
- `git diff --numstat -- docs/memory/repository_memory_v1.json`: exactly one line added / one line removed.

Full output, command arguments/exit codes and `scope_proof.json` remain under the evidence path above.
Unchanged project/USD/build checks were not repeated; their prior TASK-0025 outputs remain available and
no affected protected implementation/configuration artifacts changed. The independent QA agent owns any
checkpoint validity/reuse decision.

### Deviations / blockers

None. LF normalization was only patch transport for the reviewed proposal; the resulting catalog diff
is the exact reviewed one-reference replacement. Full regression now passes. XR dependency/default/runtime
limitations remain separately recorded under TASK-0025 and are not changed by this metadata repair.
The external approved anchor was not edited or regenerated.

### Implementation handoff

`READY_FOR_PRE_QA: YES` for the approved Task 0 reference repair.
`READY_FOR_QA: NO` until the Orchestrator's independently anchored gate permits independent QA.
No independent runtime PASS or validated release is claimed.

## 10. QA record

**QA Agent status:** Independent QA completed  
**QA cycle:** 0  
**Overall verdict:** PASS

### Automated/offline validation

All commands independently executed on 2026-10-02, Python 3.12 / Windows,
from `xr/task-01-app-foundation` at HEAD `ed505ed37ea917c95188d1f9576020e803150406`:

- Frozen Pre-QA gate: exit 0, `PRE_QA_READY`; external anchor canonical SHA-256
  `f6fbeba35393f3de915155767fbba206b8204030edd5506da5215a09ac04afb4`
  supplied independently by the Orchestrator; exact approval tuple and candidate-obligation equality verified.
- Memory validator: exit 0.
- `python -m unittest discover -s tests -p test_repository_memory.py -v`: exit 0, 30 tests.
- `python tools/validate_project.py`: exit 0; 42 modules, 8 scenarios, 5 conditions.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: exit 0;
  required interface declarations verified using the documented USDA text fallback.
- `python -m unittest discover -s tests -v`: exit 0, 347 tests.
- `python tools/build_extension.py`: exit 0; normal direct-import v0.8.0 extension ZIP.
  Its SHA-256 is `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`;
  root layout verified and no XR application folder included.

### Omniverse/runtime environment

`NOT_EXECUTED` as inapplicable to this approved metadata-only repair.
No scene/application was launched; no Omniverse, XR, headset, or runtime PASS is claimed.
XR Task 1 remains separately subject to its own independently anchored readiness and QA gate.

### Regression tests

All 347 existing tests passed, including all 30 repository-memory tests.
No PASS checkpoint was reused. Candidate fingerprints were identical before and after QA.
Original TASK-0025 failed regression, diagnosis, and proposal evidence remained unchanged.

### Feature tests

AC-1 through AC-4 independently satisfied. Entire parsed catalog matches the frozen expected catalog
and the accepted baseline catalog with exactly the three authorized reference-field replacements.
The actual catalog Git diff has one added / one removed line. All other catalog fields, statuses,
source references, approval/history values, and authority flags are unchanged.
Current AGENTS.md bytes equal accepted Task 0 bytes; the commit/blob/SHA-256 match the approved tuple.
The cited Task control section is byte-identical before and after Task 0.
Protected memory code/tests, governance/policy, extension, scene, scenario, and condition paths have
empty diffs against accepted Task 0. No production/test/policy repairs were made by QA.

### Edge/adversarial tests

Existing memory drift, stale authority, malformed catalog, approval, and rejection tests executed
within the 30-test memory suite and full regression. Frozen whole-catalog equality and exact-delta
verification reject additional catalog changes. Anchor bytes were unchanged throughout QA.

### Evidence/logs

Full logs and command/exit/timestamp records: `docs/qa/evidence/TASK-0026/qa_cycle_0/`.
Machine-readable verdict: `summary.json`; independent scope/tuple proof: `independent_scope_proof.json`;
independent gate result: `pre_qa_independent.json`; actual catalog diff: `catalog.diff`;
current candidate fingerprints: `candidate_fingerprints_before.json` / `candidate_fingerprints_after.json`.

### Failure details

None.

### Failure classification recommendation

None; recommended route: Orchestrator records this metadata-only PASS, then separately supplies
TASK-0025 `PRE_QA_READY` and authorizes XR Task 1 QA when ready.

## 11. Orchestrator routing decision

**Route:** Metadata repair independently passed; resume XR Task 1 on the same branch.
**QA-triggered repair/retry cycles used:** 0 / 3  
**Retry circuit breaker:** OPEN

The original failure was implementation regression validation, not a QA cycle.
No QA repair count is consumed.

## 12. Researcher handoff

**Ready for researcher:** YES for the metadata-only result; no runtime/release claim.

Release-candidate artifact: None.
Manual review: inspect the one-line catalog diff and retained statuses/authority
flags. The researcher already reviewed and approved the exact proposed repair.

## 13. Researcher decision

`PENDING` for final result; implementation approval is recorded in section 1.
