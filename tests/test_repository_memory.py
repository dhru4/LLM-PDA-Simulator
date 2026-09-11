import copy
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "docs" / "memory" / "repository_memory_v1.json"
MODULE_PATH = ROOT / "tools" / "memory" / "repository_memory.py"
SPEC = importlib.util.spec_from_file_location("repository_memory", MODULE_PATH)
memory = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(memory)


def catalog_copy():
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def valid_catalog():
    return memory.load_and_validate(CATALOG_PATH, ROOT)


def extension_context():
    return {
        "domains": ["runtime_qa"],
        "components": ["extension_provenance"],
        "environment_tags": ["Windows"],
        "versions": [
            "kit:110.2.0+feature.342835.698af100.gl",
            "llmpda.sim:0.1.0",
        ],
    }


class CatalogTests(unittest.TestCase):
    def test_exact_r2_backfill_and_sorted_ids(self):
        catalog = valid_catalog()
        expected = {
            "tasks": ["task-0001", "task-0002-r2", "task-0004", "task-0005", "task-0006"],
            "experiences": [
                "exp-harness-lifecycle-path-and-exact-domain-map",
                "exp-locked-kit-log-acquisition",
                "exp-pre-qa-colocated-digest-bypass",
                "exp-repository-extension-shadowing",
            ],
            "decisions": [
                "dec-class-a-separate-exact-approval",
                "dec-pre-qa-independent-anchor",
                "dec-r2-target-and-phase-authority",
                "dec-scenario-condition-separation",
            ],
            "validations": [
                "val-task-0001-qa4", "val-task-0004-qa5",
                "val-task-0005-qa2", "val-task-0006-qa1",
            ],
        }
        keys = {"tasks": "task_id", "experiences": "experience_id", "decisions": "decision_id", "validations": "validation_id"}
        self.assertEqual((5, 4, 4, 4), tuple(len(catalog[name]) for name in expected))
        for name, ids in expected.items():
            self.assertEqual(ids, [record[keys[name]] for record in catalog[name]])

    def test_task_0005_and_mixed_validation_are_exact_and_non_authorizing(self):
        catalog = valid_catalog()
        task = next(item for item in catalog["tasks"] if item["task_id"] == "task-0005")
        self.assertEqual("047e4bc7cc1f3c61d25d93c995c009286154e813", task["accepted_or_approved_commit"])
        self.assertEqual("15dfe1bef7d8caaf07c057e5882cdb3e16c00838", task["source_refs"][0]["blob_oid"])
        self.assertEqual("387698b6c4d9a2fc0274db0a590dbf55e705f532fd9fad1f3705a3aa984542a9", task["source_refs"][0]["sha256"])
        self.assertEqual(["logging_provenance"], task["changed_domains"])
        self.assertEqual([
            "extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py",
            "tests/test_experiment_logger.py",
        ], task["changed_paths"])
        validation = next(item for item in catalog["validations"] if item["validation_id"] == "val-task-0005-qa2")
        self.assertEqual("MIXED_CURRENT_AND_REUSED", validation["execution"])
        self.assertIs(validation["authorizes_reuse"], False)
        self.assertIn("Omniverse NOT_EXECUTED as inapplicable", validation["checks"])

    def test_r2_status_enums_and_r1_labels_rejected(self):
        catalog = catalog_copy()
        self.assertEqual({"VERIFIED"}, {item["status"] for item in catalog["experiences"]})
        self.assertEqual({"ACTIVE"}, {item["status"] for item in catalog["decisions"]})
        for bad in ("CANDIDATE", "UNKNOWN"):
            changed = copy.deepcopy(catalog)
            changed["experiences"][0]["status"] = bad
            with self.assertRaises(memory.MemoryValidationError):
                memory._validate_catalog(changed)
        for bad in ("CURRENT", "RETIRED", "UNKNOWN"):
            changed = copy.deepcopy(catalog)
            changed["decisions"][0]["status"] = bad
            with self.assertRaises(memory.MemoryValidationError):
                memory._validate_catalog(changed)

    def test_unknown_fields_paths_hashes_order_and_dangling_refs_fail_closed(self):
        mutations = []
        changed = catalog_copy(); changed["unexpected"] = True; mutations.append(changed)
        changed = catalog_copy(); changed["tasks"][0]["source_refs"][0]["path"] = "../escape"; mutations.append(changed)
        changed = catalog_copy(); changed["tasks"][0]["source_refs"][0]["sha256"] = "0" * 63; mutations.append(changed)
        changed = catalog_copy(); changed["tasks"].reverse(); mutations.append(changed)
        changed = catalog_copy(); changed["experiences"][0]["validation_ids"] = ["val-missing"]; mutations.append(changed)
        for changed in mutations:
            with self.subTest(change=changed):
                with self.assertRaises(memory.MemoryValidationError):
                    memory._validate_catalog(changed)

    def test_forged_verified_promotion_evidence_fails_closed(self):
        mutators = [
            lambda c: c["experiences"][0]["promotion"].update(authority="AGENT_ASSERTION"),
            lambda c: c["experiences"][0]["promotion"].update(task_id="task-0001"),
            lambda c: c["experiences"][0]["promotion"].update(accepted_commit="0" * 40),
            lambda c: c["experiences"][0]["promotion"].update(qa_validation_ids=["val-task-0001-qa4"]),
            lambda c: c["validations"][3].update(verdict="FAIL"),
            lambda c: c["validations"][3].update(execution="PASS_REUSED"),
        ]
        for mutate in mutators:
            changed = catalog_copy(); mutate(changed)
            with self.assertRaises(memory.MemoryValidationError):
                memory._validate_catalog(changed)

    def test_true_validation_reuse_capability_is_rejected(self):
        changed = catalog_copy()
        changed["validations"][2]["authorizes_reuse"] = True
        with self.assertRaises(memory.MemoryValidationError):
            memory._validate_catalog(changed)


