# TASK-0034 - XR Integration Task 8 authorized continuation: dynamic LAN IPv4

**Status:** USER_ACCEPTED
**Created:** 2026-10-13  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0 plus existing XR Task7 and Task8 checkpoints

## 1. Researcher request

The researcher explicitly authorized one additional XR Integration Task8 cycle on
`codex/xr-task-08-demo-exe`, with up to three automatic repair attempts. The latest
instruction removes reopening investigation and behavior from scope: "dont
investigate re openeing behaviour. that is out of scope". This continuation therefore
implements only automatic current private LAN IPv4 detection, coherent HTTPS/WSS
binding and participant URL, and matching trusted IP-SAN certificate generation/use.
No manual configuration edits should be needed when the LAN IP changes. Preserve all
earlier source snapshots, evidence, hashes, checkpoints and accepted behavior.
Commit/push Task8 after independent QA PASS; stop for manual acceptance, no merge/tag.

Researcher steering: "make sure it works when i connect to wifi and not just lan".
LAN here includes physical Wi-Fi as well as wired Ethernet. Explicitly test Wi-Fi-only
selection with Ethernet disconnected and coherent certificate/URL/bindings. Live Wi-Fi
validation depends on the operator connecting the PC; do not change network settings
or claim an unexecuted Wi-Fi hardware test.

## 2. Purpose / user value

Double-click the packaged EXE and use the current same-network participant URL,
without editing IP addresses or manually issuing a replacement leaf certificate.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** Launcher networking, TLS and packaging behavior changes; no exact CLASS A pattern.
**allow_list_pattern_id:** N/A
**allow_list_pattern_version:** N/A
**affected_domains:** Task8 launcher network selection, external certificate setup, private generated config, packaging.
**protected_domains:** Task1-7 source/evidence, original Task33 evidence/manifest, simulator/science/USD/physics, CloudXR and protocol/lifecycle architecture, Task7 unresolved Confirm issue.
**expected_file_scope:** tools/xr_demo_lan.py, tools/xr_demo_runtime.py, tools/build_xr_demo_exe.py, tests/test_xr_demo_lan.py, tests/test_xr_demo_launcher.py, tests/test_xr_demo_packaging.py, docs/XR_DEMO_EXE.md. TASK0034 manifest/evidence and ignored build/dist administrative. GUI/bootstrap and all original Task33 history protected.
**known_pattern_reused:** None

### In scope

- Discover usable physical private IPv4 at each fresh launcher start, filter unsuitable interfaces, report clear failure when none qualifies.
- Reuse existing trusted CA and private external material; verify SAN/chain with TLS verification enabled.
- Coherent generated original-interface/control settings, current participant URL, fresh launch readiness and normal authenticated participant connection without START.
- Build and install EXE; focused negative and changed-IP tests; normal shutdown after completed fresh-launch validation.

### Out of scope

- Reopening/restart investigation, fixes, repeated launch tests, stale lease recovery, second-instance redesign.
- Extreme stop during scene loading, Quest hardware entry/stereo tests, unrelated Task7 regression.
- USD/physics/scientific changes, CloudXR architecture changes, DNS/hostname system, alternate gateway/protocol, authentication/TLS bypass.

## 4. Protected baseline behavior

Preserve all original Task33 QA history including failures, exclusions and 3/3 repair count.
TASK0034 is a separately authorized continuation; it does not reset or erase Task33 history.
Task7 post-ABORT/reconnect START Confirm/look-focus remains unresolved, cause UNKNOWN;
second pinch/START blocked or unexecuted. Never automatically START any trial.
Normal existing ownership and shutdown code stays protected unless a specific networking
resource introduced by this task requires scoped integration.

## 5. Researcher-controlled decisions

No scientific decisions authorized. Private trust installation and firewall/device setup
remain operator setup; no automatic trust or firewall changes.

## 6. Acceptance criteria

