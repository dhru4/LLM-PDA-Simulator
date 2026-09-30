# TASK-0021 - Versioned Warning Stimulus Library

**Status:** USER_ACCEPTED
**Created:** 2026-09-29
**Owner:** Orchestrator
**Baseline version:** v0.8.0; source commit `564aac86d1cab14efac368964c74d5e43270b3de`
**Branch:** `codex/task-0021-warning-stimulus-library`

## 1. Researcher request

Create a general, versioned library of approved warning message and delivery stimuli so an external personalization system can later select stable stimulus IDs instead of supplying unrestricted participant-facing text or HMI parameters. Each message has an ID, exact text, and optional descriptive metadata. Each delivery entry has an ID and only executable, later calibratable HMI parameters. Resolve a selected message and delivery to the existing `WarningPlan`, preserving both IDs, library version and deterministic digest, and independent message/delivery selection sources. Keep HMI unaware of library selection; retain existing development Conditions. Avoid study-specific personalized/fixed or M0/M1/D0/D1 assumptions. Tactile remains generally supported but need not be an approved prototype stimulus. Bound and validate message structure without complex readability scoring. The researcher subsequently clarified that an audio delivery must be able to speak the selected message text when needed, while retaining independent tone-only delivery. Speech is optional, not automatic for every warning. The researcher also explicitly excluded any redesign of the current external personalization interface into a selector/recommender from this task; that future integration is separate work. For task 21 QA, the researcher further clarified that software playback through the speakers is sufficient even if they cannot manually hear it now; physical listening and acoustic measurement may remain for later manual lab acceptance.

## 2. Purpose / user value

Establish a reproducible, auditable stimulus definition and resolution boundary upstream of participant-facing HMI execution. Library identity and selection provenance must let analysis distinguish exact delivered stimuli across library revisions; later external selection integration can use this boundary.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** New architecture boundary and schema affecting warning provenance, HMI audio execution, logging, and experimental reproducibility. Full applicable regression is required.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** stimulus configuration, warning resolution, WarningPlan provenance, optional speech execution, logging, documentation, tests.
**protected_domains:** existing external request/response and provider behavior, Scenario/Condition JSON semantics, physical vehicle and traffic, participant data, shutdown/reset behavior, provider scope.
**expected_file_scope:** New `warning_stimuli.py`, packaged library assets or template, offline asset authoring/validation tooling, `hmi.py` execution support, package validation, focused tests, `docs/WARNING_STIMULI.md`, and additive experiment-schema documentation. Existing Condition, external provider/contracts/sources, ScenarioManager TOR, scene/USD, traffic, physics, and participant-data files are protected.
**known_pattern_reused:** `None`

### In scope

- Versioned message and delivery stimulus definitions with deterministic library digest, including optional spoken rendering of selected message text.
- Strict structural validation and fail-closed lookup of selected IDs.
- General resolution to the current `WarningPlan` with complete stimulus and selection-source provenance.
- General resolution API upstream of HMI while preserving existing development Conditions.
- Deterministic unit/integration tests, documentation, and applicable runtime QA.

### Out of scope

- New experimental conditions, factor labels, or study-specific mapping rules.
- Changes to the current external personalization request/response interface or provider behavior; selector/recommender integration is a separate task.
- Inventing approved participant wording, HMI intensity calibration, or personalization policy.
- Tactile hardware stimulus approval, NLP readability scoring, or study-specific spoken-word phrasing.

## 4. Protected baseline behavior

- Existing Scenario and Condition JSON retain their meanings, including current fixed/development Conditions.
- Existing external personalization request/response and raw development proposal behavior remain unchanged.
- HMI continues to execute a resolved `WarningPlan` without selecting experimental stimuli.
- Existing auditory tone execution remains available and is never replaced by mandatory speech.
- No personalized/AI request silently falls back to a fixed warning.
- Reset, re-enable, logging, and shutdown remain deterministic, rerun-safe, and non-overwriting.
- Ego remains PhysX; traffic remains deterministic and kinematic; perception remains read-only.

## 5. Researcher-controlled decisions

- Exact participant-facing approved message text and approval state require researcher authority.
- Exact approved delivery parameter values, speech voice/rate/volume, and HMI intensity levels require researcher calibration/approval.
- Any change to study Conditions, personalization rules, or external LLM prompts requires explicit researcher approval.

## 6. Acceptance criteria

