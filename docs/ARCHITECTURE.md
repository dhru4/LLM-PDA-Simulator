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
conditions do not create a request. Fixed conditions also prepare locally. START requires a current prepared
artifact, and TOR executes a fresh copy of that frozen plan without provider work. See `EXTERNAL_LLM_PIPELINE.md`.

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
