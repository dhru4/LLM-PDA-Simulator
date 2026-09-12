# U2 local Study workflow

U2 adds Study Studio above the existing collapsed Scenario/Condition editor.
It uses the existing StudyService and single manager/update owner. There are no new
assignment algorithms, scientific values, providers, devices or transports.

Select five explicit JSON sources: Study v1, Scenario v2, Condition v1, LabProfile v1
or v2, and application SceneInterfaceManifest v1 with role_paths. Selection validates
compatibility before replacing the draft. The saved runtime scene interface file uses
roles and remains separate from the application's scene-role mapping. Source fields
select existing definitions; they do not invent study factors.

SAVE NEW BUNDLE exclusively creates the requested file. Existing bundles are never
overwritten, including concurrent creation. Bundles carry exact raw bytes as hex, a
readable UTF-8 copy, original absolute source paths, and SHA-256 digests. LOAD BUNDLE
verifies authoritative raw-byte digests and parses existing contracts. Original sources
are never rewritten. Use a new filename for every saved draft.

VALIDATE and definition PREFLIGHT are repeatable pure draft operations and do not move
the authoritative lifecycle. Select an explicit runtime mode, seed and nonempty plan
ID, then RESOLVE to load and freeze the exact plan through StudyService. ARM and RUN
retain that plan and mode. Existing Session fields in the legacy editor provide
participant/session IDs and trial number. The plan's Condition supplies the actual
logged condition ID.

Live preflight separately observes the attached backend subscription, freshly verified
scene, selected live role paths, available requested provider, and exclusive temporary
writable probes for draft and actual configured logger output locations. Probing a
different output root cannot establish logger readiness. Unavailable or failed
prerequisites block ARM/RUN. Offline definition readiness never claims live run readiness.
Required device readiness is explicitly unavailable through this bounded Studio, so
device-required LabProfiles cannot arm here; accepted U1 service/device workflows remain
unchanged. No hardware/lab acceptance is claimed. Existing mode/authority restrictions
remain authoritative; REPLAY does not gain playback or participant control.

RESOLVE, ARM and RUN freeze authoring and legacy mutation/preview/start commands.
RESET restores deterministic state and keeps the exact plan ARMED; editing remains
blocked. ABORT releases authoring. If live prerequisites fail while RESOLVED, ABORT
uses existing compatibility abort to recover safely to ABORTED because typed abort
excludes RESOLVED. Other states use typed abort. No core state machine was changed.

Participant and Observer view buttons inside the researcher frame control actual
same-window visibility. Participant view hides Studio, legacy console, identity,
condition, diagnostics and view selectors. It contains no invented instructions; the
existing separate HMI warning window remains sole warning owner. Observer exposes only
allowlisted application state. Read-only views reject workflow and legacy researcher
commands. Return to researcher from the experimenter's existing Python surface by
calling editor.set_application_role("researcher") on the active ScenarioEditor instance.
No participant-facing control reveals the researcher console. This is local application
isolation, not OS/network authentication.

INSPECT RECORDING reads existing llmpda_trial_events_v1 envelopes and
llmpda_session_metadata_v1 inventories. It reports source path/raw digest, actual
metadata/events, completion and recording kind. Malformed input returns a failed report;
sources remain untouched. Missing plan digest/control reconstruction stays explicitly
absent/unavailable. No playback, PhysX reconstruction or equivalence is claimed.
Researcher-only inspection can contain private recorded metadata.

CHECK LOCAL DEPLOYMENT checks package version/layout, explicit saved scene/interface,
and writable locations. In Kit, read-only USD composition checks exact configured prim
paths. Without OpenUSD, named declarations catch obvious deletions while exact
composition remains unavailable/blocking; matching leaf names never establishes exact
paths. This is not installation, clean-machine certification, dependency/network
testing, physics acceptance or hardware/lab certification.

Offline implementation checks do not constitute independent Omniverse QA or researcher
acceptance. Existing release and runtime QA gates remain required.