- [ ] AC-1 Native current private IPv4 discovery excludes loopback and inappropriate virtual/VPN interfaces where possible; no fixed former LAN IP dependency.
- [ ] AC-2 Both generated existing HTTPS/WSS configs and displayed URL use selected IP and existing ports; templates retain scientific/authentication semantics.
- [ ] AC-3 Trusted leaf SAN matches selected IP; private CA/key remain external; changed-IP handling requires no manual config edits and no TLS bypass.
- [ ] AC-4 Packaged EXE fresh launch reaches native/HTTPS/WSS readiness and normal authenticated participant connection, no trial START; normal cleanup.
- [ ] AC-5 Required automated checks, frozen Pre-QA, independent QA PASS; preserve previous evidence and protected source.
- [ ] AC-6 Updated docs, rebuilt installed EXE, scoped commit/push, no merge/tag; manual acceptance pending.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator /root approved XR8-LAN-R1 2026-10-13; researcher additional-cycle LAN-only scope
**pre_qa_task_revision:** `XR8-LAN-R1`
**pre_qa_source_commit:** `d7d791fe50f9b467a613b9a10db7fc0705ad678c`
**pre_qa_researcher_approval_reference:** `XR8-ADDITIONAL-CYCLE-20261013-LAN-ONLY`
**pre_qa_obligation_digest:** `7711b80467143073a23542e53bb9311bb8406c20d292e6def70a6d23d046de17`