- [x] AC-1. A library document has an explicit schema/version and deterministic SHA-256 identity over canonical content; content change changes the digest, and equivalent serialization does not.
- [x] AC-2. Message IDs and delivery IDs resolve only to validated entries; malformed, unknown, unapproved, or non-executable entries fail closed before HMI execution.
- [x] AC-3. Message text is nonblank, length-bounded, and presentation-safe under simple structural rules.
- [x] AC-4. Delivery definitions use only supported executable HMI fields, including independently selectable tone and spoken-text execution; no prototype tactile approval is implied.
- [x] AC-5. General resolution of message ID plus delivery ID produces the existing `WarningPlan` shape, including both IDs, library version/digest, and independent selection sources.
- [x] AC-6. HMI remains selection-unaware; when the resolved plan is explicitly executed and logged, the actual result and plan retain provenance needed to identify the selected library entries.
- [x] AC-7. Existing development Conditions, external provider protocol, and fixed/no-warning behavior retain their semantics. The resolver itself rejects invalid selections without substituting another warning.
- [x] AC-8. Required automated checks and independent Omniverse QA tiers execute and pass before researcher handoff.
- [x] AC-9. When a delivery enables speech or tone, Kit verifies the exact hashed packaged WAV and the Windows playback call succeeds on the configured output without a backend error; the execution record identifies the selected WAV, intended components, and playback-call success/failure. Reset and shutdown stop active playback without stale replay. Physical audibility, pronunciation, onset, duration, and acoustic-level measurement are deferred from task 21 QA by the researcher's explicit clarification; playback-call success must not be described as proof that a participant heard the sound.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approval TASK-0021-R2
**pre_qa_task_revision:** `TASK-0021-R2`
**pre_qa_source_commit:** `564aac86d1cab14efac368964c74d5e43270b3de`
**pre_qa_researcher_approval_reference:** `TASK-0021-RESEARCHER-AUDIO-QA-CLARIFICATION-2026-09-29`
**pre_qa_obligation_digest:** `3f09e79962bf3fcb3ec40a22f0ebbd826d2aff676528813477d9b369495d40d4`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0021-v2.json`
Expected canonical anchor SHA-256: supplied independently by the Orchestrator to the gate and QA; never trusted or defaulted from this manifest or candidate files.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0021",
  "obligations": [
    {
      "requirement_id": "PREQA-001",
      "description": "Stimulus library contract and resolver module exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_stimuli.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-002",
      "description": "Stimulus library schema, canonical digest, resolver and asset tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_warning_stimuli.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-003",
      "description": "Existing WarningPlan and provider-scope regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_warning_decision",
      "required": true
    },
    {
      "requirement_id": "PREQA-004",
      "description": "Existing Condition semantic regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_condition_model",
      "required": true
    },
    {
      "requirement_id": "PREQA-005",
      "description": "Existing external provider protocol and lifecycle regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_provider.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-006",
      "description": "Existing logger and non-overwrite regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_experiment_logger",
      "required": true
    },
    {
      "requirement_id": "PREQA-007",
      "description": "Existing ScenarioManager and TOR seam regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_scenario_manager_seams",
      "required": true
    },
    {
      "requirement_id": "PREQA-008",
      "description": "Stimulus library developer and researcher use documentation exists",
      "verification_type": "file_exists",
      "target": "docs/WARNING_STIMULI.md",
      "required": true
    },
    {
      "requirement_id": "PREQA-009",
      "description": "External provider contract is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_provider.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-010",
      "description": "External typed contract is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_contracts.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-011",
      "description": "External source/request mapping is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_sources.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-012",
      "description": "Condition normalization and validation are unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-013",
      "description": "Automatic TOR and external completion routing are unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-014",
      "description": "Scenario scientific schema is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-015",
      "description": "Read-only perception is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-016",
      "description": "PhysX ego behavior is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-017",
      "description": "Deterministic traffic behavior is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-018",
      "description": "Saved USD scene is unchanged",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    },
    {
      "requirement_id": "PREQA-019",
      "description": "Pre-QA trust harness is unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "564aac86d1cab14efac368964c74d5e43270b3de"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

`warning_decision.py` builds `llm_pda_warning_plan_v1` from the normalized Condition. `condition_manager.py` owns the active Condition and warning-plan lifecycle. `scenario_manager.py` creates the TOR plan, calls `HMIManager.present_warning_plan`, and sends the exact plan and HMI execution result to `experiment_logger.py`. `hmi.py` executes visual text and a generated auditory **tone** through asynchronous `winsound.PlaySound`; it does not currently speak message text. The present audio backend can stop an active WAV via `PlaySound(None, 0)`. The separate external v1 path still accepts raw message/modality proposals. Task 21 does not change that interface or restrict it; existing Condition and external behavior remain intact.

### Recommended solution

1. Add a pure Python, Kit-free `warning_stimuli.py` contract. A library document declares exact schema `llm_pda_warning_stimulus_library_v1`, a non-empty explicit library version, message entries, and delivery entries. IDs are stable, unique within type, and safe ASCII tokens. Each message has exact text and bounded descriptive metadata (for example category, entry version, intended use, approval state). Reject blank/whitespace-only text, overlong text, control characters, malformed Unicode, unknown executable fields, duplicate JSON keys/IDs, non-finite values, and unsupported schema/version. Preserve approved text byte-for-byte after validation; do not rewrite wording. Define one documented engineering length ceiling, not a readability or study-design threshold. Require explicit approval state for selection; draft entries may exist but cannot resolve.
2. Represent each delivery as independently enabled visual text, tone, and spoken-message capabilities, with at least one enabled. Validate strict booleans, finite numeric types/ranges, nonnegative visual duration, and tone frequency/duration/intensity against actual HMI capability; reject unknown and tactile delivery fields in this initial approved-stimulus contract. A resolved plan explicitly sets tactile disabled. Speech is the **selected message's exact approved text** rendered to a frozen WAV, never a provider-supplied alternate string. For speech, record the selected voice's exact identity, synthesis engine/version, rate, and render-time volume as provenance; the WAV bytes are the delivered waveform authority. Voice/rate/volume, speaker gain, and any label such as `HIGH` require researcher calibration/approval, not engineering defaults.
3. Generate and review **all approved audio assets** offline before a trial: tone-only WAV from explicit tone parameters, speech-only WAV from the exact message text, or one composite WAV for both. For speech authoring, Windows `System.Speech.Synthesis.SpeechSynthesizer` can select an installed voice, set rate/volume, and use `SetOutputToWaveFile` with a fixed PCM WAV format. Never generate tone or synthesize speech at TOR, during trial preparation, or as a runtime fallback for an approved library selection. Tone and speech are independently selectable; when both are enabled, package one composite WAV in the explicitly approved `tone_then_speech` or `speech_then_tone` order and with an explicit approved gap (no default timing). This avoids two asynchronous `PlaySound` calls interrupting each other. An asset table binds each delivery to a frozen tone-only asset or each approved message/delivery pair to its exact speech/composite asset. It records relative package path, SHA-256 of WAV bytes, PCM format, duration, and component/order/gap metadata. Validate path confinement, no traversal/symlink escape, format, duration/size, and hash at library load and again before playback. Missing/corrupt/mismatched assets fail closed; never choose another file, generated tone, or voice. The current on-demand tone generator remains solely for legacy development Conditions. A frozen asset yields the same waveform across hosts even if installed voices or synthesis engines differ; actual speaker level and onset latency still require lab calibration/runtime measurement.
4. Canonicalize the validated library's full semantic content, including library version, entry text/configuration, asset references and byte digests, metadata and approval state, as sorted-key compact UTF-8 JSON (`ensure_ascii=False`, finite numbers only), with entries sorted by ID. SHA-256 that canonical representation; do not include a self-referential digest field. Copy/freeze one validated library snapshot for a prepared trial and retain its version/digest through reset of that trial. An ID is meaningful only with the exact library digest. Library mutation/reload during an active trial must be rejected or deferred to the next preparation. Because the library digest covers each WAV hash, any waveform change changes library identity even if message text/voice settings remain nominally equal.
5. Add a general pure function `resolve_stimuli_to_plan(library_snapshot, base_plan, message_id, delivery_id, message_source, delivery_source, expected_library_digest)`. It accepts a validated frozen library and an existing WarningPlan v1 base envelope supplied by its caller, and returns a new WarningPlan v1 envelope with resolved exact approved text and modalities, including an additive executable approved-audio modality with a confined packaged WAV path and byte digest. Its provenance adds `message_stimulus_id`, `delivery_stimulus_id`, `stimulus_library_version`, `stimulus_library_digest`, `message_source`, and `delivery_source`, plus selected WAV SHA-256 and intended tone/speech components for **every** approved audio delivery, including tone-only. Preserve unrelated base-plan identity/correlation provenance. Reject unknown, unapproved, stale-digest, missing-asset, or malformed selections without mutating input plan or HMI state; never substitute another entry. This callable resolver is not wired to current TOR or external provider decisions in this task.
6. Install libraries under `extension/llm_pda.simulator/stimuli/<library_id>/library.json` with WAVs confined to that library's `assets/` directory; the immutable document declares its `library_id` and version. Add `StudyService.load_warning_stimulus_library(library_id)` or an equivalent standalone loader for the operator to select one installed package library before use; the API accepts only a safe ID, never an arbitrary filesystem path or URL. Loading validates the full document/assets and returns an immutable snapshot plus ID/version/digest. A caller may retain that snapshot for a prepared trial; any reset of that trial uses the same snapshot, and a later preparation may load another. Active trials must not mutate an already retained snapshot. No Condition extension, active Condition/provider change, automatic TOR hook, or new UI is required. A future orchestrator supplies the base plan and selection IDs to the resolver, then passes the returned plan to the existing HMI/logger seam.
7. Extend the HMI only as an executor of the resolved approved WAV path/digest, using `winsound.PlaySound(path, SND_FILENAME | SND_ASYNC | SND_NODEFAULT)` on Windows. Do not accept arbitrary paths; confine the path to the packaged stimulus asset root and verify hash before playback. Use one approved-audio channel for tone-only, speech-only, or composite WAV; `clear`, RESET, abort, shutdown and re-enable stop playback through `PlaySound(None, 0)`. No runtime synthesis process, new callback, or worker is needed. Keep selected text/ID distinct from observed execution: log `message_text_rendered` only for successful visual presentation, and record `approved_audio_playback_call_succeeded`, selected audio SHA-256, intended components, and audio failure category separately. `PlaySound` returns before sound completes, so this is **not** a claim that sound was heard; runtime QA must listen/measure. A playback failure is recorded as incomplete HMI delivery without fallback to generated tone or fixed text. The existing logger can record the resolved plan plus actual HMI result when the explicit path is exercised; no change to the external provider/event protocol is proposed.

### Alternatives considered

- Wiring the current external provider into stimulus selection now would require a separately designed response contract, authorization/correlation gate, and Condition integration. The researcher explicitly defers that work; this task establishes the library and resolver boundary only. Existing external v1 remains able to propose raw text/parameters.
- Replacing Condition v1 or external response v1 in place would silently change development-study semantics and break current integrations; neither is changed.
- Making HMI look up stimulus IDs would move scientific selection into the executor and complicate deterministic logging; keep it plan-only.
- Auto-deriving initial entries from saved Conditions would falsely label existing wording/calibration as approved; require researcher-supplied approval data.
- Live `System.Speech`/COM synthesis at TOR or preparation would make timing and voice output host-dependent and introduce subprocess/COM lifecycle risk. Generate/review WAVs offline, freeze bytes in the library, and play them from the package.
- Calling `winsound.PlaySound` separately for tone and speech would not reliably compose them because a new playback may interrupt the current sound. Use one approved composite WAV for the both-enabled case; keep the existing generated tone backend for development compatibility.

### Affected modules/files

- Add `extension/llm_pda.simulator/llm_pda_simulator/warning_stimuli.py`, a versioned library data/asset location **inside** the extension tree so the current `tools/build_extension.py` copies it into the deterministic ZIP, and an offline Windows asset-authoring/validation tool (under `tools/`). Add no scientifically approved built-in entries without researcher authority.
- Add the pure resolver in `warning_stimuli.py` or `warning_decision.py`, and a minimal package-library loader in `study_service.py` or `warning_stimuli.py` without changing trial activation. Extend `hmi.py` with a package-confined WAV executor and truthful execution-result fields but no stimulus lookup or selection. The existing `experiment_logger.py` `record_warning_plan` already stores full plan and HMI result; change it only if needed to record explicit-path failure evidence. Have build validation reject missing/modified referenced assets and verify they appear byte-identically in the ZIP. Do **not** change `external_llm_contracts.py`, `external_llm_sources.py`, `external_llm_provider.py`, Condition semantics, ScenarioManager TOR routing, or provider wiring.
- Add focused `tests/test_warning_stimuli.py` and speech-asset/HMI/packaging/resolver API tests. Update `docs/EXPERIMENT_SCHEMA.md` and an appropriate stimulus-library document for the new standalone capability and its explicit future-integration boundary. Do not change saved Scenario/Condition files, external wire documentation/contracts, scene/USD, traffic, ego, or participant-data paths.

### Technical sources / API assumptions

- Repository implementation and governing documents above are the controlling sources. No new Omniverse/OpenUSD/PhysX API is proposed; the resolver is pure Python and calls the current HMI seam. Existing canonicalization pattern: `external_llm_contracts.py` `canonical_json_bytes`/`canonical_digest`; use a documented equivalent on a normalized immutable library value. `tools/build_extension.py` currently copies the entire extension source tree and writes a deterministic ZIP, so in-tree WAV assets can be packaged without a new runtime dependency.
- Microsoft [.NET Framework `SpeechSynthesizer` class](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer?view=netframework-4.8.1), [`SelectVoice`](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer.selectvoice?view=netframework-4.8.1), [`Rate`](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer.rate?view=netframework-4.8.1), [`Volume`](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer.volume?view=netframework-4.8.1), and [`SetOutputToWaveFile`](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer.setoutputtowavefile?view=netframework-4.8.1) document offline voice selection, rate (-10..10), volume (0..100), and WAV output. On this Windows research host, `Add-Type -AssemblyName System.Speech` succeeded and `GetInstalledVoices()` returned installed voices; target lab voices still require pre-render review. Exact selected voice name must be verified after selection because Microsoft's `SelectVoice` may match a substring.
- Python [`winsound` documentation](https://docs.python.org/3.11/library/winsound.html) documents filename WAV playback, asynchronous return, `SND_NODEFAULT`, and `PlaySound(None, ...)` stopping playback. Microsoft [Win32 `PlaySound` guidance](https://learn.microsoft.com/en-us/windows/win32/multimedia/using-playsound-to-play-waveform-audio-files) confirms a missing file can otherwise trigger the default system sound, motivating mandatory `SND_NODEFAULT`. This legacy playback API matches the current simulator's tone backend; it does not provide an audible-completion acknowledgment or asynchronous memory-image playback. QA must verify file playback/stop in the target Omniverse Python/Windows build; offline checks alone cannot establish audible execution or calibrated sound pressure.
- Read-only research probe on this Windows host (2026-09-29): a temporary, immediately deleted synthetic WAV generated with `System.Speech.Synthesis.SpeechSynthesizer`, exact selected voice `Microsoft Zira Desktop`, `Rate=0`, `Volume=50`, and explicit 16 kHz/16-bit/mono `SpeechAudioFormatInfo` reported `RIFF`/`WAVE` headers, 80,366 bytes, and SHA-256 `fa036e7406812fd7ccd0d725508cb9642301b59b435bb7c20d26580c2d960c11`. This proves file generation on the research host only; the sample text/settings/hash are not approved study stimuli and no artifact was retained.

### Risks and assumptions

- Participant-facing wording and calibrated delivery values are researcher-controlled. This task can deliver schema/resolver machinery and synthetic test fixtures, but a usable research-grade library requires the researcher to supply or explicitly approve concrete entries. Do not mark the current `TAKE OVER NOW` Condition text or saved modality values approved by inference. Current external personalization remains unrestricted in this task; future interface work must route selections into this resolver before claiming that boundary is enforced.
- Speech is optional. Tone-only keeps its existing meaning; visual-only renders text; speech-only or combined audio plays the selected approved message from a frozen WAV. `message_text_rendered` remains false for auditory-only delivery; a separate speech playback result identifies the selected waveform. No software result alone proves that a participant heard it.
- The exact voice, pronunciation, rate, render-time volume, tone/speech order and gap, speaker/output gain, and acceptable acoustic level are researcher-controlled calibration/approval data. Do not invent values. `SpeechSynthesizer.Volume` changes the WAV signal, but `winsound` does not control physical speaker volume. A researcher must listen to and approve each rendered WAV, including words/pronunciation and combined tone timing, in the target lab setup before labeling the entry approved.
- Synthesis on different hosts may produce different WAV bytes despite nominally equal voice/rate/volume. Freeze and package the approved WAV; its SHA-256, not synthesizer settings alone, determines playback identity. Missing/corrupt WAV or an unavailable audio device must be visibly reported and logged as incomplete delivery; no substitution. Async `PlaySound` indicates call acceptance, not playback completion or audibility. Playback continues on wall time if simulation pauses, as with the current tone, so runtime onset/latency and reset-stop behavior need measurement.
- Whole-library digest means adding/reviewing an unrelated entry changes identity of all subsequent warnings even if their selected IDs/configuration remain identical. This is deliberate reproducibility behavior.
- Snapshot binding must prevent library hot reload from changing an explicit resolution within a prepared trial. Reject stale expected digests before plan/HMI mutation. Existing external worker and response lifecycle remains unchanged and separate.

### Required automated tests

- Exact schema parsing: malformed/duplicate JSON keys, unknown keys, bad IDs, duplicate IDs, invalid approval state, text edge cases, non-finite/boolean-as-number values, unsupported modality/tactile, out-of-range or incomplete delivery, and zero enabled capabilities fail closed. Exercise visual-only, tone-only, speech-only, visual+speech, and tone+speech with both allowed explicit orders and gaps.
- Canonical digest is stable across key/entry ordering and whitespace, changes for any semantic/version/approval/content change **or WAV byte change**, and survives defensive-copy mutation attempts. Reject missing, altered, oversized, malformed/non-PCM, wrong-format, overlong, or escaped/symlinked WAV paths; verify build ZIP contains exact hashed assets and is byte-reproducible.
- Offline generation probe/test creates synthetic speech from exact text and declared voice/rate/volume into a temporary RIFF/WAVE PCM file, verifies the selected voice and headers, then removes it. No generated sample is marked approved. A deterministic fixture composite proves the selected tone/speech order, gap, sample format, and byte hash; playback never synthesizes or recomposes audio.
- Resolver produces the exact executable WarningPlan envelope and required provenance, including selected WAV hash/components and independent caller-supplied source IDs for message and delivery. It must be pure: unknown/unapproved/stale/missing-asset selection never mutates the base plan or invokes HMI. A separate HMI execution test marks text rendered only for successful visual presentation and reports audio playback-call outcome separately.
- Existing Condition v1 normalization, raw external v1 response tests, fixed/no-warning zero-network behavior, scope isolation, logging, reset/abort/shutdown stale rejection, and non-overwriting participant data remain passing.
- Loader/resolver tests verify safe installed-library ID selection, immutable returned snapshot, exact expected digest matching, no active-trial mutation of retained data, and existing WarningPlan fields untouched except intended message/modalities/provenance additions. Existing external request/response tests must pass unchanged; task 21 adds no new wire schema.
- Run required root checks: `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v`, `python tools/build_extension.py`.

### Required Omniverse/runtime tests

- After independent offline PASS, run the repository's Omniverse smoke and full applicable regression because this adds a plan/audio execution boundary. Verify extension enable/re-enable creates no duplicate UI/subscriptions; existing fixed/disabled Conditions and external v1 behavior remain unchanged. In a controlled runtime probe, explicitly load a packaged test library, call the standalone resolver with a base WarningPlan and caller-supplied IDs/sources, pass the result to existing HMI/logger methods, and verify exact visual/tone/speech output and logged IDs/version/digest/sources, selected WAV hash, and actual HMI status. This probe must not change automatic TOR behavior or represent current personalization as restricted. Validate the packaged ZIP in the target Windows/Omniverse build, not just a source-tree path.
- Exercise three explicit-plan reset/abort/disable cycles, shutdown, deterministic rerun, unique non-overwriting logs, and stopping an in-progress speech WAV. Listen/measure visual-only, tone-only, speech-only, and tone+speech composite output in the target cockpit: exact words/pronunciation, declared component order/gap, onset, duration, and calibrated acoustic level. Verify no text display for speech-only, `message_text_rendered=false`, and separate successful playback-call evidence. Simulate missing/corrupt WAV or unavailable audio output and confirm explicit incomplete-delivery logging with no substitute sound. A returned async call alone is not a runtime PASS for audible speech.

### Edge cases

- A library update reusing a version string must still yield a different digest; saved trial evidence must distinguish both.
- Selected ID becomes unapproved, missing, or changes under a mismatched caller-supplied expected digest: fail resolution before HMI rather than use another entry.
- Caller supplies independent message and delivery source IDs; resolver preserves them exactly without inferring experimental factors or changing Condition/provider scopes.
- Numeric `NaN`/infinity, negative zero/boolean numeric coercion, visually empty Unicode/control text, excessive text, and audio/visual values the HMI would clamp silently must be rejected before execution.
- Library file updates after a snapshot was loaded, trial reset, or extension shutdown must not mutate or revive that snapshot; an explicit new load creates a new version/digest identity.
- Speech asset for the chosen message/delivery pair absent although each ID exists; same nominal TTS settings but a different rendered waveform; wrong voice installation on another host; sample format/channels unsupported by player; corrupted ZIP asset; escaped path; concurrent tone/speech requests; RESET or disable during playback. Each must preserve the frozen approved waveform boundary and truthful execution evidence.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0021-R2
**Acceptance criteria frozen:** YES

Notes:

Approved Section 7 after the researcher's tone/speech and external-interface scope clarifications. Use a standalone, confined package loader and pure `resolve_stimuli_to_plan` API; do not add Condition opt-in, provider/request/response changes, or automatic TOR routing. HMI may execute a verified prepackaged WAV from an already resolved plan and report actual execution. No participant-facing text or calibrated audio values are approved by this decision. The library package may contain an empty installable template; synthetic approved fixtures belong only in tests/QA. All approved audio, including tone-only, must use frozen SHA-256-verified WAV bytes. The researcher's later approval of concrete message/audio entries is separate.

TASK-0021-R2 is a task-bounded QA criterion clarification authorized by the researcher's 2026-09-29 message: sound will play through speakers, and software playback is sufficient for QA even without manual listening now. It supersedes only Section 7's proposed target-cockpit listening/acoustic-measurement requirement for this task. QA must verify exact packaged WAV identity, a successful Kit/Windows playback call and no backend error, and truthful logging; it must still test reset/stop, wrong/tampered audio and existing regressions. It must not report physical audibility, pronunciation, sound pressure, or participant hearing as verified. Those remain for later lab acceptance before any study use. No production or external-interface design changes are authorized. Frozen Pre-QA obligations are unchanged, but the approval tuple, read-only anchor, and obligation digest were re-frozen as R2; R1 history and both QA FAIL cycles remain intact.

## 9. Implementation record

**Implementation Agent status:** COMPLETE; READY_FOR_PRE_QA

### Files changed

- Added `extension/llm_pda.simulator/llm_pda_simulator/warning_stimuli.py` and the empty installable `extension/llm_pda.simulator/stimuli/template/library.json`.
- Changed `extension/llm_pda.simulator/llm_pda_simulator/hmi.py` and `tools/build_extension.py`.
- Added `tools/author_warning_audio.py`, `tools/author_warning_speech.ps1`, `tests/test_warning_stimuli.py`, and `docs/WARNING_STIMULI.md`.
- Changed `tests/test_scenario_manager_authority.py`, `tests/test_warning_decision.py`, `tests/test_condition_model.py`, and `docs/EXPERIMENT_SCHEMA.md`.
- This implementation did not edit the Orchestrator-owned Pre-QA anchor or protected external/Condition/ScenarioManager/scene files.

### Implementation summary

Implemented an exact standalone library document, strict loader, canonical SHA-256 identity, immutable retained snapshot, confined PCM WAV verification, and pure caller-driven ID/source resolution into a fresh WarningPlan v1. The resolver rejects disabled base plans and stale/unapproved/missing selections, replaces executable modalities, disables legacy generated tone, and preserves unrelated base-plan provenance. HMI plays one preverified packaged WAV through asynchronous `winsound` with `SND_NODEFAULT`, stops playback on its existing clear/reset/shutdown paths, and records visual rendering, playback-call outcome, selected hash/components, and failure category separately. The logger's existing `record_warning_plan` stores the complete plan and HMI result without change. Build validation checks every installed library and byte identity in the ZIP. No approved participant entries were invented or installed; the template is empty. TOR and external provider wiring remain unchanged.

### Tests added/updated

- `tests/test_warning_stimuli.py`: strict schema/JSON/text/numeric validation, digest stability and change, immutable retained snapshot across manifest edit, safe loader, fail-closed resolver, all audio delivery modes, malformed/tampered/escaped/overlong WAV, deterministic tone/composite authoring, actual offline Windows speech PCM probe, HMI playback/failure/stop evidence, legacy tone/visual regression, and deterministic package contents.
- `tests/test_scenario_manager_authority.py`: removed only `hmi.py` from a historical unchanged-path list, because TASK-0021-R1 explicitly authorizes HMI modification. All other protected-path assertions remain; focused HMI tests cover approved and legacy paths.
- `tests/test_warning_decision.py` and `tests/test_condition_model.py`: added the existing repository `tests._bootstrap` fallback so the exact dotted-module Pre-QA commands can import these tests. Test assertions are unchanged.

### Commands executed

- `python -m unittest discover -s tests -p test_warning_stimuli.py -v` — PASS, 11 focused tests at first complete run; subsequent full suite includes 14 focused tests.
- `python tools/validate_project.py` — PASS (39 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` — PASS (USDA text fallback).
- `python -m unittest discover -s tests -v` — PASS, 299 tests. Initial run had one historical HMI unchanged-path assertion; it was narrowly updated as approved by the Orchestrator, then the full suite passed.
- `python -m unittest tests.test_warning_decision -v` — PASS, 5 tests; `python -m unittest tests.test_condition_model -v` — PASS, 5 tests. These exact Pre-QA targets were rerun after the import repair.
- After the import repair, all four required root checks were rerun: project validator PASS, USD path validator PASS, full discovery PASS (299), extension build PASS.
- `python tools/build_extension.py` — PASS; deterministic ZIP at `dist/llm_pda.simulator-0.8.0.zip` (development artifact only).
- `git diff --check` — PASS.

