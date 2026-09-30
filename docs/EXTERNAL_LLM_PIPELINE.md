# External LLM Pipeline

## Scope and ownership

The external LLM path is an opt-in, on-demand warning-decision provider. It is used only when an active
Condition both requests personalization and names an explicitly configured external provider. With no
operator configuration, no external provider is registered, no transport worker exists, and fixed/no-warning
Conditions remain synchronous and network-free.

The Kit thread captures one pretrial read-only `ObservationContext` when PREPARE WARNING is requested. Source adapters copy selected values from
that snapshot. The single transport worker receives canonical bytes and performs only secret resolution and
one finite-timeout request. It never accesses Kit, USD, physics, traffic, HMI, UI, the experiment logger, or
runtime ownership. ScenarioManager drains results on the Kit thread, including while the timeline is stopped.
A response reaches HMI only through:

```text
DataSourceRegistry -> LLMRequestV1 -> LLMConnector -> strict response gate
  -> DecisionProposalV1 -> WarningDecisionManager -> validated frozen WarningPlan
  -> later TOR HMI execution
```

There is no periodic streaming, automatic timed trigger, retry, silent fixed fallback, RAG, provider SDK, or
external world-control path.

## Prepared execution and optional selected-traffic update

`PREPARED` is the default warning execution mode. PREPARE WARNING can run while a scenario is loaded and the
driving timeline is stopped. Before START, the simulator checks the frozen Condition, scenario/preparation
projection, optional profile, selection, research binding and installed library, captured context, and provider
configuration digest. Provider service or credential availability is checked when preparing, but an outage
after a successful preparation does not stale the plan. START seals the validated warning as revision 0;
TOR executes only the current local revision. Fixed and disabled plans follow the same local execution path.

`StudyService.request_warning_traffic_update()` and the researcher panel's UPDATE TRAFFIC WARNING button are
explicit actions available only during a running prepared trial before TOR. They require an authorized external
Condition, an approved research binding, an enabled warning, and selected fields from
`sim.front_vehicle.v1` and/or `sim.lane_context.v1`. The exact
`llm_pda_warning_update_request_v1` contains trial/correlation, Condition/selection/binding/catalog/library,
provider-policy and base-revision digests, authorized scopes and approved IDs, and only those selected traffic
samples. The full Condition, participant identity, endpoint, credentials, raw base warning, and unselected
source values are excluded. A selected-only `llm_pda_research_disclosure_v1` event is durably committed to
the active participant event file before the existing bounded worker receives the request.

The exact `llm_pda_warning_update_response_v1` must echo the complete request metadata and return either
`keep` or `replace`. `keep` is a validated decision that preserves the current revision. `replace` may name
only approved IDs within the existing Condition scopes; any unpersonalized scope uses its explicit approved
baseline counterpart. The Kit thread resolves assets and validates a complete WarningPlan before atomically
swapping to the next immutable revision. TOR entry closes that gate before any same-frame completion can be
applied. Timeout, malformed/late response, asset failure, transport failure, or a still pending response at
TOR leaves the last frozen revision intact and is logged distinctly from `keep`. No update is scheduled by
the Scenario and no five-second timing rule is built in.

`LIVE_EXTERNAL` is an explicit separate execution mode for the older asynchronous TOR request. It requires
an authorized, ready external provider at START and never runs as a fallback from prepared execution. The
participant log records mode, original and revision plan digests, update/disclosure/sample lineage, the exact
HMI input and returned-plan digests, requested backend status, and a complete/incomplete/failed outcome.

## Opt-in constrained research selection

An operator may call `StudyService.load_research_selection_binding(...)` after
preparing an idle trial and before START. The exact
`llm_pda_research_selection_binding_v1` object names one installed approved
library ID/version/digest, an opaque personalization-kind and catalog ID, sorted
eligible approved message/delivery IDs, explicit approved counterpart baseline
IDs for one-scope selection, provider/model/deployment identity, and optional
expected `policy`, `knowledge_base`, `prompt`, and `instruction` version/digest
pairs. It contains no policy, prompt, KB content, study mapping, or participant
identity. The existing Condition scopes and explicit source-field selection
remain authoritative. There is no default binding or automatic catalog choice.
At most 64 eligible message×delivery pairs are accepted as an engineering
preflight bound; each distinct referenced WAV is verified once.

