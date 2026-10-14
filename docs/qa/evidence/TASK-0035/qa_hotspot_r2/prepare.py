import hashlib,json
from pathlib import Path
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent
old=ROOT/'docs/qa/evidence/TASK-0034/qa_cycle_1'
s=(old/'offline.py').read_text(encoding='utf8')
changes={
'TASK-0034':'TASK-0035',
'TASK-0035-xr-task-08-dynamic-lan.md':'TASK-0035-xr-task-08-quest-reachability.md',
'task34-xr8-lan-preqa-anchor.json':'task35-xr8-hotspot-preqa-anchor.json',
'bd5ff79f7ba66072f4b176efcaf6bc39a7d916bd69a33769a232d7b66dc0eef4':'fc077647bd4fa3dbc7cfbf79756350541e07679a761e0427e6ec1eba1406158a',
'task34-preservation-baseline.json':'task35-hotspot-preservation-baseline.json',
'94dc1daaa626dd19776d12293390676cdddff6d4864eec26bfd54f651c21744e':'d772bef9f23dfe684f0e341be6ea65cd1f5d1c90e94171067b982ef27844873f',
"('tools/xr_demo_launcher.py','tools/xr_demo_kit_bootstrap.py')":"('tools/xr_demo_lan.py','tests/test_xr_demo_lan.py','tools/xr_demo_kit_bootstrap.py')",
'implementation/source-receipt.json':'implementation/hotspot_r2/source-receipt.json',
'b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63':'9b8cf26b287e54d1d48432f46c0934f0587fe369f51f5a64236e8be810b7685b',
'12938332':'12948342',
"from tools import xr_demo_lan as lan\nsnapshot=lan.native_snapshot();selected=lan.select_lan(snapshot)":"from tools import xr_demo_lan as lan,xr_demo_hotspot as hotspot,xr_demo_runtime as runtime\nsnapshot=hotspot.snapshot(dll_scope=runtime.child_dll_scope,sanitize=runtime.sanitized_environment);native=lan.native_snapshot();selected=hotspot.select_hotspot(snapshot,native)\nassert snapshot['standard_token'] and selected['standard_token']\nassert any(r['if_type']==6 and r['oper']==1 for r in native)\n(OUT/'native_snapshot.json').write_text(json.dumps(native,indent=2)+'\\n',encoding='utf8')",
}
for a,b in changes.items():
    assert a in s,a;s=s.replace(a,b)
compile(s,'offline.py','exec');(OUT/'offline.py').write_text(s,encoding='utf8')
for name in ('native_helpers.py','native_one.py','harness_contract_audit.py'):
    source=old/'resume_2'/name;content=source.read_text(encoding='utf8')
    (OUT/(name+'.qualified-prior.sha256')).write_text(hashlib.sha256(source.read_bytes()).hexdigest()+'\n',encoding='utf8')
    (OUT/name).write_text(content,encoding='utf8')
h=(OUT/'native_helpers.py').read_text(encoding='utf8').replace('b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63',changes['b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63'])
(OUT/'native_helpers.py').write_text(h,encoding='utf8')