class AuthorityTests(unittest.TestCase):
    def test_all_catalog_records_have_current_authority(self):
        catalog = valid_catalog()
        for collection in ("tasks", "experiences", "decisions", "validations"):
            for record in catalog[collection]:
                with self.subTest(collection=collection, record=record):
                    self.assertTrue(memory.verify_authority(catalog, record, ROOT)["valid"])

    def test_recorded_blob_and_current_hash_mismatch_exclude_result(self):
        catalog = valid_catalog()
        record = copy.deepcopy(catalog["experiences"][3])
        record["source_refs"][0]["blob_oid"] = "0" * 40
        verdict = memory.verify_authority(catalog, record, ROOT)
        self.assertFalse(verdict["valid"])
        self.assertEqual("REQUIRES_REVALIDATION", verdict["status"])
        record = copy.deepcopy(catalog["experiences"][3])
        record["source_refs"][0]["sha256"] = "0" * 64
        verdict = memory.verify_authority(catalog, record, ROOT)
        self.assertFalse(verdict["valid"])

    def test_active_decision_authority_drift_maps_to_requires_review(self):
        catalog = valid_catalog()
        decision = next(item for item in catalog["decisions"]
                        if item["decision_id"] == "dec-scenario-condition-separation")
        decision["source_refs"][0]["sha256"] = "0" * 64
        result = memory.rank_records(catalog, "decision", {
            "decision_ids": ["dec-scenario-condition-separation"],
            "domains": ["scientific_semantics"],
            "components": ["condition"],
        }, ROOT)
        self.assertEqual("NO_USEFUL_MATCH", result["result"])
        self.assertEqual([], result["entries"])
        decision_notices = [notice for notice in result["notices"]
                            if notice.get("record_id") == "dec-scenario-condition-separation"]
        self.assertEqual({"REQUIRES_REVIEW"}, {notice["code"] for notice in decision_notices})
        self.assertNotIn("REQUIRES_REVALIDATION", {notice["code"] for notice in decision_notices})

    def test_missing_and_dirty_authority_are_conservative(self):
        catalog = valid_catalog()
        record = copy.deepcopy(catalog["tasks"][0])
        record["source_refs"][0]["path"] = "docs/tasks/completed/not-present.md"
        verdict = memory.verify_authority(catalog, record, ROOT)
        self.assertFalse(verdict["valid"])
        fake_status = subprocess.CompletedProcess([], 0, " M authority.md\n", "")
        with mock.patch.object(memory, "_git", return_value=fake_status):
            verdict = memory.verify_authority(catalog, catalog["tasks"][0], ROOT)
        self.assertFalse(verdict["valid"])

    def test_non_ancestor_catalog_fails_load(self):
        catalog = catalog_copy()
        catalog["built_against_commit"] = "0" * 40
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(catalog), encoding="utf-8")
            with self.assertRaises(memory.MemoryValidationError):
                memory.load_and_validate(path, ROOT)


