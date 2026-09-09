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

## Scenario vs Condition

A **Scenario** describes the physical driving situation: ego setup, traffic, hazards,
TOR trigger and trial end.

A **Condition** describes the experimental manipulation: warning enabled/disabled,
message, modalities, intensity/duration and decision-provider policy.

The same Scenario must be runnable under many Conditions without copying/changing the
traffic scenario.

## Future AI layer

A future LLM/RAG/rule engine registers as a Warning Decision provider. It may be
authorized by the Condition to personalize delivery, message, or both. It returns only
provider output; the core manager creates a standardized `WarningPlan` and HMI executes
that plan.