### Deviations / blockers

No design blocker. The empty template is deliberate: concrete wording, WAVs, calibration, and approval state require separate researcher authority. Asynchronous `PlaySound` success records call acceptance, not audibility; independent Omniverse runtime QA remains required. The historical HMI unchanged-path test adjustment is described above. The Orchestrator's first Pre-QA gate returned `PRE_QA_NOT_READY` only for PREQA-003/004 because the dotted-module test imports could not find `_bootstrap`; the narrow import fallback resolves both exact targets. This Pre-QA return is not a QA cycle. The Orchestrator must rerun the independently anchored gate.

### Implementation handoff

`READY_FOR_PRE_QA: YES`
`READY_FOR_QA: NO` — awaiting the Orchestrator's independently anchored Pre-QA gate and QA delegation.

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 0
**Overall verdict:** FAIL

### Automated/offline validation

Independent anchor replay: `PRE_QA_READY`, 19/19 required obligations, no failures, using the independently supplied expected canonical SHA-256 `6c6fbb7252f6312ba304f09e47eeaa9c02464e1e59629eec4b528999812fc097`. All four required root commands exited 0: project validator, USD path validator, full unittest discovery (299 tests), and extension build. Full outputs are in `docs/qa/evidence/TASK-0021/qa_cycle_0/`.

