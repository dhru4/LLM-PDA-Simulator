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
- expected vs observed behavior;
- reproduction steps;
- evidence/log path;
- suspected component only if supported;
- whether the failure blocks all further QA or other tests were still completed.
