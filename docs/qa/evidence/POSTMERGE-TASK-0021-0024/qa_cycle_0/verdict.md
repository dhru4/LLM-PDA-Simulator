# Postmerge integration QA: tasks 21–24

**Verdict: PASS** (2026-09-30). This is independent postmerge verification of the researcher-accepted combined tree, not a new study design or release tag.

## Candidate and scope

- Local `main`: `ccbea14` (`Merge task 24 prepared TOR execution`). Its tracked tree is `1e05acc70da96c852dfb9fd3da93ffcc2296c194`, identical to accepted task-24 tip `7e12307`. The delta from task-24 QA candidate `39e6e96` to `7e12307` only moves the task manifest from `active` to `completed` and records researcher acceptance.
- Task branch tips `0c38ee0` (21), `64e6750` (22), `6fa35ae` (23), and `7e12307` (24) are all ancestors of local `main`. All four manifests are in `docs/tasks/completed/` with `USER_ACCEPTED` status.
- Task-24 cycle-7 [final confidence](../../TASK-0024/qa_cycle_7/final_confidence.json) passed 35 strict fresh Kit modes (13 Tier 3, 22 Tier 4) on the same production tree. Its [Tier-2 smoke](../../TASK-0024/qa_cycle_7/tier2_smoke/20260930T224624296Z-9d9a532a0fb44f1cbeaf60fdbefb369c/wrapper_evidence.json) passed. That suite covers fixed and externally prepared paths, selected approved stimuli including synthetic audio, keep/replace and adversarial updates, exact HMI/backend provenance, reset, shutdown, and the explicit live mode. It is reused here because the tracked tree is identical.

## Fresh checks on merged main

All required commands ran from repository root and exited 0. Complete outputs are in this directory.

| Command | Result |
|---|---|
| `python tools/validate_project.py` | PASS; 42 modules, 8 scenarios, 5 conditions ([log](../validate_project.log)) |
| `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` | PASS ([log](../validate_usd_paths.log)) |
| `python -m unittest discover -s tests -v` | PASS; 330 tests ([log](../unittest.log)) |
| `python tools/build_extension.py` | PASS ([log](../build_extension.log)); ZIP SHA-256 `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4` |

One fresh strict Kit run used `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe`, `llmpda.sim.kit`, saved scene `scenes/highway_v4_physics.usda`, and the merged source extension. The QA-only runner and probe were copied into this directory without changing production code. Run `update_replace` [wrapper](update_replace/20260930T232301998915Z-f3635b17120d4ac5969c6933da44558c/wrapper_evidence.json) and [probe](update_replace/20260930T232301998915Z-f3635b17120d4ac5969c6933da44558c/probe_evidence.json) both report PASS; all 28 probe assertions passed. The process exited naturally with code 0, no native assertion, unexpected Kit errors, or residual new Kit PID. Full raw stdout and Kit logs remain beside those files.

The run verified the combined path: selected context was durably disclosed before the external request; external selection resolved approved message `m1` and delivery `d1` into a pretrial frozen plan; START sealed revision 0; a selected-traffic update used `sim.front_vehicle.v1` with only `available` and `gap_m`; the provider returned an authorized `replace` of message ID `m2`; revision 1 retained `d1` and parent digest `daf20ed5ed0ebf77cccb30ba7b88914d6e37d64e0791498da4590495825f08a7`; TOR sent revision-1 digest `7b2fbd0bbfa5eba5a8aae96f90bd17023bfe9a429a05b92f88b95bd65c5045b2` to HMI without another provider request. The HMI rendered the approved updated warning, takeover release was observed, and the participant event log recorded one warning execution with matching provenance. Provider transport was called twice total: once before START and once for the explicit pre-TOR update.

## Limits

The fresh postmerge probe exercised the replacement path, not every edge case again. Exact-tree task-24 cycle-7 evidence supplies the 35-mode full runtime regression. Synthetic QA provider and stimuli were used; the run does not assert the behavior of a live external service or participant-approved study content. No production file was changed for this QA cycle.
