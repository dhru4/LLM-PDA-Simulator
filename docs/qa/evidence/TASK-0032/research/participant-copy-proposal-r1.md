# TASK-0032 participant copy proposal r1

**Proposal for researcher approval; not authorized participant wording.** Reuse host-approved catalog labels/descriptions verbatim. Never derive participant text from scenario filenames, internal errors, Condition/provider state or paths. All dynamic display is bounded and rendered as text. This list is finite; Implementation must not add synonyms or interpolate raw backend/vendor errors. Labels supplied in the task request are retained. A short status and relevant feedback suffice; technical diagnostics belong outside the main interface.

| ID | Exact proposed string |
|---|---|
| connect | Connect |
| enter_xr | Enter XR |
| start | START |
| reset | RESET |
| exit | EXIT |
| confirm | Confirm |
| cancel | Cancel |
| previous | Previous |
| next | Next |
| choose | Choose a demo |
| instruction | Look at a button and pinch to select. |
| connecting | Connecting… |
| connected | Connected |
| loading | Loading demo… |
| preparing | Preparing demo… |
| ready | Ready |
| running | Running |
| complete | Complete |
| resetting | Resetting demo… |
| stopped | Demo stopped. |
| no_demos | No approved demos available. |
| simulator_unavailable | Simulator unavailable. |
| xr_unavailable | XR unavailable. |
| permission_denied | Permission denied. |
| eye_unavailable | Eye gaze unavailable. |
| head_source | Head-look selection |
| simulated_source | Simulated input |
| hand_unavailable | Hand tracking unavailable. |
| look_unavailable | Look tracking unavailable. |
| disconnected | Connection lost. Demo may still be running. |
| stream_lost | View lost. Demo may still be running. |
| unknown_result | Result unknown. Please ask the operator. |
| start_rejected | Could not start the demo. |
| reset_rejected | Could not reset the demo. |
| selection_rejected | Could not load the demo. |
| stale_selection | Demo changed. Choose again. |
| stop_unconfirmed | Could not confirm stop. Please ask the operator. |
| audit_failed | Command record failed. Please ask the operator. |
| start_confirmation | Start this demo? |
| reset_confirmation | Reset this demo? |
| exit_confirmation | Exit this demo? |

Input source text reflects actual capability. Proposed first implementation uses local head-look, not inferred eye gaze. Eye unavailable is a capability message, not a request to calibrate or fake eye tracking. Simulated source must be identified in emulator QA; it is not physical-device evidence. Input-loss messages disable activation until valid tracking and pinch release return. No gaze value is displayed, sent as app-data or added to research logging.

## Proposed EXIT behavior requiring approval

EXIT opens the confirmation; Cancel/dismiss performs no command. For a confirmed currently running trial, request the existing authenticated ABORT exactly once. An accepted durable receipt followed by fresh authoritative nonrunning status permits the interface to show Demo stopped and end local XR/media/control resources. Accepted with audit failure is not durable success; rejected/unknown outcomes must display the corresponding approved feedback and must not claim stopped or automatically retry. Do not manufacture RESET/ABORT on reconnection, view/tracking loss or timeout.

For a fresh authoritative completed or otherwise coherently nonrunning status, confirmed EXIT only ends local resources; it does not change the completed scientific outcome or send ABORT/RESET. If current lifecycle status is unavailable or an ABORT result is unknown, programmatic EXIT cannot promise trial termination; show stop_unconfirmed/unknown_result. A user's OS/browser-forced XR exit remains possible and only disposes local resources, preserving the warning that the demo may still be running. Operator intervention is required to resolve unconfirmed world state. No browser close handler can guarantee ABORT delivery.

The operator chooses approved demo bundles/context before launch. Participant selection never changes Condition, mode, identity or personalization and START always requires a fresh valid authoritative permission/readiness reply plus explicit confirmation. This copy/EXIT proposal does not authorize production changes or relax media/device/native QA gates.
