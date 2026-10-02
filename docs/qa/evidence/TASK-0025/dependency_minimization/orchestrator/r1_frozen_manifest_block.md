### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator
**pre_qa_task_revision:** `xr-task-01-r1`
**pre_qa_source_commit:** `ed505ed37ea917c95188d1f9576020e803150406`
**pre_qa_researcher_approval_reference:** `2026-10-02-researcher-pasted-xr-task-01-request`
**pre_qa_obligation_digest:** `9f085d751327852bbe3a7b6335044f4ab5875c0b10909473cd31b76f95d71e1c`

Approved read-only anchor: `C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/xr-task-01-preqa-anchor.json`.
Canonical anchor SHA-256 was frozen before implementation and supplied separately
by the Orchestrator: `3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da`.
This metadata is an audit reference, never a caller default/trust source.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0025","obligations":[{"requirement_id":"XR1-FILE-1","verification_type":"file_exists","target":"apps/llmpda.sim.kit","required":true},{"requirement_id":"XR1-FILE-2","verification_type":"file_exists","target":"apps/llmpda.sim.xr.kit","required":true},{"requirement_id":"XR1-FILE-3","verification_type":"file_exists","target":"apps/application_provenance.json","required":true},{"requirement_id":"XR1-FILE-4","verification_type":"file_exists","target":"tools/launch_simulator.py","required":true},{"requirement_id":"XR1-FILE-5","verification_type":"file_exists","target":"tools/validate_applications.py","required":true},{"requirement_id":"XR1-FILE-6","verification_type":"file_exists","target":"tests/test_xr_application_foundation.py","required":true},{"requirement_id":"XR1-FILE-7","verification_type":"file_exists","target":"docs/XR_APPLICATION_ARCHITECTURE.md","required":true},{"requirement_id":"XR1-CONFIG-AND-LAUNCH-TESTS","verification_type":"test_passes","target":"discover:tests/test_xr_application_foundation.py","required":true},{"requirement_id":"XR1-PROTECTED-1","verification_type":"path_unchanged","target":"extension","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-2","verification_type":"path_unchanged","target":"scenes","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-3","verification_type":"path_unchanged","target":"scenarios","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-4","verification_type":"path_unchanged","target":"conditions","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-5","verification_type":"path_unchanged","target":"docs/XR_WEBXR_GOVERNANCE.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-6","verification_type":"path_unchanged","target":"AGENTS.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-7","verification_type":"path_unchanged","target":"tools/qa","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true}]}
```
