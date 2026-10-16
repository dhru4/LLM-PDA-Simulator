"""Correct only new QA expression; preserve used helper and failed attempt."""
from pathlib import Path
import ast,difflib,json,hashlib
HERE=Path(__file__).resolve().parent
old=(HERE/'desktop_smoke_probe.py').read_text()
new=old.replace("\n+           'layer_specs':","\n            'layer_specs':")
assert new!=old and old.count("\n+           'layer_specs':")==1
tree=ast.parse(new)
assert not any(isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.UAdd) and isinstance(n.operand,ast.Constant) and isinstance(n.operand.value,str) for n in ast.walk(tree))
(HERE/'desktop_smoke_probe_r2.py').write_text(new)
wrapper=(HERE/'run_desktop_smoke.py').read_text().replace("HERE/'desktop_smoke_probe.py'","HERE/'desktop_smoke_probe_r2.py'")
ast.parse(wrapper);(HERE/'run_desktop_smoke_r2.py').write_text(wrapper)
(HERE/'collector_expression_correction.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved/desktop_smoke_probe.py',tofile='desktop_smoke_probe_r2.py')))
(HERE/'collector_expression_correction.json').write_text(json.dumps({'classification':'TEST_ERROR','old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_sha256':hashlib.sha256(new.encode()).hexdigest(),'delta':'Remove one stray unary plus before string dictionary key. No assertions, candidate, controls, bounds or source change.','static_checks':['AST syntax','No unary-plus string constants'],'runtime_rerun':'NOT_EXECUTED_PENDING_OWNED_ABSENCE','project_repair_cost':0},indent=2))