The binding freezes the selected Condition, disclosure selection, scenario and
optional profile preparation digests, approved catalog, and library snapshot.
Source fields remain explicit. A selected `prep.*` field must already exist;
explicitly registered `sim.*` fields are collected at the explicit preparation point. A changed profile or
provider configuration requires rebinding before START. Reset of the same
prepared trial retains the frozen warning across reset. A fresh
preparation clears it. The safe research identity syntax for provider, model,
and deployment allows ASCII letters/digits followed by letters/digits,
`_ . : / -`, up to 256 characters. Control characters, spaces, credential-like
`@` forms, and arbitrary free text are rejected. The v1 development provider
configuration remains unchanged.

The research request is distinct: `llm_pda_llm_research_request_v1`. It carries
the existing correlation, trial, Condition, selection, config, time and
provider/model metadata plus binding/catalog/library/preparation digests. Its
decision context carries only kind, authorized scopes, approved catalog IDs,
counterpart IDs and bounded operator artifact identities. Its observations
carry only the selected source fields with source schema, simulation time and
sequence. It never contains the base warning text or parameters, full
Condition, endpoint, credentials, headers, or participant/session identity.
The exact `llm_pda_llm_research_response_v1` echoes all frozen identities and
returns only authorized `message_stimulus_id` and/or `delivery_stimulus_id` plus
an optional bounded research-provenance allowlist. Response validation is
chosen from the locally frozen request mode, never from a remote schema hint.
The existing v1 raw development contract remains available when no research
binding is installed.

Before the single worker is queued, a typed
`llm_pda_research_disclosure_v1` event is validated and committed to the local
participant trial event file. It records the exact selected observation values
with source schema, time, sequence, field names, and per-sample canonical
SHA-256, linked to the request digest and correlation ID. The event file is
created without overwriting an existing participant file. A failed local
commit prevents submission. The operational NDJSON contains only field
manifest, request/disclosure/sample/catalog/binding/library digests, bounded
provider claims and stage/result codes; it never contains disclosed values or
raw bodies. A committed queued-value record does not prove remote receipt.

After strict echo, scope, catalog and provenance validation, the Kit thread
combines returned IDs with explicit baseline counterpart IDs, then calls the
TASK-0021 resolver against the frozen approved library. Only successful local
resolution commits a WarningPlan for HMI. A failed asset or resolution check
emits `resolution_rejected` before HMI, with no raw/fixed fallback. The exact
plan and actual HMI result remain in the participant event log; operational
events record sanitized validation, resolution and HMI execution stages.
Provider-reported generation, response and finish fields are claims. An
artifact digest is independently meaningful only when the operator has bound
the deployment to those bytes. This feature supplies no policy, prompt, KB or
final study Condition logic.

## Condition disclosure selection

Selection is the only external-LLM value stored in a Condition. It uses the existing additive `extensions`
object; the top-level Condition schema is unchanged.

```json
{
  "extensions": {
    "llm_pda.external_context_v1": {
      "schema": "llm_pda_external_context_v1",
      "sources": [
        {"source_id": "sim.ego.v1", "fields": ["lane", "speed_mps"]}
      ]
    }
  }
}
```

Source IDs and fields must be explicit, unique, and known. Entries and fields are normalized to deterministic
sorted order and frozen by a selection digest. Wildcards, JSONPath, and raw live-state forwarding are not
supported. A selected unavailable or malformed source rejects the request.

Initial source IDs are:

- `sim.ego.v1`: lane, X/Z, heading, speed, longitudinal/lateral motion, validity;
- `sim.front_vehicle.v1`: availability, identity/lane, relative position, gap, speed, closing speed, TTC,
  validity;
- `sim.automation.v1`: active state, authority source/epoch, runtime mode;
- `sim.takeover.v1`: current trial state, last event, and fired event IDs captured at preparation;
- `sim.road.v1`: road status and distance to end;
- `sim.lane_context.v1`: explicit flattened front/rear gap, closing-speed, and TTC fields for each lane.
- `prep.personalization.v1`: the approved fields of an optional, frozen pretrial
  `llm_pda_personalization_context_v1`, including schema and digest;
- `prep.scenario.v1`: approved fields of the frozen
  `llm_pda_scenario_preparation_v1`, including schema, scenario digest, and
  preparation digest.

Preparation sources are available only through the same explicit Condition source/field
selection. They are copied from the pretrial snapshot into `ObservationContext`; adapters
do not query a mutable profile or Scenario at TOR. Their sample time and sequence are
`0.0` and `0`, meaning pretrial origin. Captured `sim.*` samples retain preparation time and sequence.
Selecting a missing profile or absent optional/unsafe field rejects the request. No
profile source is selected by default. Selected values may appear in the in-memory
researcher monitor until the existing reset/invalidation lifecycle clears it. The
trial event log keeps the full validated local preparation audit even when the external
selection discloses only a subset. Participant/session IDs never enter either source.

