# Preparation erratum — rawConditionNone and world comparison

Preserves remaining_fixture_plan.md unchanged. Its statement that m8 rawConditionNone necessarily selects DEFAULT no_warning_control after eleven cases is a QA-method assumption and is withdrawn. No runtime evidence/defect, test, native/gate execution or project-cycle cost follows from this correction. General C/P/L scope is approved in principle by Root; exact derived fixture bytes and release readers still await review.

## Actual public behavior and corrected legacy case

Protected scenario_manager.py:524 selects `raw_condition if raw_condition is not None else condition_manager.active_condition`. ConditionManager.__init__ initializes normalized DEFAULT_CONDITION, but ConditionManager.reset only invalidates external state/clears last_warning_plan; it does not assign DEFAULT. StudyService.prepare_trial passes the argument through its public compatibility facade. Therefore prior cases can leave a selected Condition; reset/abort do not prove fresh-default authority.

Restore the earlier intended **m7_hmi_demo legacy rawConditionNone** identity instead of the new plan's m8None. No scenario timing/HMI/JSON mutation. Preferred public retention sequence in the admitted sole service, while paused and logger inactive:

1. Public prepare_trial with exact pinned m7_hmi_demo and exact saved fixed_visual_only, PARTICIPANT/PREPARED; assert actual preparation success. This is an idle explicit selection, not a trial run or default-reset assumption.
2. Read actual full detached Condition through public service.warning_preparation_sources()['condition']; compare with the normalized saved fixed_visual_only returned by public service.validate_condition. Also record trial_status condition_id/provider/warning summary. Missing public snapshot is NOT_CAPTURED; do not inspect manager internals or silently set a fallback.
3. Public prepare_trial with the **same unchanged m7** and rawConditionNone. Capture warning_preparation_sources/actual trial_status again; require selected full Condition equal to step2. This is retention of the explicitly selected fixed_visual_only, not inferred DEFAULT.
4. Public prepare_warning/run with fresh approved QA context; observe actual saved events/TOR/HMI/logging using that retained Condition. The original m7 inline hmi block remains unchanged as legacy input, but is not asserted to override the selected Condition or automatically emit its audio. Exact selected Condition→WarningPlan→actual HMI remains authoritative.

These two idle preparation calls and one run comprise the one separate legacy case; they do not replace/rewrite the eleven exact saved trials or fabricate an additional shortened trial. Prior case order no longer determines the expected rawNone output. Existing public-only zero-owner admission, paused source guards, unique logger identity, bounded updates and independent cleanup remain strict.

Optional distinct fresh-default observation, only if separately dispatched: immediately after one genuine fresh zero-owner public StudyService.for_stage, before any condition selection, read public warning_preparation_sources Condition and verify it against source-backed normalized DEFAULT. Only then may rawNone be expected to retain that actually observed default. Do not create a second service, infer freshness from reset, inspect private fields or rerun a native app for this preparation. Fresh-default observation is not needed to execute the corrected explicit-selection legacy case above.

## Response/world-mutation assertion scope

The original plan's P4 statement is an effect comparison, not a stationary-world assertion. During an actual saved driving trial, normal controller/traffic/PhysX updates continue. Capture actual public state/control/event observations and loaded layer/ISO/edit-target facts at comparable simulation-time/update/condition/seed provenance, retaining whole same-control baseline and response-arrival/rejection markers. Paused boundaries remain exact source-authoring guards.

A rejected provider proposal must produce no accepted HMI/plan/world command according to public typed monitor/events, with ordinary existing-authority motion assessed against the corresponding same-control baseline. Do not demand exact equality between two adjacent moving-world frames, interpret expected controller authoring as AI source writing, or infer actual PhysX movement from authored Xforms alone. Conversely, response-correlated source changes cannot be waived merely because the disk hash is unchanged. If public observations cannot attribute a difference to the baseline controller rather than the response, retain UNKNOWN/NOT_CAPTURED and resolve the comparator; do not invent cross-version tolerances or assert no-world-mutationPASS.

No tests/native/gate execution. Signed repair2FAIL and original fixture plan remain untouched; this file is the narrow successor for future reviewed case receipts.
