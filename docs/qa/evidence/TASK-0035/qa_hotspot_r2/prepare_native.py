from pathlib import Path
OUT=Path(__file__).resolve().parent
p=OUT/'native_one.py';s=p.read_text(encoding='utf8')
old="from tools import xr_demo_lan as lan\nselected=lan.select_lan(lan.native_snapshot())\nassert selected['if_type']==71 and selected['name']=='Wi-Fi',selected"
new="from tools import xr_demo_lan as lan,xr_demo_hotspot as hotspot,xr_demo_runtime as runtime\nfacts=hotspot.snapshot(dll_scope=runtime.child_dll_scope,sanitize=runtime.sanitized_environment)\nnative_rows=lan.native_snapshot();selected=hotspot.select_hotspot(facts,native_rows)\nassert facts['standard_token'] and selected['standard_token'] and facts['tethering_state']=='On'\nassert any(r['if_type']==6 and r['oper']==1 for r in native_rows)\n(qa.OUT/'hotspot_prelaunch_snapshot.json').write_text(json.dumps({'facts':facts,'native':native_rows,'selected':selected},indent=2)+'\\n',encoding='utf8')"
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace("profile['schema']=='llmpda_xr_demo_launcher_v2'","profile['schema']=='llmpda_xr_demo_launcher_v2' and profile['network_mode']=='windows_mobile_hotspot'")
s=s.replace("'one fresh installed GUI on physical Wi-Fi'","'fresh installed normal-token GUI on Windows Mobile Hotspot with Ethernet attached'")
s=s.replace("    assert ready[-1]['facts']['url']==origin+'/participant/enroll'","    assert ready[-1]['facts']['url']==origin+'/participant/enroll'\n    selection=next(e['facts'] for e in ev if e['facts'].get('network_mode')=='windows_mobile_hotspot')\n    assert selection['selected_ip']==ip and selection['selected_prefix']==selected['prefix']\n    record['packaged_hotspot_selection']=selection")
s=s.replace("'docs/qa/evidence/TASK-0034'","'docs/qa/evidence/TASK-0035'")
s=s.replace("'wifi", "'hotspot")
s=s.replace("'expires_at':ready", "'expires_at':ready")
compile(s,str(p),'exec');p.write_text(s,encoding='utf8')
# The original public request function is unchanged from the qualified source.
a=OUT/'harness_contract_audit.py';h=a.read_text(encoding='utf8')
h=h.replace("prior=OUT.parent/'resume_1'","prior=Path.cwd()/'docs/qa/evidence/TASK-0034/qa_cycle_1/resume_1'")
h=h.replace("TASK-0034/implementation/source-receipt.json","TASK-0035/implementation/hotspot_r2/source-receipt.json")
compile(h,str(a),'exec');a.write_text(h,encoding='utf8')