### Omniverse/runtime environment

- application/build: `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe`, `llmpda.sim.kit`, extension `0.8.0`
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: Tier 2 smoke PASS (10 checks, scene/source/lifecycle and clean exit). Tier 3 stopped on the task-specific probe's QA-harness extension-provenance failure; runtime feature acceptance is `NOT_EXECUTED` for this cycle.

### Regression tests

Tier 3 current-candidate Kit regression probes passed before the feature-probe harness failure: TASK-0015 baseline trial (26 checks) and reset, TASK-0016 configuration/lifecycle, TASK-0017 external v1 default and HTTP loopback, and TASK-0018 provider lifecycle. These were newly executed against this candidate; their full Kit logs and machine-readable wrapper/probe evidence are under `docs/qa/evidence/TASK-0021/qa_cycle_0/tier3_kit/`.

### Feature tests

An isolated QA-only synthetic library was generated from the validated extension ZIP, with synthetic visual, tone, speech, and tone-then-speech composite deliveries. Its library digest is `424bd5219908d7c7690375647920bf33678ecbff4a9394a94a625a7a8c8c7215`; the exact voice selected during authoring was `Microsoft Zira Desktop`. The library validated offline. The Kit feature probe did not reach resolver/HMI/logger assertions because Kit selected an older cached extension at startup. Audio call acceptance, audible speech, pronunciation, onset, duration, and acoustic level therefore remain `NOT_EXECUTED`; no participant stimulus was claimed approved.

