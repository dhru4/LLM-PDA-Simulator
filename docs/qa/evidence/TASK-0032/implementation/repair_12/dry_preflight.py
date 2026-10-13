"""Read-only ACL/schema preflight. No credentials, config file or native process."""
import ast
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import control_supervisor as helper
sys.path.insert(0,str(helper.ROOT))
from tools import serve_xr_participant as host

helper.preservation()
assert not helper.OWN_PRIVATE.exists() and not helper.RUN.exists()
helper.check_acl(helper.PRIVATE)
tree=ast.parse((HERE/'control_supervisor.py').read_text(encoding='utf-8'))
function=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='create_config')
first=next(i for i,node in enumerate(function.body) if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='fixture')
last=next(i for i,node in enumerate(function.body) if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='interface')
code=compile(ast.Module(body=function.body[first:last+1],type_ignores=[]),'exact_config_construction_ast','exec')
values=dict(ROOT=helper.ROOT,PRIVATE=helper.PRIVATE,OWN_PRIVATE=helper.OWN_PRIVATE,sha=helper.sha,json=json,time=time,
            secrets=SimpleNamespace(token_urlsafe=lambda _: 'p'*43))
exec(code,values)
interface=values['interface'];control=values['control']
with patch.object(host,'private_json',side_effect=[interface,control]):
    validated_interface,validated_control=host.load_config('synthetic-no-file')
assert validated_control['permissions']==['status','catalog']
from llmpda_xr_gateway.session import Sessions
session=Sessions('p'*43,control['client_id'],control['permissions'],protocol_version=4)
assert session.permissions==frozenset(('status','catalog'))
assert not helper.OWN_PRIVATE.exists() and not helper.RUN.exists()
helper.preservation()
receipt=dict(parent_private_acl_valid=True,acl_changed=False,exact_config_construction_used=True,
    synthetic_nonsecret_placeholder_only=True,interface_v4_schema_passed=True,session_readonly_permissions_passed=True,
    catalog_entries=len(control['catalog']),new_private_files=0,credential_generation=False,native_launches=0,source51_unchanged=True)
with (HERE/'dry-preflight-result.json').open('x',encoding='utf-8') as stream:json.dump(receipt,stream,indent=2)
print(json.dumps(receipt))