Future sensor/device sources implement `DataSource`, declare a stable descriptor, and register with
`DataSourceRegistry`; the request builder and connector do not change.

## Operator configuration and secrets

Operational binding is injected explicitly through `StudyService.configure_external_llm(...)` or the live
ScenarioManager equivalent. It is not loaded from participant, study, scenario, or Condition JSON. The exact
`llm_pda_llm_provider_config_v1` keys are:

```text
schema, provider_id, connector_id, endpoint, model, timeout_s,
minimum_interval_s, max_request_bytes, max_response_bytes, credential_ref
```

The endpoint must be HTTPS. Literal `localhost`, `127.0.0.1`, and `::1` may use HTTP for deterministic QA.
User-info, query strings, fragments, redirects, remote HTTP, invalid bounds, extra keys, and embedded secret
fields are rejected. Configuration is immutable while active. Only a redacted configuration digest enters
requests, status, diagnostics, or experiment events; endpoint and credential reference do not.

`credential_ref` is resolved just in time through an injected `SecretProvider`. The default resolver reads an
explicit environment variable reference. The credential value is used only for the authorization header and
is omitted from configuration snapshots, Conditions, plans, repr/error text, diagnostics, experiment logs,
and response validation output. Missing credentials make readiness fail and submission produces only a
sanitized connector category.

No prompt, policy, provider/model authorization, study timeout/rate choice, participant wording, fallback
policy, or raw-payload retention is supplied by this feature. Those remain researcher-controlled.

## Request and response contracts

Requests are canonical UTF-8 JSON (`sort_keys=True`, compact separators, non-finite values forbidden) with
schema `llm_pda_llm_request_v1`:

```text
schema
metadata
  request_id, correlation_id, epoch, trial_token, sequence
  provider_id, connector_id, model
  config_digest, condition_digest, selection_digest
  simulation_time_s, live_state_sequence, timeout_s
decision_context
  base_warning
  authorized_scopes {delivery, message}
observations
  source_id -> {schema, simulation_time_s, source_sequence, values}
```

Metadata, decision context, and observations are separate. Requests exclude participant/session IDs, wall
time, full Condition/extensions, endpoint, credential/header, device identity, and every unselected field.

Responses must use exact schema `llm_pda_llm_response_v1`, echo every correlation/provider/model/config/
condition/selection/epoch/trial field, and contain only a `proposal`. A proposal may contain `message`,
`modalities`, and allowlisted string metadata. A requested authorization scope must have its corresponding
output; a disabled scope must be absent. Unknown fields, duplicate JSON keys, non-finite/deep/oversized values,
unknown modalities/nested keys, invalid numeric bounds, stale ownership, late deadlines, secret echoes, and
world/HMI/plan commands are rejected. Raw bodies and arbitrary exception text are never logged.

## Lifecycle and audit

Exactly one non-daemon worker and one in-flight request are allowed. Minimum interval throttling is explicit.
Each request uses a fresh connection, finite socket timeout, response byte limit, and no retry. Reset changes
the provider epoch without waiting; late output is stale. Condition change, abort, completion, shutdown, and
disable also invalidate ownership. Shutdown rejects new work, closes transport, signals the worker, and joins
within configured timeout plus a small margin. Failure to join is a `DESIGN_BLOCKER`; detaching the worker or
starting an unapproved sidecar is forbidden.

Typed redacted events cover submit, reject, throttle, receive, timeout, sanitized error category, stale,
cancel, accept, plan, and shutdown. Events include correlation/epoch, source-field manifest, digests, byte
counts, and latency where applicable. They are mirrored to the active experiment event log and a unique,
non-overwriting operational NDJSON under the existing diagnostics directory. WarningPlan/HMI logging remains
the authoritative record of what was actually delivered. Neither audit path retains request/response bodies,
endpoint/header, credentials/references, arbitrary exceptions, or participant/session IDs.

## Researcher readiness and monitor

The collapsed researcher section keeps operational enablement, registry-derived readable fields, and the two
existing Condition influence scopes separate. Its **Test Connection** action is a no-network configuration,
credential, and worker preflight. `Ready` means the endpoint is contacted only on explicit authorized preparation;
it is not a wire-level endpoint health claim.

The monitor retains at most one selected-only redacted request view and one typed/sanitized result view in
memory. These defensive snapshots omit credentials/references, headers, endpoint, provider/connector
implementation IDs, digests, epochs/tokens, and participant/session identifiers. They are never
automatically logged and are cleared on new-trial activation, reset, Condition change, abort, completion,
disable, and shutdown. Late stale completions remain auditable events but cannot repopulate a cleared view.