### Edge/adversarial tests

`NOT_EXECUTED` under the strict stop-at-first-failing-tier rule. No Tier 4 assertions or audio-device-loss cases were run.

### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0021/qa_cycle_0/`, including `independent_pre_qa.json`, four Tier 1 command logs, Tier 2 wrapper/probe/full Kit log, Tier 3 regression wrappers/probes/full Kit logs, and failing feature-probe wrapper/probe/full Kit log.
- Failing feature-probe run ID: `20260929T194719801Z-e579e562196e48c183c27ad8154db3d1`.

### Failure details

**Test/scenario:** task-specific isolated-package Kit probe, `isolated_package_selected` prerequisite. **Expected:** Kit imports `llm_pda_simulator` from the QA-only extracted synthetic extension package. **Observed:** Kit loaded the older cached extension at `C:\Users\Dhru\AppData\Local\ov\data\Kit\llmpda.sim\0.1\exts\3\llm_pda.simulator-0.8.0`; importing `warning_stimuli` failed before candidate feature execution: `ImportError: cannot import name 'warning_stimuli' from 'llm_pda_simulator'`. **Reproduction:** execute `docs/qa/evidence/TASK-0021/qa_cycle_0/run_task_0021_probe.ps1` as used in this cycle. The QA-only extracted extension directory was named `synthetic_package`, which did not win Kit's extension selection. The attempted layout correction was not rerun in this cycle. This is a QA harness/provenance failure, not evidence of a candidate production-code defect. Preserve this failed cycle and rerun only after Orchestrator routing. Full traceback and timestamp are in `tier3_kit/20260929T194719801Z-e579e562196e48c183c27ad8154db3d1/`.

