"""Orchestration-only suffix selection; no acceptance statement is modified."""
import ast
from pathlib import Path

source_path = Path(__file__).with_name("task_0013_kit_probe.py")
tree = ast.parse(source_path.read_text(encoding="utf-8"), filename=str(source_path))
function = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "tier3")
block = next(n for n in function.body if isinstance(n, ast.Try))
prepare_index = next(i for i, n in enumerate(block.body)
                     if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                     and len(n.value.args) > 1 and isinstance(n.value.args[1], ast.Constant)
                     and n.value.args[1].value == "optional_loss_prepare")
start_index = max(i for i, n in enumerate(block.body[:prepare_index])
                  if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "manager"
                                                      for t in n.targets)
                  and isinstance(n.value, ast.Await))
block.body = block.body[start_index:]
exec(compile(ast.fix_missing_locations(tree), str(source_path), "exec"), globals())
