"""QA-only regression executing the exact optional-loss probe AST offline."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest


class OptionalLossStringStateTests(unittest.TestCase):
    def evaluate(self, state="AUTOMATED_DRIVING", playing=True, active=True, losses=1):
        path = Path(__file__).with_name("task_0013_kit_probe.py")
        tree = ast.parse(path.read_text(encoding="utf-8"))
        function = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "tier3")
        nodes = [n for n in ast.walk(function) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "optional_ok" for t in n.targets)]
        calls = [n for n in ast.walk(function) if isinstance(n, ast.Expr)
                 and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)
                 and n.value.func.id == "check" and len(n.value.args) > 1
                 and isinstance(n.value.args[1], ast.Constant)
                 and n.value.args[1].value == "optional_loss_continue_degraded"]
        self.assertEqual(len(nodes), 1)
        self.assertEqual(len(calls), 1)
        captured = []
        namespace = {
            "manager": SimpleNamespace(logger=SimpleNamespace(active=active),
                                       trial_state=SimpleNamespace(state=state)),
            "timeline": SimpleNamespace(is_playing=lambda: playing),
            "optional_events": ["device_loss"] * losses,
            "evidence": {},
            "check": lambda *args: captured.append(args),
        }
        module = ast.fix_missing_locations(ast.Module(body=nodes + calls, type_ignores=[]))
        exec(compile(module, str(path), "exec"), namespace)
        self.assertEqual(captured[0][4]["state"], state)
        return namespace["optional_ok"]

    def test_canonical_string_active_state_and_evidence(self):
        self.assertTrue(self.evaluate())
        self.assertTrue(self.evaluate(state="MANUAL_DRIVING"))

    def test_abort_inactive_or_wrong_loss_count_remains_rejected(self):
        for kwargs in ({"state": "ABORTED"}, {"playing": False}, {"active": False},
                       {"losses": 0}, {"losses": 2}):
            with self.subTest(kwargs=kwargs):
                self.assertFalse(self.evaluate(**kwargs))


if __name__ == "__main__":
    unittest.main(verbosity=2)