### Failure classification recommendation

`TEST_ERROR`

### QA cycle 1 — targeted retry after QA-only harness repair

**QA Agent status:** COMPLETE
**Overall verdict:** FAIL
**Primary failure classification recommendation:** `ENVIRONMENT_ERROR`

The Orchestrator dispatched this cycle as QA-triggered retry 1/3 after cycle 0's `TEST_ERROR`. Only QA evidence assets and launcher layout changed. The approved source anchor and expected independently supplied canonical digest remained `docs/qa/pre_qa_anchors/TASK-0021-v1.json` and `6c6fbb7252f6312ba304f09e47eeaa9c02464e1e59629eec4b528999812fc097`; no production code or frozen obligation changed. Cycle 0 Tier 1, smoke, and legacy regression PASS evidence was preserved historically, not relabeled as newly executed cycle-1 PASS.

**Failed-probe replay and feature checks:** The corrected QA-only extracted package was placed under `docs/qa/evidence/TASK-0021/qa_cycle_1/isolated/llm_pda.simulator/`, and Kit confirmed that exact `warning_stimuli.py` source path before feature assertions. The synthetic library and every asset matched `synthetic_qa_extension.zip` byte for byte after the tamper test. Kit feature run `20260929T195230978Z-5ba56ea71da1453299531d3420fc5342` passed 33 checks: package and library identity; visual-only, tone-only, speech-only, and tone-then-speech explicit resolution; independent message/delivery sources and preserved base provenance; actual HMI visual state and audio playback-call result; exact plan/result event logging into unique non-overwriting files; three speech abort/reset/disable stop-call cycles; and fail-closed altered-WAV resolution plus incomplete-delivery HMI status without fallback. This is a synthetic QA fixture only, not a researcher-approved participant library.

**Blocking Tier 3 criterion:** The approved runtime protocol also requires listening to or measuring the delivered output in the target cockpit: exact spoken words and pronunciation, tone/speech order and gap, onset, duration, and calibrated acoustic level. These observations are `NOT_EXECUTED`. The host reports three wave output devices and one wave input device, with visible endpoints limited to Steam Streaming virtual speakers/microphone and Realtek digital output. No target-cockpit acoustic measurement/listening path was available to this QA cycle. The observed asynchronous `winsound.PlaySound` call acceptance is expressly insufficient to establish audible execution, completion, participant audibility, or acoustic calibration. No candidate implementation defect is established by this environment blocker.

**Tier 4 and confidence gate:** `NOT_EXECUTED` under the strict stop-at-first-failing-tier rule. Do not present a release candidate or claim QA PASS from the 33 passing feature checks.

**Evidence:** Full raw Kit logs, probe and wrapper JSON, synthetic ZIP, extracted fixture, QA-only runner, and `audio_environment.json` are under `docs/qa/evidence/TASK-0021/qa_cycle_1/`. Cycle 0 logs and verdict remain intact under `qa_cycle_0/`.

### QA cycle 2 — TASK-0021-R2 software-playback criterion

**QA Agent status:** COMPLETE
**Overall verdict:** FAIL
**Primary failure classification recommendation:** `FLAKY_BEHAVIOR`

**Trust and Tier 1:** QA independently replayed the R2 read-only anchor `docs/qa/pre_qa_anchors/TASK-0021-v2.json` with the independently supplied expected canonical SHA-256 `481797c498aec9956bc272cfff7f48ad721c9494dec6b6d10a0574ae640aa00e`. The gate returned `PRE_QA_READY`, 19/19, both before and after the Orchestrator's documentation wording correction. The final `docs/WARNING_STIMULI.md` SHA-256 was `ea0107ca6163ce461d65db0340cdddd99a0055391a77d41f932b4ea8ac1da51a`. Current extension source had 42 files and zero content drift from the cycle-1 isolated package; the deterministic source fingerprint was `35bbbc53e4db038dfd69d74e150531070a603afe3c2ad1c188883b992afd47a2`. All four required root checks exited 0: `validate_project.py`, `validate_usd_paths.py`, full unittest discovery (299 tests), and `build_extension.py`. Cycle-2 logs and fingerprints are under `docs/qa/evidence/TASK-0021/qa_cycle_2/`.