class RetrievalTests(unittest.TestCase):
    def test_last_changed_logging_domain_and_path_return_task_0005(self):
        catalog = valid_catalog()
        domain = memory.rank_records(catalog, "task", {"relation": "LAST_CHANGED", "domains": ["logging_provenance"]}, ROOT)
        path = memory.rank_records(catalog, "task", {"relation": "LAST_CHANGED", "paths": ["extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py"]}, ROOT)
        self.assertEqual(["task-0005"], [entry["task_id"] for entry in domain["entries"]])
        self.assertEqual(["task-0005"], [entry["task_id"] for entry in path["entries"]])

    def test_last_changed_no_match_and_incomparable_heads_are_safe(self):
        catalog = valid_catalog()
        no_match = memory.rank_records(catalog, "task", {"relation": "LAST_CHANGED", "domains": ["not-indexed"]}, ROOT)
        self.assertEqual("NO_USEFUL_MATCH", no_match["result"])
        synthetic = copy.deepcopy(catalog)
        synthetic["tasks"][0]["changed_domains"] = ["collision"]
        synthetic["tasks"][1]["changed_domains"] = ["collision"]
        failed = subprocess.CompletedProcess([], 1, "", "incomparable")
        with mock.patch.object(memory, "verify_authority", return_value={"valid": True, "notices": []}), mock.patch.object(memory, "_git", return_value=failed):
            conflict = memory.rank_records(synthetic, "task", {"relation": "LAST_CHANGED", "domains": ["collision"]}, ROOT)
        self.assertEqual("AUTHORITY_CONFLICT", conflict["result"])
        self.assertEqual([], conflict["entries"])

    def test_exact_weight_order_deduplication_and_permutation_independence(self):
        catalog = valid_catalog()
        query = {"domains": ["governance", "governance"], "components": ["pre_qa_gate"]}
        first = memory.rank_records(catalog, "experience", query, ROOT, 5)
        reversed_catalog = copy.deepcopy(catalog); reversed_catalog["experiences"].reverse()
        second = memory.rank_records(reversed_catalog, "experience", query, ROOT, 5)
        self.assertEqual([item["experience_id"] for item in first["entries"]], [item["experience_id"] for item in second["entries"]])
        self.assertEqual(["exp-pre-qa-colocated-digest-bypass"], [item["experience_id"] for item in first["entries"]])

    def test_scenario_condition_exact_query_returns_new_active_decision(self):
        catalog = valid_catalog()
        result = memory.rank_records(catalog, "decision", {
            "decision_ids": ["dec-scenario-condition-separation"],
            "domains": ["scientific_semantics"],
            "components": ["condition"],
        }, ROOT)
        self.assertEqual(["dec-scenario-condition-separation"], [item["decision_id"] for item in result["entries"]])
        self.assertEqual("ACTIVE", result["entries"][0]["status"])

    def test_environment_or_version_alone_does_not_match(self):
        catalog = valid_catalog()
        result = memory.rank_records(catalog, "experience", {
            "environment_tags": ["Windows"],
            "versions": ["llmpda.sim:0.1.0"],
        }, ROOT)
        self.assertEqual("NO_USEFUL_MATCH", result["result"])

    def test_no_match_and_hard_limits(self):
        catalog = valid_catalog()
        self.assertEqual("NO_USEFUL_MATCH", memory.rank_records(catalog, "task", {"domains": ["absent"]}, ROOT)["result"])
        self.assertEqual([], memory.rank_records(catalog, "task", {"domains": ["runtime_qa"]}, ROOT, 0)["entries"])
        with self.assertRaises(memory.MemoryValidationError):
            memory.rank_records(catalog, "task", {"domains": ["runtime_qa"]}, ROOT, 6)


