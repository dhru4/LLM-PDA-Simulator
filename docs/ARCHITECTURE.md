# Software Architecture - v0.8.0 Baseline

```text
Researcher UI
   |-- Session / participant / trial
   |-- Scenario selection
   `-- Condition selection
             |
             v
      Trial / Scenario Manager
       |       |       |
       |       |       +--> Event Scheduler
       |       +----------> Ego Controller (PhysX)
       +------------------> Traffic Controller (kinematic)
                              |
                              v
                         Omniverse / USD
                              |
                              v
                         Perception (read-only)
                              |
                              v
                           Live State
                              |
                    +---------+---------+
                    |                   |
                   v                   v
              Experiment Logger   Warning Decision Manager
                                        |
                                        v
                                   WarningPlan
                                        |
                                        v
                                   HMI Manager
                                 /      |      \
                              Visual   Audio   Tactile
```

An explicitly configured external provider adds an operator-initiated, read-only preparation branch before
the driving timeline starts:

```text
pretrial snapshot (Kit thread) -> DataSourceRegistry -> canonical LLM request
  -> one bounded transport worker -> strict response/current-trial gate
  -> typed DecisionProposal -> Warning Decision Manager -> validated frozen WarningPlan
  -> later TOR execution by HMI
```

The worker owns transport only. It has no Kit/USD/physics/traffic/HMI/UI/logger access. Fixed and disabled
conditions do not create a request. Fixed conditions also prepare locally. The explicit `PREPARED` execution
mode is the default. START checks all bound preparation inputs, then seals immutable revision 0 before the
vehicle or timeline starts. TOR closes the update gate and passes the current frozen revision directly to HMI;
it does no provider readiness, polling, request, library lookup, or plan generation. The `LIVE_EXTERNAL` mode
is a separate explicit operator choice for asynchronous TOR generation and requires an authorized external
Condition. It is independent of participant runtime mode. See `EXTERNAL_LLM_PIPELINE.md`.

During a running prepared research trial, an operator can request one selected-traffic update before TOR.
The Kit thread captures only the Condition-selected `sim.front_vehicle.v1` and/or `sim.lane_context.v1`
fields; the existing single worker returns an exact typed `keep` or approved-stimulus `replace` response.
The Kit thread validates and resolves replacement IDs into a new immutable revision. A pending, rejected,
failed, or late update leaves the last valid revision in the slot. The local event log links preparation and
revision digests to the exact HMI input and actual modality backend results. Vehicle takeover and automation
release proceed independently of warning execution errors.

## Scenario vs Condition

A **Scenario** describes the physical driving situation: ego setup, traffic, hazards,
TOR trigger and trial end.

A **Condition** describes the experimental manipulation: warning enabled/disabled,
message, modalities, intensity/duration and decision-provider policy.

The same Scenario must be runnable under many Conditions without copying/changing the
traffic scenario.

## AI provider layer

Rule or external LLM engines register as Warning Decision providers. A Condition may independently authorize
delivery and message personalization. External LLM transport returns only a validated typed proposal; the
core manager creates the standardized `WarningPlan` and HMI executes that plan. RAG remains outside the
implemented simulator-to-LLM pipeline.
