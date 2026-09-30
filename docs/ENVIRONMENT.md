# Validated Runtime Environment

Environment reported from the lab machine on 2026-09-08:

| Component | Value |
|---|---|
| Application name | `llmpda.sim` |
| Application version | `0.1.0` |
| NVIDIA Omniverse Kit | `110.2.0+feature.342835.698af100.gl` |
| Kit Python | `3.12.13` |
| Python compiler | MSC v.1929 64-bit (AMD64) |
| OS | Windows 11, `10.0.26200` |
| Validated extension | `llm_pda.simulator-0.8.0` |
| Extension package version | `0.8.0` |
| Main saved scene | `highway_v4_physics.usda` |

Treat this as the reference environment when diagnosing API/version-specific behavior.
Changes to Kit or the custom application should be recorded here before claiming a new
validated baseline.

## Codex shell helper recovery

On Windows, `exec_command` can fail before launching any process with
`helper_unknown_error: setup refresh had errors`. Retrying with a different
ordinary shell or through computer use did not resolve this failure in
TASK-0023. A narrowly scoped escalated shell call did work:

- Set `shell` to `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` and `login` to `false`.
- Set `sandbox_permissions` to `require_escalated`, with a justification naming the exact blocked action.
- Keep the command and `prefix_rule` as narrow as possible. For initial diagnosis, use a read-only
  `Get-Content -LiteralPath '<exact repository file>'` with `prefix_rule: ["Get-Content"]`.
- Inspect the result and request separate narrow escalations for later Git or validation commands if
  the ordinary helper remains unavailable. Escalation is reviewed automatically; it is not blanket
  authorization for unrelated commands.

This is an execution-environment workaround, not a simulator or Kit fix. Do not infer that a failed
command ran, and do not weaken repository validation or QA gates because of the helper failure.
