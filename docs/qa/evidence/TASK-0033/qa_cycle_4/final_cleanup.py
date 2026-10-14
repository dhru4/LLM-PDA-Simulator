import hashlib,json,shutil,sys,time
import psutil
import native_checks as qa

kit=30764
run=qa.RUNS/'9ee3d375b5fd55bb553839d275cff8c8'
record={'owner_excluded_case':'early owned scene-loading stop','owned_kit_pid':kit,'run_id':run.name}
assert psutil.pid_exists(kit) and qa.private_run()==run
lease_before=(qa.RUNS/'launcher.lease.json').read_bytes()
record['kit_identity']={'exe':psutil.Process(kit).exe(),'created':psutil.Process(kit).create_time()}
record['windows_before']=[{'pid':p,'title':t} for _,p,t in qa.windows({kit})]
proc,receipt=qa.spawn('retained_second',timer=90)
until=time.time()+60
while time.time()<until:
    ev=qa.events(receipt)
    if any(e['state']=='error' for e in ev):break
    time.sleep(.1)
assert ev[-1]['facts']['code']=='busy',ev
assert not any(e['state']=='kit_started' for e in ev)
assert (qa.RUNS/'launcher.lease.json').read_bytes()==lease_before and psutil.pid_exists(kit)
record['second_instance']={'error':'busy','did_not_spawn_or_adopt':True,'original_lease_unchanged':True,'original_owned_pid_alive':True}
shutil.copyfile(receipt,qa.OUT/'retained_second_gui.json')
qa.close_gui(proc);proc.wait(timeout=8);assert proc.returncode==0
record['second_launcher_exit']=proc.returncode
# Ordinary native window close, only the exact retained owned Kit. A dirty-stage
# dialog is handled separately after visual inspection; this call does not save.
windows=[w for w in qa.windows({kit}) if w[2]=='LLM-PDA Simulator XR 0.1.1'];assert len(windows)==1,windows
hwnd=windows[0][0]
qa.USER32.PostMessageW(hwnd,0x10,0,0)
time.sleep(2)
record['windows_after_native_close']=[{'pid':p,'title':t} for _,p,t in qa.windows({kit})]
record['kit_alive_after_native_close']=psutil.pid_exists(kit)
record['screenshots']=qa.screenshot({kit},'retained_native_close')
(qa.OUT/'retained_cleanup_initial.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record),flush=True)
