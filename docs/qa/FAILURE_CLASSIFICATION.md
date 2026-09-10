# QA Failure Classification and Routing

The QA Agent recommends a classification. The Orchestrator makes the final routing decision.

## DESIGN_ERROR

Use when the approved solution/architecture/API assumption is wrong or insufficient even if implemented
faithfully.

Examples:

- selected API cannot provide required behavior;
- approved lifecycle design cannot safely reset;
- device SDK contradicts design assumptions;
- acceptance criteria reveal an architectural conflict.

Default route: **Research / Solution Agent**.

## API_ASSUMPTION_ERROR

Use when an approved claim about an external or version-specific API, SDK, command-line option, extension
resolver, USD/PhysX behavior, or device interface is disproved or insufficient even though the
implementation followed the approved design.

Examples:

- an API signature or lifecycle differs in the installed version;
- a command-line setting does not provide the documented or assumed precedence/isolation;
- an extension resolver selects a different package than the approved design assumed;
- a vendor SDK's runtime behavior contradicts the recorded design assumption.

Default route: **Research / Solution Agent**. Route directly to Research rather than spending an
Implementation attempt on a disproved API assumption.

## IMPLEMENTATION_ERROR

Use when the approved design is sound but code/configuration does not implement it correctly.

Examples:

- missing bounds check;
- incorrect state transition;
- wrong parameter/unit;
- callback not released;
- file/path/config wiring error.

Default route: **Implementation Agent**.

## REGRESSION_ERROR

Use when previously validated behavior breaks because of the task.

Default route: **Implementation Agent**, unless evidence shows the approved design inherently caused the
regression, in which case route to **Research Agent**.

## TEST_ERROR

Use when the QA test itself is incorrect, outdated, non-deterministic, or asserts behavior not required by
the approved task/baseline.

Default route: **QA Agent**.

## ENVIRONMENT_ERROR

Use when correct QA execution is blocked by the environment rather than the implementation.

Examples:

- Omniverse installation unavailable;
- required extension/dependency missing from test machine;
- GPU/driver failure;
- required physical device not connected for a mandatory hardware test.

Default route: **Orchestrator**, which resolves the environment or escalates to the researcher.

Environment failure is not a QA PASS.

## FLAKY_BEHAVIOR

Use when results vary across supposedly equivalent runs and the source is not yet established.

Default route: **QA Agent reproduces and gathers evidence**, then Orchestrator reroutes as design,
implementation, test, or environment error.

## UNKNOWN

Use only when evidence is insufficient to distinguish categories.

Default route: **Research Agent investigation**, unless the Orchestrator has stronger evidence.

## Required failure record

Every failure should include:

- classification recommendation;
- failed test/scenario;
- exact failed assertion and expected vs observed behavior;
- reproduction steps;
- timestamp/run ID;
- relevant traceback/error snippet and small surrounding context;
- affected module, prim, USD path, extension, API, or device;
- full evidence/log path on disk;
- suspected component only if supported;
- whether the failure blocks all further QA or other tests were still completed.

Do not pass full raw Omniverse/Kit logs between agents by default. Preserve them on disk and inspect them
only when explicitly required for diagnosis.

## Retry accounting

Classification determines the route; it does not bypass the circuit breaker. After the initial QA
failure, the first specialist dispatch for each routed rework increments the task's QA-triggered
repair/retry counter exactly once. A full downstream chain is one cycle. After the third repair cycle also
fails QA, the Orchestrator sets `HUMAN_REVIEW_REQUIRED`, stops automatic specialist dispatches, and waits
for researcher direction. See `docs/DEVELOPMENT_WORKFLOW.md`.