**Tier 2:** Fresh Kit smoke PASS: saved scene opened, repository extension selected, required prims and runtime controls observed, 10 checks passed, clean exit. Full wrapper, probe, lifecycle, and Kit log are under `qa_cycle_2/kit_smoke/`.

**Tier 3 feature and regression:** The isolated synthetic library Kit probe PASS (33 checks; run `20260929T200153906Z-885d1f57c04d46b8b6d11ac2fd691fd8`). It verified exact ZIP/library/WAV hashes, visual-only/tone-only/speech-only/composite explicit resolution, independent selection-source provenance, successful Windows `winsound.PlaySound` calls with no reported audio failure, exact logged plan and HMI outcome, unique non-overwriting logs, three speech abort/reset/disable stop-call cycles, and fail-closed tampered-WAV behavior. This establishes the R2 software-playback criterion; it does not establish that a participant heard the sound, pronunciation, physical onset/duration, or acoustic calibration. Current-candidate Tier 3 baseline trial, deterministic reset, configuration/re-enable, external v1 default, and external v1 HTTP loopback regressions all PASS with new cycle-2 Kit logs.

**Failing Tier 3 regression:** TASK-0018 provider lifecycle Kit run `20260929T200428659Z-c8377d0a324749df9fd4a77402def296` completed its Python probe with 18/18 checks and a `RUN_END status=PASS` marker, but Kit then emitted native shutdown assertion `carb::tasking::TaskGroup::~TaskGroup(): Assertion (empty()) failed: Destroying busy TaskGroup!` at `2026-09-29T20:04:35Z`. Kit remained running; QA stopped only the identified asserted Kit process after preserving its raw log. The wrapper correctly recorded `FAIL`, process exit `-1`, and native error lines. The same Tier 3 probe was repeated solely for diagnosis as run `20260929T200712405Z-6e2024dbbb4942a4a4da6ed8711ea54e` and passed with clean exit. The original failed run is not erased or converted to PASS. This one-of-two shutdown result under identical candidate/probe scope supports `FLAKY_BEHAVIOR`; the Orchestrator owns final failure routing.

**Tier 4 and confidence gate:** `NOT_EXECUTED` because Tier 3 failed. No QA PASS or researcher handoff is permitted for this cycle. Full raw Kit logs, run wrappers, probe JSON, and precise timestamps remain under `docs/qa/evidence/TASK-0021/qa_cycle_2/tier3_kit/`. Cycles 0 and 1 remain unchanged.

### QA cycle 3 — final permitted retry, TASK-0021-R2

**QA Agent status:** COMPLETE
**Overall verdict:** PASS
**Failure classification recommendation:** `NONE`

**Trust and checkpoint provenance:** QA independently replayed the approved R2 anchor `docs/qa/pre_qa_anchors/TASK-0021-v2.json` against the independently supplied canonical SHA-256 `481797c498aec9956bc272cfff7f48ad721c9494dec6b6d10a0574ae640aa00e`; result `PRE_QA_READY`, 19/19. Current extension source fingerprint `35bbbc53e4db038dfd69d74e150531070a603afe3c2ad1c188883b992afd47a2` (42 files), `docs/WARNING_STIMULI.md` SHA-256 `ea0107ca6163ce461d65db0340cdddd99a0055391a77d41f932b4ea8ac1da51a`, and protected scene fingerprint exactly match cycle 2. No production or obligation-relevant artifact changed. Valid cycle-2 Tier 1, Kit smoke, baseline/reset/configuration, and isolated feature PASS results are `PASS_REUSED` under this verified fingerprint; they are not described as newly run in cycle 3. The failed cycle-2 TASK-0018 result was not reused as a PASS.

**Required automated checks:** In cycle 2, `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v` (299 tests), and `python tools/build_extension.py` each exited 0. Their full logs are under `docs/qa/evidence/TASK-0021/qa_cycle_2/`; unchanged code/configuration fingerprints support reuse in cycle 3. The cycle-3 independent R2 gate itself also passed.

**Omniverse application and scene:** `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe` with `llmpda.sim.kit`, extension `llm_pda.simulator-0.8.0`, and `scenes/highway_v4_physics.usda`. The current-candidate cycle-2 smoke and full baseline trial, deterministic reset, configuration/re-enable, external v1 default and HTTP loopback, and synthetic explicit-library feature probes all passed; full logs and wrapper/probe JSON are retained under `qa_cycle_2/kit_smoke/` and `qa_cycle_2/tier3_kit/`.

**Failed regression replay and related checks:** The exact TASK-0018 provider lifecycle probe that failed native Kit shutdown in cycle 2 passed with clean process exit in cycle-3 run `20260929T200947062Z-43b620ab76ba4afa85877b642cbe7527`. Related external v1 default and HTTP loopback regressions passed in new cycle-3 runs. Two further identical TASK-0018 confidence repetitions, `20260929T201415320Z-22e32a098b5a477e8fc4fd4e071572b4` and `20260929T201428717Z-bfab368405d047a6b1c3e98322949cf9`, each passed all probe checks with clean Kit exit, no unexpected error lines, and no residual Kit process. These three current PASS results do not erase the cycle-2 FAIL or prove the native flake can never recur.

**Task feature and Tier 4:** The R2 task-specific Kit path explicitly loaded a QA-only synthetic packaged library, verified exact ZIP and WAV byte hashes, resolved visual-only, tone-only, speech-only and tone-then-speech plans with independent ID/source provenance, executed successful Windows `winsound.PlaySound` file calls with no backend error, and logged the exact WarningPlan and actual HMI status. Its three abort/reset/disable speech cycles stopped playback and cleared transient state. Cycle-3 Tier 4 synthetic-library run `20260929T201306831Z-163b4128576c4db5a3adc18dec2367ab` passed 39/39 checks, adding sample-exact tone–100 ms gap–speech PCM composition, unknown/stale/unapproved selection rejection, same-version changed-digest and retained-snapshot behavior, missing/tampered WAV failure without substitution, and simulated unavailable audio output with truthful incomplete-delivery event logging. The related provider adversarial Tier 4 probe passed in run `20260929T201340668Z-90e49f56c91544b797b603dd8795093b`. Synthetic fixture entries are test assets only, not participant-approved stimuli.

**Final confidence gate:** `docs/qa/evidence/TASK-0021/qa_cycle_3/confidence_gate.json` reports PASS, 10/10 checks across R2 anchor, current fingerprints, exact QA ZIP identity, valid checkpoint provenance, three clean TASK-0018 replays, related external regressions, both Tier 4 probes, and no residual Kit process. Full raw Kit logs, wrappers, probe JSON, fixture, and audit script remain under `docs/qa/evidence/TASK-0021/qa_cycle_3/`.

