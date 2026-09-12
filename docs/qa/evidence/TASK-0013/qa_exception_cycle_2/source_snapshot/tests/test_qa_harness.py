from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("qa_harness", ROOT / "tools" / "qa" / "qa_harness.py")
qa = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(qa)


def base_pattern(status="ACTIVE"):
    pattern = {
        "pattern_id": "PAT-001", "version": "1", "description": "bounded docs change",
        "source_task": "TASK-X", "source_design": "V1", "source_commit": "abc123",
        "allowed_domains": ["governance"], "allowed_paths": ["docs/**"],
        "protected_domains": ["simulator_runtime"], "forbidden_paths": ["docs/qa/evidence/**"],
        "required_acceptance_criteria": ["AC-1"], "required_qa_checks": ["docs_test"],
        "baseline_requirements": {"commit": "base"}, "dependencies": {"python": "3.12"},
        "status": status, "approval": {},
    }
    if status == "ACTIVE":
        pattern["approval"] = {"state": "RESEARCHER_APPROVED", "pattern_id": "PAT-001", "version": "1",
                               "reference": "decision-1", "approved_digest": qa.pattern_digest(pattern)}
    return pattern


def eligibility(pattern=None, actual_paths=("docs/note.md",)):
    pattern = pattern or base_pattern()
    task = {"pattern_id": "PAT-001", "pattern_version": "1", "expected_paths": ["docs/note.md"],
            "affected_domains": ["governance"]}
    current = {"baseline": {"commit": "base"}, "dependencies": {"python": "3.12"},
               "required_qa_checks": ["docs_test"], "stale": False}
    mapping = {"governance": ["docs/**"], "simulator_runtime": ["extension/**"]}
    return qa.evaluate_eligibility(task, {"schema_version": 1, "patterns": [pattern]}, list(actual_paths), current, mapping)


def check(check_id, status, domains=()):
    return {"check_id": check_id, "status": status, "origin": "cycle-1", "candidate": "head",
            "reference": "base", "domains": list(domains), "dependencies": ["python"],
            "valid": status not in {"FAIL", "INVALIDATED", "NOT_EXECUTED"}, "invalidation_reason": ""}


class RegistryEligibilityTests(unittest.TestCase):
    def test_exact_active_approved_is_eligible(self):
        self.assertEqual("CLASS_A_ELIGIBLE", eligibility()["result"])

    def test_missing_pattern_is_ineligible(self):
        task = {"pattern_id": "missing", "pattern_version": "1", "expected_paths": [], "affected_domains": []}
        result = qa.evaluate_eligibility(task, {"schema_version": 1, "patterns": []}, [], {}, {})
        self.assertEqual("CLASS_A_INELIGIBLE", result["result"])

    def test_nonactive_and_unapproved_patterns_are_ineligible(self):
        for status in ("DRAFT", "PENDING_RESEARCHER_APPROVAL", "SUSPENDED", "REQUIRES_REVALIDATION"):
            with self.subTest(status=status):
                self.assertEqual("CLASS_A_INELIGIBLE", eligibility(base_pattern(status))["result"])
        active = base_pattern(); active["approval"] = {}
        self.assertEqual("CLASS_A_INELIGIBLE", eligibility(active)["result"])

    def test_scope_and_stale_facts_fail_closed(self):
        self.assertEqual("CLASS_A_INELIGIBLE", eligibility(actual_paths=("extension/x.py",))["result"])

    def test_registry_contains_no_active_pattern(self):
        registry = json.loads((ROOT / "docs" / "qa" / "class_a_patterns.json").read_text(encoding="utf-8"))
        self.assertFalse(qa.validate_registry(registry))
        self.assertFalse(any(p.get("status") == "ACTIVE" for p in registry["patterns"]))