Approved read-only anchor: C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task34-xr8-lan-preqa-anchor.json
Canonical SHA256 supplied independently by root handoff: bd5ff79f7ba66072f4b176efcaf6bc39a7d916bd69a33769a232d7b66dc0eef4.
Implementation must not edit/regenerate anchor or weaken obligations.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0034",
  "freeze_authority": "Orchestrator /root approved XR8-LAN-R1 2026-10-13; researcher additional-cycle LAN-only scope",
  "obligations": [
    {
      "requirement_id": "XR8-LAN-001",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_lan.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-002",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_runtime.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-003",
      "verification_type": "file_exists",
      "target": "tools/build_xr_demo_exe.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-004",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_lan.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-005",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-006",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_packaging.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-007",
      "verification_type": "file_exists",
      "target": "docs/XR_DEMO_EXE.md",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-008",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_lan.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-009",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-010",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_packaging.py",
      "required": true
    },
    {
      "requirement_id": "XR8-LAN-011",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-012",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-013",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/study_service.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-014",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-015",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-016",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-017",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/participant.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-018",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-019",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-020",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-021",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-022",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-023",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-024",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/protocol.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-025",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/wss_transport.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-026",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-027",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/config/extension.toml",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-028",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/__init__.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-029",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-030",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-031",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/package.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-032",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/index.html",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-033",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/style.css",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-034",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.html",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-035",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-036",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/copy.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-037",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/client.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-038",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/app.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-039",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/interaction.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-040",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/panel.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-041",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/media.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-042",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/dependencies.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-043",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/README.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-044",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/cloudxr.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-045",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/CLOUDXR-LICENSE",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-046",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/cloudxr-package.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-047",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/iwer.min.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-048",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/IWER-LICENSE",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-049",
      "verification_type": "path_unchanged",
      "target": "tools/launch_xr_interface.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-050",
      "verification_type": "path_unchanged",
      "target": "tools/serve_xr_participant.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-051",
      "verification_type": "path_unchanged",
      "target": "tools/fetch_xr_participant_dependencies.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-052",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_protocol.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-053",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_preparation.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-054",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_audit.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-055",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_composition.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-056",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_web_host.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-057",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_launch.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-058",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/app.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-059",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/input.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-060",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/media.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-061",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/security.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-062",
      "verification_type": "path_unchanged",
      "target": "docs/XR_PARTICIPANT_INTERFACE.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-063",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-064",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_warning_view.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-065",
      "verification_type": "path_unchanged",
      "target": "docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-066",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-067",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-068",
      "verification_type": "path_unchanged",
      "target": "tools/launch_kit1103.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-LAN-069",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

**Research handoff:** `RECOMMEND_DESIGN_REVIEW`

Detailed design artifact: `docs/qa/evidence/TASK-0034/research/dynamic_lan_design_r1.md`. Production read-only; no native/runtime launch/process investigation/reopening work occurred. Safe setup discovery confirms existing canonical LAN templates use wildcard binds/former10.31.60.196 authority, ports19444/19443 and lan_approved true; existing trusted sibling CA certificate/key and mkcert1.4.4 are present.

Recommend stdlib ctypes GetAdaptersAddresses(AF_INET)+GetIfEntry2, qualified complete Win64 structs, bounded parser and preferred RFC1918 physical Ethernet/Wi-Fi only; reject tunnel/VPN/virtual/loopback/APIPA/public/unusable interfaces. Prefer gateway then interface metric with stable tie-break; no internet/hostname/UDP route fallback. Specific chosen IP binds both copied original HTTPS/WSS configs and appears coherently in authorities/origin/origins/URL. No change to original templates, protocol/auth/catalog/context/media/conditions/trial identities.

Exact additive launcher profile v2 selects dynamic_lan_ipv4 and external mkcert_executable; v1 stays static. Existing pinned tool SHA256 d2660b50a9ed59eada480750561c96abc2ed4c9a38c6a24d93e30e0977631398, bytes4896256. Require exact existing rootCA.pem+rootCA-key.pem and private physical ACL paths before invocation to prevent implicit CA creation. Generate only new run-owned IP-SAN leaf/key with CAROOT exact existing CA, hidden shellFalse bounded subprocess, sanitized frozen DLL/PATH, DEVNULL output, no install/trust/firewall changes. Verify unchanged issuer files and existing trusted TLS/key/SAN checks. Register partial output files before issuance for unchanged cleanup. Generate finite credentials after certificate work; no secrets in bundle/URL/logs.

Exact proposed seven-file scope: tools/xr_demo_lan.py NEW; tools/xr_demo_runtime.py; tools/build_xr_demo_exe.py; tests/test_xr_demo_lan.py NEW; tests/test_xr_demo_launcher.py; tests/test_xr_demo_packaging.py; docs/XR_DEMO_EXE.md. No GUI/bootstrap/Task33/history/Task7/governance changes. Three focused discover suites, exact proposed method names and failure/ABI/real-leaf tests are in report; changed-IP fixtures are offline and do not reopen launcher. Normal four checks/build/inventory remain required.

Fresh QA: one actual packaged current-IP pinned native launch, HTTPS/WSS/trusted displayed LAN URL, unchanged normal participant enrollment/Connect and accepted v4 authenticated connection without trial commands, then normal cleanup including added leaf/key. No reopening/restart/repeated tests/stale-lease recovery/stop-during-load/Quest or Task7 Confirm work. Independently reuse eligible unchanged evidence and preserve all failures/baseline14,535 files. No scientific decision or authentication/TLS bypass needed; host/Quest CA trust and private network access remain existing one-time setup/manual physical acceptance.

## 8. Orchestrator design decision

**Decision:** APPROVED  
**Approved design revision:** XR8-LAN-R1  
**Acceptance criteria frozen:** YES

Approved Research dynamic_lan_design_r1.md: ctypes native physical adapter selection, RFC1918 only; explicit v2 dynamic profile with pinned external mkcert and preexisting private CA; fresh per-run leaf and coherent copies, unchanged v1 static semantics. No GUI/bootstrap/lifecycle/reopening changes. No trust install/download. Freeze scope and validate real IP/TLS/authenticated zero-trial connection, with changed-IP behavior tested without modifying host network.

Root approved Research's pre-QA API clarification: Windows lifetime `0xffffffff`
means infinite and is eligible for a preferred physical static IPv4. Require plain
integer lifetimes in `1..0xffffffff` inclusive, with all existing selection filters.
This corrects a documented API assumption inside the approved usable-LAN requirement;
scope, acceptance, three frozen discover obligations and anchor remain unchanged.
No QA was started and no automatic repair attempt was consumed.

## 9. Implementation record

**Implementation Agent status:** COMPLETE
**Implementation handoff:** READY_FOR_PRE_QA: YES; independent QA pending.

Implemented exactly seven approved files: tools/xr_demo_lan.py NEW,
tools/xr_demo_runtime.py, tools/build_xr_demo_exe.py, tests/test_xr_demo_lan.py NEW,
tests/test_xr_demo_launcher.py, tests/test_xr_demo_packaging.py,
docs/XR_DEMO_EXE.md. Before-edit source/build receipts and original EXE snapshot
(build/xr-demo-task34-before.exe) are retained. New source receipt independently
confirms GUI/bootstrap byte-identical; all original Task33 history/evidence and
Task7 source remain untouched. No reopening/restart investigation, fixes or tests
were added; no native application launch, adapter configuration, trust/firewall
change, profile migration/install or Git commit/push by Implementation.

Windows discovery uses complete Win64 Adapter448/Unicast64/Gateway32/IfRow1352
layouts, System32 IP Helper, bounded length/pointer/string/cycle checks and finite
three-attempt buffer allocation. Native physical flags/LUID/index/type/oper/admin/
media state and preferred RFC1918 unicast admission exclude inappropriate addresses
and virtual/VPN interfaces. Selection follows gateway/interface metric/Ethernet-tie/
stable ordering; conflict/ambiguity fails closed. Research's approved lifetime
addendum accepts documented static infinite0xffffffff, with exact positive uint32
integer/type bounds and unchanged DAD/physical filtering. Physical Wi-Fi type71 is
fully eligible, including Ethernet-down and Wi-Fi-only fixtures. No hostname/public
UDP/route/loopback fallback. Immediately before Kit, selected LUID/IP is rechecked
and locally bindable; change fails lan_changed rather than reconfiguring a session.

Explicit additive profile2 authorizes dynamic endpoints and pinned external mkcert;
exact profile1 remains static. Before any issuer subprocess, private physical
owner/SYSTEM/Admin paths and exact tool4896256bytes/SHA256d2660b50... are checked,
with existing rootCA.pem+rootCA-key.pem and CA trust input. Both CA identities/bytes
are internally compared after success or tool failure, with no key digest/payload
in evidence. Hidden shellFalse bounded20s issuance uses exact CAROOT and fixed
run-owned leaf/key names, DEVNULL output, frozen child DLL/PATH handling and no
install/root generation/download. Partial outputs are registered before invocation
for unchanged cleanup. Fresh finite proof/grant are created after certificate work.

Only fresh copies change approved address/authority/origin/origins/cert/key, with
specific selected-IP binds, unchanged ports and coherent single-origin LAN policy.
All catalog/context/permissions/protocol/media/scientific fields and templates are
preserved. Original strict config/TLS/key/chain/expiry/IP-SAN validators and original
Kit/gateway/HTTPS lifecycle remain authoritative. Existing GUI receives bounded
selected adapter/IP text through its existing message/diagnostic path, then shows
current URL; GUI/bootstrap/cleanup code was not altered.

Actual current read-only snapshot selects Wi-Fi type71 at10.251.41.98, metric35,
gateway present, selected LUID19985273102270464. It is detected dynamically and not
hardcoded. Evidence windows_adapter_snapshot.json contains current native scalars
and independently qualified ABI sizes. Real external leaf fixtures passed exact
pinned issuance, current-IP and synthetic Wi-Fi IP SAN, trusted chain/key/hostname,
wrong-IP rejection, actual private ACL checks and actual original configuration
admission with unchanged approved templates. No network adapter was changed by us.

Final artifact dist/xr-demo/LLM-PDA-XR-Demo.exe:12,938,332bytes; SHA256
b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63.
Actual PYZ211 includes xr_demo_lan and all required19 modules, no forbidden external
modules/secret/CA/mkcert assets. Python/Tk/PyInstaller versions remain unchanged.
All seven source hashes and build/collection receipt are retained under implementation.
All final commands exit0: three focused suites73 tests3.222s, full590 tests57.796s,
project validation, approved USD paths (USDA fallback), normal extension build and
actual onefile/windowed EXE build. Host checks use verified private external TEMP/TMP.
Earlier incremental successful checks are preserved; no QA verdict is inferred.

Root handles guarded external profile v2 migration/installation, exact new artifact
admission, frozen69-obligation anchored gate and independent QA. Required new QA is
ONE fresh actual Wi-Fi/current-IP native launch, trusted WSS/HTTPS/current URL,
normal public enrollment/Connect authoritative v4 status without trial commands,
then unchanged normal owned cleanup including leaf/key. Reopening/restart/repeated
launch/stop-during-load/Quest/Task7 Confirm actions remain excluded. Task7 unresolved
Confirm/look-focus remains UNKNOWN/unfixed; no merge/tag/manual acceptance or blanket
Task7 PASS. Missing physical LAN/tool/CA/trust/firewall/client network remains clear
setup failure; no active-session IP reconfiguration. No design blocker/deviation.

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 3, test-only resume after two TEST_ERROR attempts
**Overall verdict:** PASS for corrected final acceptance

QA cycle1 overall FAIL, primary TEST_ERROR. Independent69 anchored gate,73 focused tests, full590 tests55.183s and all other three normal checks PASS; installed/source/inventory/protected14,535 admission PASS. Actual physical Wi-Fi10.251.41.98 selected, native scene/service/gateway/media ready EMPTY/paused, specific WSS/HTTPS binds, trusted generated leaf IP SAN and six HTTPS200 pages/assets PASS. Public enrollment and bootstrap succeed, but QA helper erroneously calls server-response-only protocol.encode for outgoing hello; server=True decoder rejects locally before hello sent. No candidate failure/production repair. Exact failed source/receipt/raw logs retained in docs/qa/evidence/TASK-0034/qa_cycle_1; test_error_report.md and offline qa_protocol_check.py prove corrected client envelope contract.

Root authorizes test-only corrected fresh scoped acceptance under qa_cycle_1/resume_1 after verifying normal exact-owned cleanup, preserving prior evidence. This is not a reopening/restart behavior test; no repeated-confidence/second-instance/stale-lease/scene-loading Stop investigation. Counter remains0/3. No grant injection, trial command or Quest action.

Cycle2/resume_1 overall FAIL TEST_ERROR: hello/status accepted and actual native connected=true EMPTY/paused captured, but QA guessed public status['state']; exact safe_status v4 has only flags/selected_id/reason. Ordinary cleanup4.686s, exact PIDs/run/lease/listeners absent before root-authorized resume2. Both failed exact harness sources, receipts and raw logs remain unchanged. Root required full remaining harness contract audit before final acceptance; resume_2/harness_contract_audit.json PASS executes exact corrected command offline for hello/status/catalog with original v4 codecs and verifies bootstrap/catalog/status/GUI/native schemas and serialization. No production edits; QA-only prelaunch quoting/offline syntax corrections also uncounted.

Cycle3/resume_2 overall PASS: final valid fresh installed b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63 reaches native readiness26.079s on physical Wi-Fi type71/current10.251.41.98 while Ethernet Down. Specific WSS19443/HTTPS19444 binds, generated trusted IP SAN, coherent copied fields/unchanged templates and six HTTPS200 pages/assets PASS. Normal public enrollment303/cookie/bootstrap200 then accepted original authenticated v4 hello/status/catalog; grant obtained from public bootstrap only. Authoritative participant connected=true/no running/no selection/noSTART; native EMPTY/paused connected=true and GUI visibly reports authenticated connection/current URL. This is approved public route/protocol execution, not browser Connect UI/Quest/EnterXR.

Normal launcher close after valid acceptance cleans exact Kit32692/media/gateway/HTTPS plus owned leaf/key/config/run/lease in4.144s, no Save/Don'tSave/native window actions/cancellation, unrelated process sentinel survives. Actual fresh proof/public grant/cookie literal scan over Task34 evidence/raw logs finds zero matches; no PEM/key payload copied. CA/key/templates/scene unchanged. Final all14,535 protected files/main/GUI/bootstrap/seven candidate source receipts/installed EXE unchanged; exact owned PIDs/listeners/run/lease absent. No reopening behavior/secondinstance/stale-lease/scene-loading Stop/regression/trial/headset action. Three native attempts occurred due two QA-only errors; only final one is complete valid acceptance, no implementation repair counted. Full report/machine receipt: docs/qa/evidence/TASK-0034/qa_cycle_1/resume_2/report.md and final_verdict.json. TASK33 history3/3 and Task7 Confirm/look-focus UNKNOWN/unfixed preserved. Scoped post-QA commit/push and researcher handoff remain root-owned; no merge/tag/manual acceptance.

## 11. Orchestrator routing decision

**Route:** READY_FOR_USER; COMMIT/PUSH_HELD_BY_RESEARCHER

**QA-triggered repair/retry cycles used:** 0 / 3 within this explicitly authorized continuation.

**Retry circuit breaker:** OPEN

Initial QA failure and QA harness/test errors do not consume implementation repair attempts.
Preserve each attempt. After three unsuccessful repair attempts stop for researcher direction.

### QA harness correction authorization

Initial native Wi-Fi run reached correct IP-bound HTTPS/WSS readiness, matching IP
SAN and public enrollment/bootstrap. QA used the server-response encoder for a
client hello; it rejected the test envelope before hello transmission. Root routes
this as `TEST_ERROR`: preserve failure evidence, correct only the QA client envelope
against the unchanged public contract, and run a fresh acceptance attempt. This is
test correction, not reopening behavior investigation or a production repair.
The authorized continuation's implementation repair count remains **0 / 3**.

QA resume 1 accepted the authenticated hello and status read; native status showed
connected=true, EMPTY and paused. A second test-only assertion expected a `state`
field absent from the existing public safe-status projection. Root again classifies
`TEST_ERROR`, preserves the attempt, and requires a complete offline contract audit
of the remaining harness before a fresh resume 2 acceptance attempt. This is not a
production repair or reopening investigation; the counter remains **0 / 3**.

## 12. Researcher handoff

**Ready for researcher:** YES - independent QA PASS; commit/push held by latest researcher instruction

Fresh Wi-Fi native/TLS/authenticated public connection and cleanup passed. Rebuilt installed EXE and updated setup docs are ready for manual acceptance. Researcher subsequently instructed do not commit yet: no new Task8 commit/push occurred; changes already staged remain uncommitted. See docs/qa/evidence/TASK-0034/orchestrator/final_handoff.md for exact artifact, dependencies, tests, limitations and deferred Git byte-preservation work.

## 13. Researcher decision

PENDING. No merge/tag before manual acceptance.


## Researcher manual acceptance - 2026-10-14

Researcher explicitly stated "i manually accept task 8" in the XR Task 9 request.
The accepted cumulative Task 8 checkpoint is cdad92a; latest installed EXE
SHA-256 32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4.
Status is USER_ACCEPTED. Earlier QA failures, scope exclusions, counters and
limitations remain historical evidence and are not rewritten as PASS.
This acceptance does not accept Task 9 or authorize a validated tag here.
Manifest moved to completed under DEVELOPMENT_WORKFLOW; this appended entry
supersedes earlier pending-acceptance text only.
