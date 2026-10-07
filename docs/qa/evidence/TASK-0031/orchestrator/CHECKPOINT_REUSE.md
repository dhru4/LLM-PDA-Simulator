# Task 31 QA checkpoint reuse

The owner requested checkpoints so completed QA need not be repeated unnecessarily. This record applies to XR Integration Task 6 and uses the existing repository harness; it changes no governance or scientific behavior.

Start with the current task manifest and the latest QA phase checkpoint under `qa_cycle_2` (or a later explicitly authorized cycle). `phase_checkpoint_initial.json` preserves completed native smoke/feature/security results and keeps the failed fault probe and unfinished checks explicit. Prefer a later finalized phase checkpoint when present. A phase checkpoint is evidence, not overall task PASS or manual acceptance.

Before reusing a result:

1. Independently load/validate the checkpoint with `tools.qa.qa_harness.load_checkpoint`. Verify its evidence files and source task/cycle/commit, candidate fingerprints and recorded runtime identities.
2. Compare the actual candidate with the exact 21-file implementation checkpoint. Check the accepted baseline, protected artifacts and original branch history. Preserve prior failed and incomplete evidence.
3. Recompute relevant source, fixture, helper, configuration and runtime dependency fingerprints. Use the task-scoped `checkpoint_dependency_map.json` and the checkpoint's exact materialized mappings. Logs, caches and random credentials are separate evidence/fresh inputs. Missing historical dependency hashes stay unknown.
4. Independently evaluate `repair_impact`, fingerprint equality, mandatory full-regression triggers and required QA coverage. A copied helper or matching task name alone does not establish eligibility. Unknown impact or changed relevant dependencies requires affected tests; mandatory regression rules still apply.
5. For eligible reuse, emit `make_reuse_evidence` with the source task/cycle/commit, current candidate, fingerprint/dependency facts and reason. Record the result as `PASS_REUSED`, never a newly executed PASS.
6. Use `resume_plan` to run failed checks first, invalidated related checks next, required unfinished checks next, then the applicable final confidence gate. Do not repeat a verified unrelated completed check merely because another phase failed.

Root verified the initial task map SHA-256 as `7df3b9420ba4f29bb5256273af6821f15792be9b5461fede9cbd847da8e00a5b`. Current runtime facts were independently checked in `checkpoint_runtime_verification.json`; these observations do not retroactively establish missing historical binary/profile hashes. Fresh before/after facts in later checkpoints provide stronger future reuse provenance.

No checkpoint accepts Task 2, merges Task 6, replaces the frozen Pre-QA anchor, approves a CLASS A pattern, or counts unexecuted Meta/browser/headset behavior as passed. Interface design and the additional Meta selection QA request were explicitly deferred by the owner. Continue the original Task 6 acceptance scope.