class TransitionAuditTests(unittest.TestCase):
    def test_autonomous_transitions_to_active_are_rejected(self):
        for status in ("DRAFT", "SUSPENDED", "REQUIRES_REVALIDATION"):
            current = base_pattern(status); proposed = dict(current); proposed["status"] = "ACTIVE"
            with self.subTest(status=status):
                self.assertFalse(qa.guard_transition(current, proposed)["allowed"])

    def test_material_revision_requires_renewed_approval(self):
        current = base_pattern(); proposed = dict(current); proposed["description"] = "broader"
        self.assertFalse(qa.guard_transition(current, proposed)["allowed"])

    def test_retained_pre_downgrade_approval_cannot_reactivate(self):
        downgraded = qa.downgrade_after_failed_audit(base_pattern(), "scope")
        proposed = dict(downgraded); proposed["status"] = "ACTIVE"
        result = qa.guard_transition(downgraded, proposed)
        self.assertFalse(result["allowed"])
        self.assertIn("reactivation requires a new explicit researcher approval", result["reasons"])

    def test_refreshed_approval_cannot_hide_same_version_material_revision(self):
        current = base_pattern(); proposed = dict(current); proposed["description"] = "materially broader"
        proposed["approval"] = {"state": "RESEARCHER_APPROVED", "pattern_id": "PAT-001", "version": "1",
                                "reference": "new-decision", "approved_digest": qa.pattern_digest(proposed)}
        result = qa.guard_transition(current, proposed)
        self.assertFalse(result["allowed"])
        self.assertIn("material revision requires a new exact version", result["reasons"])

    def test_explicit_state_bound_reactivation_is_allowed(self):
        downgraded = qa.downgrade_after_failed_audit(base_pattern(), "scope")
        proposed = dict(downgraded); proposed["status"] = "ACTIVE"
        proposed["approval"] = {"state": "RESEARCHER_APPROVED", "pattern_id": "PAT-001", "version": "1",
                                "reference": "reactivation-decision", "approved_digest": qa.pattern_digest(proposed),
                                "kind": "REACTIVATION", "from_status": "SUSPENDED",
                                "from_state_digest": qa.pattern_state_digest(downgraded)}
        self.assertTrue(qa.guard_transition(downgraded, proposed)["allowed"])

    def test_copied_pre_downgrade_reference_cannot_reactivate(self):
        active = base_pattern()
        downgraded = qa.downgrade_after_failed_audit(active, "scope")
        proposed = dict(downgraded); proposed["status"] = "ACTIVE"; proposed["approval"] = dict(downgraded["approval"])
        proposed["approval"].update({"kind": "REACTIVATION", "from_status": "SUSPENDED",
                                     "from_state_digest": qa.pattern_state_digest(downgraded)})
        result = qa.guard_transition(downgraded, proposed)
        self.assertFalse(result["allowed"])
        self.assertIn("reactivation approval reference must be distinct from pre-downgrade approval", result["reasons"])

    def test_new_version_with_exact_renewed_approval_is_allowed(self):
        current = base_pattern(); proposed = dict(current); proposed["description"] = "materially broader"; proposed["version"] = "2"
        proposed["approval"] = {"state": "RESEARCHER_APPROVED", "pattern_id": "PAT-001", "version": "2",
                                "reference": "version-2-decision", "approved_digest": qa.pattern_digest(proposed)}
        self.assertTrue(qa.guard_transition(current, proposed)["allowed"])

    def test_sampling_is_stable_and_approximately_twenty_percent(self):
        first = qa.sample_audit("TASK-1", "base", "PAT", "1")
        self.assertEqual(first, qa.sample_audit("TASK-1", "base", "PAT", "1"))
        count = sum(qa.sample_audit(f"TASK-{i}", "base", "PAT", "1")["result"] == "CLASS_A_AUDIT_REQUIRED" for i in range(1000))
        self.assertGreaterEqual(count, 170); self.assertLessEqual(count, 230)

    def test_sampling_and_objective_triggers_expand_audit(self):
        self.assertTrue(qa.expanded_audit_required([], True)["required"])
        self.assertTrue(qa.expanded_audit_required(["first_post_activation_use"], False)["required"])

    def test_audit_and_general_full_regression_trigger_lists_are_distinct(self):
        config = json.loads((ROOT / "docs" / "qa" / "qa_harness_config.json").read_text(encoding="utf-8"))
        audit = set(config["class_a_mandatory_audit_triggers"])
        general = set(config["full_regression_triggers"])
        self.assertEqual(qa.CLASS_A_MANDATORY_AUDIT_TRIGGERS, audit)
        self.assertEqual(qa.GENERAL_FULL_REGRESSION_TRIGGERS, general)
        self.assertNotEqual(audit, general)
        self.assertIn("first_post_activation_use", audit)
        self.assertIn("release_candidate", general)

    def test_general_trigger_matrix_and_uncertainty_require_full_regression(self):
        expected = {"release_candidate", "scene_structural_change", "physics_change",
                    "architecture_boundary_change", "kit_omniverse_version_change",
                    "dependency_map_change", "accepted_baseline_change", "major_schema_change",
                    "multiple_interacting_subsystems", "repair_scope_unexpectedly_broad",
                    "impact_uncertain", "class_a_audit_uncertainty", "researcher_request"}
        for trigger in expected:
            with self.subTest(trigger=trigger):
                self.assertTrue(qa.full_regression_required([trigger])["required"])
        uncertain = qa.full_regression_required(["unmapped_future_trigger"])
        self.assertTrue(uncertain["required"])
        self.assertEqual(["unmapped_future_trigger"], uncertain["unknown_triggers"])
        with tempfile.TemporaryDirectory() as temporary:
            triggers = Path(temporary) / "triggers.json"
            triggers.write_text('["impact_uncertain"]', encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                code = qa.main(["full-regression-required", str(triggers)])
            self.assertEqual(0, code)
            self.assertTrue(json.loads(output.getvalue())["required"])

    def test_failed_audit_downgrades_and_cannot_reactivate(self):
        downgraded = qa.downgrade_after_failed_audit(base_pattern(), "scope")
        self.assertEqual("SUSPENDED", downgraded["status"])
        proposed = dict(downgraded); proposed["status"] = "ACTIVE"; proposed["approval"] = {}
        self.assertFalse(qa.guard_transition(downgraded, proposed)["allowed"])


class PreQaReadinessTests(unittest.TestCase):
    APPROVED_ANCHOR = ROOT / "docs" / "qa" / "pre_qa_anchors" / "TASK-0004-v1.1.json"
    APPROVED_DIGEST = "51933e901b1b6ddf42f0b19928ca9be7d75f4e713520019c43495b09fac62f86"

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.record = qa.parse_pre_qa_manifest(ROOT / "docs" / "tasks" / "completed" / "TASK-0004-harness-efficiency-v1.md")
        for relative in ("tools/qa/qa_harness.py", "docs/qa/class_a_patterns.json",
                         "docs/qa/qa_harness_config.json", "tests/test_qa_harness.py",
                         "docs/tasks/active/TASK-0002-target-modular-platform-architecture.md"):
            (self.root / relative).parent.mkdir(parents=True, exist_ok=True)
        (self.root / "tools/qa/qa_harness.py").write_text("# harness\n", encoding="utf-8")
        (self.root / "docs/qa/class_a_patterns.json").write_text(
            json.dumps({"schema_version": 1, "patterns": []}), encoding="utf-8")
        source_config = json.loads((ROOT / "docs/qa/qa_harness_config.json").read_text(encoding="utf-8"))
        (self.root / "docs/qa/qa_harness_config.json").write_text(json.dumps(source_config), encoding="utf-8")
        (self.root / "tests/test_qa_harness.py").write_text(
            "def test_pre_qa_gate_catches_missing_general_full_regression_triggers():\n    pass\n", encoding="utf-8")
        (self.root / "docs/tasks/active/TASK-0002-target-modular-platform-architecture.md").write_text(
            "unchanged\n", encoding="utf-8")

    def run_gate(self, record=None, anchor=None, digest=None):
        return qa.run_pre_qa_gate(self.root, record or self.record,
                                  approved_anchor=anchor or self.APPROVED_ANCHOR,
                                  expected_anchor_digest=digest or self.APPROVED_DIGEST,
                                  test_runner=lambda target: (True, "focused test passed"),
                                  path_unchanged_checker=lambda target, reference: (True, "unchanged"))

    def test_pre_qa_gate_catches_missing_general_full_regression_triggers(self):
        self.assertEqual("PRE_QA_READY", self.run_gate()["result"])
        config_path = self.root / "docs/qa/qa_harness_config.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        del config["full_regression_triggers"]
        config_path.write_text(json.dumps(config), encoding="utf-8")
        missing = self.run_gate()
        self.assertEqual("PRE_QA_NOT_READY", missing["result"])
        self.assertIn("PREQA-005", missing["failed_required_ids"])
        self.assertIn("PREQA-006", missing["failed_required_ids"])
        config["full_regression_triggers"] = config["class_a_mandatory_audit_triggers"]
        config_path.write_text(json.dumps(config), encoding="utf-8")
        substituted = self.run_gate()
        self.assertEqual("PRE_QA_NOT_READY", substituted["result"])
        self.assertIn("PREQA-006", substituted["failed_required_ids"])

    def test_pre_qa_gate_ready_with_exact_frozen_obligations(self):
        result = self.run_gate()
        self.assertEqual("PRE_QA_READY", result["result"])
        self.assertFalse(result["failed_required_ids"])
        self.assertEqual(self.APPROVED_DIGEST, result["approved_anchor_digest"])

    def test_pre_qa_gate_rejects_weakened_frozen_required_obligation(self):
        weakened = json.loads(json.dumps(self.record))
        weakened["obligations"][0]["required"] = False
        result = self.run_gate(weakened)
        self.assertEqual("PRE_QA_NOT_READY", result["result"])
        self.assertEqual(["PRE_QA_TRUST_ANCHOR"], result["failed_required_ids"])

    def test_recomputed_candidate_digest_cannot_hide_deleted_obligation(self):
        candidate = json.loads(json.dumps(self.record))
        candidate["obligations"] = [item for item in candidate["obligations"] if item["requirement_id"] != "PREQA-006"]
        candidate["declared_digest"] = qa.pre_qa_obligation_digest(candidate)
        result = self.run_gate(candidate)
        self.assertEqual("PRE_QA_NOT_READY", result["result"])
        self.assertIn("candidate obligations do not match approved anchor", result["evidence"][0]["detail"])

    def test_candidate_approved_obligation_mutation_fails_anchor_comparison(self):
        candidate = json.loads(json.dumps(self.record))
        candidate["obligations"][4]["description"] = "mutated approved obligation"
        candidate["declared_digest"] = qa.pre_qa_obligation_digest(candidate)
        self.assertEqual("PRE_QA_NOT_READY", self.run_gate(candidate)["result"])

    def test_changed_anchor_content_fails_external_digest(self):
        anchor = json.loads(self.APPROVED_ANCHOR.read_text(encoding="utf-8"))
        anchor["obligations"][0]["description"] = "changed anchor"
        changed_path = self.root / "changed-anchor.json"
        changed_path.write_text(json.dumps(anchor), encoding="utf-8")
        result = self.run_gate(anchor=changed_path)
        self.assertEqual("PRE_QA_NOT_READY", result["result"])
        self.assertIn("canonical approved anchor digest mismatch", result["evidence"][0]["detail"])

    def test_revised_requirements_need_new_approved_tuple_and_digest(self):
        candidate = json.loads(json.dumps(self.record))
        candidate["task_revision"] = "V1.2"
        candidate["researcher_approval_reference"] = "TASK-0004-PRE-QA-V1.2-NEW-RESEARCHER-APPROVAL"
        candidate["obligations"][0]["description"] = "newly approved requirement revision"
        candidate["declared_digest"] = qa.pre_qa_obligation_digest(candidate)
        self.assertEqual("PRE_QA_NOT_READY", self.run_gate(candidate)["result"])

        new_anchor = json.loads(self.APPROVED_ANCHOR.read_text(encoding="utf-8"))
        new_anchor["task_revision"] = candidate["task_revision"]
        new_anchor["trust_design_revision"] = "V1.3"
        new_anchor["researcher_approval_reference"] = candidate["researcher_approval_reference"]
        new_anchor["obligations"] = candidate["obligations"]
        new_anchor_path = self.root / "new-approved-anchor.json"
        new_anchor_path.write_text(json.dumps(new_anchor), encoding="utf-8")
        new_digest = qa.sha256_json(new_anchor)
        self.assertEqual("PRE_QA_READY", self.run_gate(candidate, new_anchor_path, new_digest)["result"])

    def test_unchanged_v11_anchor_is_ready(self):
        result = self.run_gate()
        self.assertEqual("PRE_QA_READY", result["result"])
        self.assertEqual("V1.1", result["approval_tuple"]["task_revision"])

    def test_missing_anchor_or_digest_fails_closed(self):
        missing_both = qa.run_pre_qa_gate(self.root, self.record)
        missing_digest = qa.run_pre_qa_gate(self.root, self.record, approved_anchor=self.APPROVED_ANCHOR)
        self.assertEqual("PRE_QA_NOT_READY", missing_both["result"])
        self.assertEqual("PRE_QA_NOT_READY", missing_digest["result"])

    def test_pre_qa_cli_missing_trust_inputs_emits_fail_closed_json(self):
        output = io.StringIO()
        manifest = ROOT / "docs" / "tasks" / "completed" / "TASK-0004-harness-efficiency-v1.md"
        with redirect_stdout(output):
            code = qa.main(["pre-qa", str(manifest), "--root", str(self.root)])
        result = json.loads(output.getvalue())
        self.assertEqual(1, code)
        self.assertEqual("PRE_QA_NOT_READY", result["result"])


class PreQaDiscoveryTargetTests(unittest.TestCase):
    PLATFORM_CONTRACTS_SHA256 = "1630cdeed5283049e82b5ffa3ceaea96344d116b9f868c8198f50adb93600438"
    PLATFORM_CONTRACT_TESTS_SHA256 = "c567053854cb3cbf8317ef8f3e63350e533a9529e58a88cb8a50b770ea5cc422"

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "tests").mkdir()

    def _write_test(self, name, source):
        path = self.root / "tests" / name
        path.write_text(source, encoding="utf-8")
        return path

    def _run_gate_for_target(self, target):
        obligation = {
            "requirement_id": "TEST-DISCOVERY",
            "description": "exercise exact test target",
            "verification_type": "test_passes",
            "target": target,
            "required": True,
        }
        record = {
            "schema": qa.PRE_QA_SCHEMA,
            "task_id": "TASK-TEST",
            "frozen": True,
            "freeze_authority": "Orchestrator test authority",
            "task_revision": "V1",
            "source_commit": "0" * 40,
            "researcher_approval_reference": "TEST-APPROVAL",
            "obligations": [obligation],
        }
        record["declared_digest"] = qa.pre_qa_obligation_digest(record)
        anchor = {
            "schema": qa.PRE_QA_ANCHOR_SCHEMA,
            "task_id": record["task_id"],
            "task_revision": record["task_revision"],
            "trust_design_revision": "TEST-DESIGN-V1",
            "source_commit": record["source_commit"],
            "researcher_approval_reference": record["researcher_approval_reference"],
            "obligations": record["obligations"],
        }
        anchor_path = self.root / "anchor.json"
        anchor_path.write_text(json.dumps(anchor), encoding="utf-8")
        return qa.run_pre_qa_gate(
            self.root,
            record,
            approved_anchor=anchor_path,
            expected_anchor_digest=qa.sha256_json(anchor),
        )

    def test_discovery_target_executes_intended_tests(self):
        self._write_test(
            "test_intended.py",
            "import unittest\n\nclass Intended(unittest.TestCase):\n"
            "    def test_passes(self):\n        self.assertTrue(True)\n",
        )
        self._write_test(
            "test_not_intended.py",
            "import unittest\n\nclass NotIntended(unittest.TestCase):\n"
            "    def test_fails(self):\n        self.fail('must not run')\n",
        )
        result = self._run_gate_for_target("discover:tests/test_intended.py")
        self.assertEqual("PRE_QA_READY", result["result"])
        self.assertIn("Ran 1 tests", result["evidence"][0]["detail"])

    def test_invalid_discovery_targets_fail_closed(self):
        self._write_test("test_zero.py", "# deliberately contains no tests\n")
        self._write_test(
            "test_failing.py",
            "import unittest\n\nclass Failing(unittest.TestCase):\n"
            "    def test_fails(self):\n        self.fail('expected failure')\n",
        )
        targets = (
            "discover:tests/test_missing.py",
            "discover:test_zero.py",
            "discover:tests/nested/test_zero.py",
            "discover:tests/test_zero.py",
            "discover:tests/test_failing.py",
        )
        for target in targets:
            with self.subTest(target=target):
                result = self._run_gate_for_target(target)
                self.assertEqual("PRE_QA_NOT_READY", result["result"])
                self.assertEqual(["TEST-DISCOVERY"], result["failed_required_ids"])

    def test_dotted_targets_remain_compatible(self):
        (self.root / "tests" / "__init__.py").write_text("", encoding="utf-8")
        self._write_test(
            "test_dotted.py",
            "import unittest\n\nclass Dotted(unittest.TestCase):\n"
            "    def test_passes(self):\n        self.assertEqual(2, 1 + 1)\n",
        )
        passed, detail = qa._run_pre_qa_test_target(
            self.root, "tests.test_dotted.Dotted.test_passes"
        )
        self.assertTrue(passed, detail)

    def test_task_0008_candidate_hashes_are_preserved(self):
        accepted_f1_commit = "d95fd51f42067f88807fd4ad2fbec924e03509b1"
        implementation = subprocess.run(
            [
                "git",
                "show",
                f"{accepted_f1_commit}:extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py",
            ],
            cwd=ROOT,
            check=True,
            capture_output=True,
        ).stdout
        tests = subprocess.run(
            ["git", "show", f"{accepted_f1_commit}:tests/test_platform_contracts.py"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        ).stdout
        self.assertEqual(
            self.PLATFORM_CONTRACTS_SHA256,
            hashlib.sha256(implementation).hexdigest(),
        )
        self.assertEqual(
            self.PLATFORM_CONTRACT_TESTS_SHA256,
            hashlib.sha256(tests).hexdigest(),
        )


class ScopeFingerprintTests(unittest.TestCase):
    def test_logger_provenance_test_has_narrow_known_domain(self):
        config = json.loads((ROOT / "docs" / "qa" / "qa_harness_config.json").read_text(encoding="utf-8"))
        mapping = config["domain_paths"]
        self.assertEqual(["logging_provenance"], qa.domains_for_path("tests/test_experiment_logger.py", mapping))
        self.assertEqual([], qa.domains_for_path("tests/test_genuinely_unmapped.py", mapping))

    def test_allowed_and_protected_scope(self):
        mapping = {"governance": ["docs/**"], "simulator_runtime": ["extension/**"]}
        good = qa.check_scope(["docs/a.md"], allowed_paths=["docs/**"], allowed_domains=["governance"], domain_paths=mapping)
        bad = qa.check_scope(["extension/x.py"], allowed_paths=["**"], protected_domains=["simulator_runtime"], domain_paths=mapping)
        self.assertEqual("SCOPE_OK", good["result"])
        self.assertEqual("SCOPE_VIOLATION", bad["result"])

    def test_absolute_and_traversal_paths_are_rejected(self):
        for path in ("../outside", "/absolute", "C:\\outside"):
            with self.subTest(path=path):
                self.assertEqual("SCOPE_VIOLATION", qa.check_scope([path], allowed_paths=["**"])["result"])

    def test_fingerprints_reuse_and_invalidate(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); (root / "a.txt").write_text("one", encoding="utf-8")
            first = qa.fingerprint(root, ["a.txt"], {"kit": "x"})
            self.assertEqual("REUSE", qa.compare_fingerprints(first, qa.fingerprint(root, ["a.txt"], {"kit": "x"}))["result"])
            (root / "a.txt").write_text("two", encoding="utf-8")
            self.assertEqual("INVALIDATE", qa.compare_fingerprints(first, qa.fingerprint(root, ["a.txt"], {"kit": "x"}))["result"])


class CheckpointRepairTests(unittest.TestCase):
    def test_pass_reused_requires_provenance(self):
        checkpoint = {"schema_version": 1, "checks": [check("x", "PASS_REUSED")]}
        self.assertTrue(any("provenance" in error for error in qa.validate_checkpoint(checkpoint)))

    def test_atomic_checkpoint_round_trip(self):
        record = check("x", "PASS_REUSED")
        record["provenance"] = {"source_task": "T", "source_cycle": 1, "source_commit": "c", "reason": "same",
                                "fingerprint_facts": {"digest": "d"}, "dependency_facts": {"python": "3.12"}}
        checkpoint = {"schema_version": 1, "checks": [record]}
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "cp.json"; qa.save_checkpoint(path, checkpoint)
            self.assertEqual(checkpoint, qa.load_checkpoint(path))

    def test_repair_reuse_invalidate_continue_and_uncertain(self):
        checkpoint = {"schema_version": 1, "checks": [check("pass", "PASS_CURRENT", ["governance"]), check("failed", "FAIL", ["qa_harness"])]}
        config = {"domain_paths": {"governance": ["docs/**"], "qa_harness": ["tools/qa/**"]}}
        unrelated = qa.repair_impact(["tools/qa/x.py"], checkpoint, config)
        actions = {item["check_id"]: item["action"] for item in unrelated["checks"]}
        self.assertEqual("REUSE", actions["pass"]); self.assertEqual("CONTINUE", actions["failed"])
        related = qa.repair_impact(["docs/x.md"], checkpoint, config)
        self.assertEqual("INVALIDATE", related["checks"][0]["action"])
        unknown = qa.repair_impact(["misc/x"], checkpoint, config)
        self.assertEqual("UNCERTAIN", unknown["result"])

    def test_dependency_change_invalidates_and_protected_change_broadens(self):
        checkpoint = {"schema_version": 1, "checks": [check("pass", "PASS_CURRENT", ["governance"])]}
        config = {"domain_paths": {"governance": ["docs/**"], "scenes": ["scenes/**"]},
                  "protected_domains": ["scenes"]}
        dependency = qa.repair_impact(["docs/x.md"], checkpoint, config, changed_dependencies=["python"])
        self.assertEqual("INVALIDATE", dependency["checks"][0]["action"])
        protected = qa.repair_impact(["scenes/x.usda"], checkpoint, config)
        self.assertEqual("UNCERTAIN", protected["result"])

    def test_resume_orders_failure_then_invalidated_then_not_executed_and_gate(self):
        checkpoint = {"schema_version": 1, "checks": [check("later", "NOT_EXECUTED"), check("bad", "FAIL"),
                                                       check("related", "INVALIDATED"), check("good", "PASS_CURRENT")]}
        self.assertEqual(["bad", "related", "later", "final_confidence_gate"], qa.resume_plan(checkpoint, repaired_runtime_candidate=True))

    def test_repair_counter_remains_three_cycle_circuit_breaker(self):
        self.assertEqual({"count": 1, "circuit_breaker": "OPEN"}, qa.next_repair_counter(0))
        self.assertEqual({"count": 3, "circuit_breaker": "TRIPPED"}, qa.next_repair_counter(2))

    def test_compact_reuse_evidence_is_deterministic(self):
        kwargs = dict(check_id="x", source_task="T", source_cycle=1, source_commit="abc",
                      current_candidate="def", fingerprint_facts={"digest": "d"},
                      dependency_facts={"python": "3.12"}, reason="unchanged")
        self.assertEqual(qa.make_reuse_evidence(**kwargs), qa.make_reuse_evidence(**kwargs))

    def test_cli_emits_machine_readable_registry_result(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = qa.main(["validate-registry", str(ROOT / "docs" / "qa" / "class_a_patterns.json")])
        self.assertEqual(0, code)
        self.assertTrue(json.loads(output.getvalue())["valid"])


if __name__ == "__main__":
    unittest.main()