class FailureLookupTests(unittest.TestCase):
    def test_extension_shadowing_exact_lookup_and_environment_mismatch(self):
        catalog = valid_catalog()
        signature = {
            "signature_id": "repository-extension-shadowing",
            "kind": "runtime_provenance",
            "code": "DUPLICATE_EXTENSION_ID_SHADOWED_REPOSITORY_SOURCE",
            "tokens": ["/app/exts/devPaths", "duplicate ID", "repository_extension_selected"],
        }
        result = memory.lookup_failure_signature(catalog, signature, extension_context(), ROOT)
        self.assertEqual(["exp-repository-extension-shadowing"], [item["experience_id"] for item in result["entries"]])
        self.assertIs(result["auto_apply"], False)
        mismatch = extension_context(); mismatch["versions"] = ["kit:different"]
        result = memory.lookup_failure_signature(catalog, signature, mismatch, ROOT)
        self.assertEqual("NO_USEFUL_MATCH", result["result"])
        self.assertTrue(any(item["code"] == "REQUIRES_REVALIDATION" for item in result["notices"]))

    def test_partial_case_fuzzy_and_volatile_signatures_fail(self):
        catalog = valid_catalog()
        exact_context = extension_context()
        self.assertEqual("NO_USEFUL_MATCH", memory.lookup_failure_signature(catalog, "repository-extension", exact_context, ROOT)["result"])
        wrong_case = {"signature_id": "repository-extension-shadowing", "kind": "Runtime_Provenance", "code": "DUPLICATE_EXTENSION_ID_SHADOWED_REPOSITORY_SOURCE", "tokens": ["/app/exts/devPaths", "duplicate ID", "repository_extension_selected"]}
        self.assertEqual("NO_USEFUL_MATCH", memory.lookup_failure_signature(catalog, wrong_case, exact_context, ROOT)["result"])
        partial = {"signature_id": "repository-extension-shadowing", "kind": "runtime_provenance", "code": "DUPLICATE_EXTENSION_ID_SHADOWED_REPOSITORY_SOURCE", "tokens": ["duplicate ID"]}
        self.assertEqual("NO_USEFUL_MATCH", memory.lookup_failure_signature(catalog, partial, exact_context, ROOT)["result"])
        volatile = {"signature_id": "repository-extension-shadowing", "kind": "runtime_provenance", "code": "DUPLICATE_EXTENSION_ID_SHADOWED_REPOSITORY_SOURCE", "tokens": ["pid=123"]}
        with self.assertRaises(memory.MemoryValidationError):
            memory.lookup_failure_signature(catalog, volatile, exact_context, ROOT)

    def test_source_drift_excludes_exact_signature(self):
        catalog = valid_catalog()
        with mock.patch.object(memory, "verify_authority", return_value={"valid": False, "notices": [{"code": "REQUIRES_REVALIDATION", "detail": "drift"}]}):
            result = memory.lookup_failure_signature(catalog, "repository-extension-shadowing", extension_context(), ROOT)
        self.assertEqual("NO_USEFUL_MATCH", result["result"])
        self.assertEqual("REQUIRES_REVALIDATION", result["notices"][0]["code"])


class AuthorityBoundaryTests(unittest.TestCase):
    def test_memory_cannot_grant_governance_authority(self):
        catalog = valid_catalog()
        flags = {
            "may_classify_task", "may_activate_class_a", "may_approve_implementation",
            "may_approve_qa", "may_authorize_pass_reused", "may_mutate_requirements",
            "may_override_repository_authority",
        }
        self.assertEqual({False}, {catalog[key] for key in flags})
        self.assertEqual({
            "load_and_validate", "verify_authority", "rank_records",
            "lookup_failure_signature", "make_role_packet", "resolve_task_manifest",
        }, set(memory.__all__))
        self.assertFalse(any(word in memory.__all__ for word in ("write", "promote", "approve", "reuse", "apply")))
        malicious = {"domains": ["governance"], "may_approve_qa": True}
        with self.assertRaises(memory.MemoryValidationError):
            memory.rank_records(catalog, "decision", malicious, ROOT)
        for validation in catalog["validations"]:
            self.assertIs(validation["authorizes_reuse"], False)

    def test_any_true_catalog_authority_flag_is_invalid(self):
        for flag in memory.AUTHORITY_FLAGS:
            changed = catalog_copy(); changed[flag] = True
            with self.subTest(flag=flag):
                with self.assertRaises(memory.MemoryValidationError):
                    memory._validate_catalog(changed)


class TaskManifestResolverTests(unittest.TestCase):
    def _write_manifest(self, root, lifecycle, name):
        path = root / "docs" / "tasks" / lifecycle / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {name}\n", encoding="utf-8")
        return path

    def test_resolves_active_and_completed_without_state_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            active = self._write_manifest(root, "active", "TASK-0101-active.md")
            completed = self._write_manifest(root, "completed", "TASK-0102-completed.md")
            self.assertEqual(active.resolve(), memory.resolve_task_manifest(root, "TASK-0101"))
            self.assertEqual(completed.resolve(), memory.resolve_task_manifest(root, "TASK-0102"))

            moved = root / "docs" / "tasks" / "completed" / active.name
            active.replace(moved)
            self.assertEqual(moved.resolve(), memory.resolve_task_manifest(root, "TASK-0101"))

    def test_duplicate_and_missing_task_ids_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._write_manifest(root, "active", "TASK-0101-first.md")
            self._write_manifest(root, "completed", "TASK-0101-second.md")
            self._write_manifest(root, "active", "TASK-0102-neighbor.md")
            with self.assertRaises(memory.MemoryValidationError):
                memory.resolve_task_manifest(root, "TASK-0101")
            with self.assertRaises(memory.MemoryValidationError):
                memory.resolve_task_manifest(root, "TASK-010")
            with self.assertRaises(memory.MemoryValidationError):
                memory.resolve_task_manifest(root, "task-0102")
            with self.assertRaises(memory.MemoryValidationError):
                memory.resolve_task_manifest(root, "TASK-0103")

    def test_packet_context_uses_identity_resolution(self):
        task_id = "TASK-0009"
        manifest = memory.resolve_task_manifest(ROOT, task_id)
        context = {
            "current_task": {
                "task_id": task_id,
                "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
            },
            "requirement_refs": ["AC-3", "AC-1"],
            "domains": ["governance"],
        }
        packet = memory.make_role_packet(valid_catalog(), "IMPLEMENTATION", context, ROOT)
        self.assertEqual(task_id, packet["current_task"]["task_id"])
        self.assertEqual(manifest.relative_to(ROOT).as_posix(), packet["current_task"]["manifest_path"])