**R2 limitation:** Software playback success means Kit verified the approved WAV and Windows accepted the asynchronous playback call without a backend error. No agent verified physical audibility, pronunciation, participant hearing, physical onset/duration, or calibrated acoustic level. The researcher explicitly deferred those observations from task-21 QA; lab listening/calibration and approval of real participant entries remain separate before study use.

## 11. Orchestrator routing decision

**Route:** QA cycle 2 `FAIL / FLAKY_BEHAVIOR` -> exact native-shutdown regression reproduction by QA first -> required remaining Tier 4 and confidence gate only after earlier tiers pass

**QA-triggered repair/retry cycles used:** 3 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

Approved TASK-0021-R1 anchor `docs/qa/pre_qa_anchors/TASK-0021-v1.json` was independently verified against the caller-supplied canonical SHA-256 `6c6fbb7252f6312ba304f09e47eeaa9c02464e1e59629eec4b528999812fc097`. The first gate returned `PRE_QA_NOT_READY` for PREQA-003/004 test import execution only; Implementation corrected those imports without changing assertions or the anchor. The rerun returned `PRE_QA_READY`, 19/19 required obligations, exit 0. Machine-readable ready evidence is `docs/qa/evidence/TASK-0021/pre_qa_readiness.json`; initial return is summarized in `docs/qa/evidence/TASK-0021/pre_qa_initial_not_ready_summary.json`. That Pre-QA return consumed no QA cycle.

QA cycle 0 failed at Tier 3 before candidate feature execution because the QA-only extracted package directory was named `synthetic_package`; Kit selected an older cached extension, causing `ImportError: cannot import name 'warning_stimuli'`. I classify this as `TEST_ERROR`, not a production defect. The allowed rework is confined to QA-only package layout/launcher provenance and new QA evidence; production, frozen obligations, approved anchor, current external interface, and prior cycle-0 evidence remain unchanged. On dispatching QA to correct the harness and rerun, count one QA-triggered repair/retry cycle (1/3). Exact failure run ID: `20260929T194719801Z-e579e562196e48c183c27ad8154db3d1`. Valid cycle-0 pass checkpoints may be reused only after independent fingerprint/dependency/provenance verification under the QA protocol; required feature and Tier 4 checks remain `NOT_EXECUTED`.

QA cycle 1 verified the corrected isolated package path and passed 33 task-specific Kit checks, including four synthetic delivery modes, exact resolved-plan/log provenance, three speech stop cycles, and tampered-WAV fail-closed handling. It issued `FAIL / ENVIRONMENT_ERROR` because the host cannot observe or measure target-cockpit audible speech, pronunciation, component order/gap as heard, onset, duration, or calibrated acoustic level. Async `PlaySound` acceptance is insufficient under the frozen QA criteria. Tier 4 and the confidence gate remain `NOT_EXECUTED`. No production defect is established, no production repair is authorized, and no release candidate may be presented. The QA-triggered retry count remains 1/3 because no cycle-2 specialist dispatch has occurred. Resume requires a usable target-cockpit output and listening/measurement path, or explicit researcher authority to revise these task-bounded criteria and re-freeze obligations if affected; any subsequent QA must preserve both prior failure cycles.

The researcher explicitly authorized software playback as the task-21 QA criterion even without manual listening. The Orchestrator froze TASK-0021-R2 with the unchanged 19 obligations and independently verified `docs/qa/pre_qa_anchors/TASK-0021-v2.json` against the caller-supplied canonical SHA-256 `481797c498aec9956bc272cfff7f48ad721c9494dec6b6d10a0574ae640aa00e`. The R2 gate returned `PRE_QA_READY`, 19/19, exit 0; evidence is `docs/qa/evidence/TASK-0021/pre_qa_readiness_r2.json`. On cycle-2 QA dispatch, the retry count advances to 2/3. QA must preserve the R1 FAIL history, independently replay R2, verify hashed WAV identity and successful playback call without backend error, and complete Tier 4 and the confidence gate. Physical audibility and acoustic calibration remain unverified.

QA cycle 2 independently passed the R2 gate, all Tier 1 checks, fresh Kit smoke, 33 feature checks, and the completed baseline/external regressions. The TASK-0018 provider lifecycle probe itself passed 18/18, but Kit asserted `Destroying busy TaskGroup!` during native shutdown and hung, so its wrapper failed; an identical narrow repeat then passed cleanly. I classify the cycle-2 result as `FLAKY_BEHAVIOR`, with no established production defect or authorized production change. On dispatching QA to reproduce that exact shutdown regression and finish remaining checks, the QA-triggered retry counter advances to 3/3. Preserve the failed run and its raw logs; reuse checkpoints only with independent fingerprint/dependency/provenance verification. If this third routed cycle fails, trip the circuit breaker and request researcher direction per workflow.

QA cycle 3 issued independent PASS on the unchanged R2 candidate. The exact formerly failing provider lifecycle regression passed three clean Kit runs; related external regressions, the 39-check stimulus Tier 4 probe, provider adversarial Tier 4 probe, and 10-check confidence gate passed. I accept the QA PASS and route the task to `READY_FOR_USER`. The retry circuit breaker remains OPEN because the third routed cycle succeeded. The prior cycle-2 native assertion is retained as a known intermittent Kit shutdown observation, with no production defect established. Task-21 software playback verification follows the researcher's R2 criterion; physical listening, pronunciation and acoustic calibration remain outside the claim.

## 12. Researcher handoff

**Ready for researcher:** YES — QA-approved library capability for source review and manual acceptance; no participant-approved stimuli are bundled.

Release-candidate artifact:

No formal release-candidate ZIP was created for this feature-branch handoff. The existing local `dist/llm_pda.simulator-0.8.0.zip` is a development build and retains the baseline version; do not treat it as a validated release. The QA-approved source is on branch `codex/task-0021-warning-stimulus-library`.

Manual acceptance steps:

1. Review `docs/WARNING_STIMULI.md`, the empty packaged template, and the explicit resolver API. Confirm that message wording and delivery values remain researcher-controlled and that the external v1 personalization interface is unchanged.
2. In the intended Omniverse setup, load the source extension from this branch and exercise a synthetic, nonparticipant test library whose entries are marked approved solely for that test. Select visual-only, tone-only, speech-only, and tone-plus-speech entries through the explicit resolver. Verify the logged message/delivery IDs, library version and digest, selection sources, selected WAV hash, and actual HMI result.
3. Before any participant use, approve exact wording and delivery entries, listen to and calibrate the audio on target speakers, and confirm the intended onset, duration, pronunciation, order, gap, and level. A later release-candidate build requires version synchronization and the release process.

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

Researcher explicitly accepted and marked TASK-0021 completed on 2026-09-30. This records acceptance of the QA-approved simulator capability; it does not claim participant-approved stimuli, physical listening, or acoustic calibration were completed. No validated release tag is implied.