class PacketTests(unittest.TestCase):
    def _context(self):
        task_id = "TASK-0009"
        manifest = memory.resolve_task_manifest(ROOT, task_id)
        return {
            "current_task": {
                "task_id": task_id,
                "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
            },
            "requirement_refs": ["AC-11", "AC-7", "AC-7"],
            "domains": ["governance"],
            "components": ["pre_qa_gate"],
        }

    def test_default_and_hard_maximum_bounds_are_enforced(self):
        catalog = valid_catalog()
        packet = memory.make_role_packet(catalog, "IMPLEMENTATION", self._context(), ROOT)
        self.assertEqual({
            "experience_limit": 3, "decision_limit": 3,
            "task_limit": 3, "validation_limit": 3,
        }, packet["limits"])
        self.assertLessEqual(len(packet["experiences"]), 3)
        self.assertLessEqual(len(packet["decisions"]), 3)
        self.assertLessEqual(len(packet["tasks"]), 3)
        self.assertLessEqual(len(packet["validations"]), 3)
        packet = memory.make_role_packet(catalog, "QA", self._context(), ROOT, 5, 5, 5, 5)
        for key in ("experiences", "decisions", "tasks", "validations"):
            self.assertLessEqual(len(packet[key]), 5)
        for position in range(4):
            limits = [3, 3, 3, 3]; limits[position] = 6
            with self.subTest(position=position):
                with self.assertRaises(memory.MemoryValidationError):
                    memory.make_role_packet(catalog, "QA", self._context(), ROOT, *limits)

    def test_packet_is_deterministic_bounded_and_authority_neutral(self):
        catalog = valid_catalog()
        first = memory.make_role_packet(catalog, "RESEARCH", self._context(), ROOT)
        second = memory.make_role_packet(catalog, "RESEARCH", self._context(), ROOT)
        self.assertEqual(memory._canonical(first), memory._canonical(second))
        self.assertEqual(["AC-11", "AC-7"], first["current_task"]["requirement_refs"])
        for flag in memory.AUTHORITY_FLAGS:
            self.assertIs(first[flag], False)
        serialized = memory._canonical(first)
        self.assertNotIn("wrapper_evidence.json\":{", serialized)

    def test_current_task_hash_and_roles_fail_closed(self):
        catalog = valid_catalog()
        context = self._context(); context["current_task"]["manifest_sha256"] = "0" * 64
        with self.assertRaises(memory.MemoryValidationError):
            memory.make_role_packet(catalog, "QA", context, ROOT)
        with self.assertRaises(memory.MemoryValidationError):
            memory.make_role_packet(catalog, "ORCHESTRATOR", self._context(), ROOT)


class CliTests(unittest.TestCase):
    def test_validate_cli_emits_canonical_json_and_success(self):
        result = subprocess.run([
            sys.executable, str(MODULE_PATH), "validate", "--catalog", str(CATALOG_PATH), "--root", str(ROOT)
        ], text=True, encoding="utf-8", stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        self.assertEqual(0, result.returncode, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual("VALID", payload["result"])
        self.assertEqual(memory._canonical(payload) + "\n", result.stdout)

    def test_invalid_cli_is_nonzero_and_never_emits_true_authority(self):
        result = subprocess.run([
            sys.executable, str(MODULE_PATH), "query", "--catalog", str(CATALOG_PATH),
            "--query", str(CATALOG_PATH), "--kind", "task", "--root", str(ROOT)
        ], text=True, encoding="utf-8", stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        self.assertNotEqual(0, result.returncode)
        payload = json.loads(result.stdout)
        self.assertEqual("INVALID", payload["result"])
        for flag in memory.AUTHORITY_FLAGS:
            self.assertIs(payload[flag], False)


if __name__ == "__main__":
    unittest.main()
