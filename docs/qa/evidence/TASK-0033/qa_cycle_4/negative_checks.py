import hashlib,json,os,shutil,socket,subprocess,sys,time
import psutil
import native_checks as qa
def run_case(label):
    expected={'missing':'profile','occupied':'ports','cancel':'cancelled','early_exit':'child_exit'}[label]
    assert not (qa.RUNS/'launcher.lease.json').exists() and not qa.listeners()
    logs={p:p.stat().st_mtime_ns for p in qa.LOGS.rglob('*.log')}
    scene=hashlib.sha256((qa.ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
    sentinel=subprocess.Popen([sys.executable,'-c','import sys;sys.stdin.buffer.read()'],stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    occupied=None
    if label=='occupied':
        occupied=socket.socket(); occupied.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1); occupied.bind(('0.0.0.0',19444)); occupied.listen(1)
    proc,receipt=qa.spawn('negative_'+label,profile=qa.PRIVATE/'qa4-intentionally-missing-profile.json' if label=='missing' else None,timer=5 if label=='cancel' else 180)
    record=dict(case=label,expected_error=expected,started_at=time.time(),exe_sha256=qa.EXPECTED,sentinel_pid=sentinel.pid,scene_sha256_before=scene)
    error=None;kit=None;marker=False;run=None
    try:
        deadline=time.time()+105
        while time.time()<deadline:
            current=qa.events(receipt);run=qa.private_run();qa.copy_live(run,'negative_'+label)
            children=[e['facts']['pid'] for e in current if e['state']=='kit_started']
            if children: kit=children[-1]
            if label=='early_exit' and kit is not None and not marker:
                assert run is not None
                with (run/'stop.json').open('x',encoding='utf8') as stream: json.dump(dict(run_id=run.name,pid=kit),stream)
                marker=True;record['trigger']='fixed exact owned stop marker immediately after kit_started, before readiness'
            if any(e['state']=='error' for e in current):
                actual=next(e['facts']['code'] for e in current if e['state']=='error')
                assert actual==expected,(expected,actual,current)
                record.update(actual_error=actual,events=current,seconds_to_error=time.time()-record['started_at'])
                assert not any(e['state']=='waiting' for e in current),'negative case served participant URL'
                if label!='early_exit':assert not children,'negative prerequisite/cancel spawned Kit'
                record['screenshots']=qa.screenshot(qa.family(proc),'negative_'+label+'_error')
                break
            assert proc.poll() is None,'GUI disappeared before error'
            time.sleep(.1)
        else:raise AssertionError('finite expected error timeout')
        assert sentinel.poll() is None
        assert not (qa.RUNS/'launcher.lease.json').exists()
        if run is not None:assert not run.exists()
        assert kit is None or not psutil.pid_exists(kit),'owned early-exit Kit remains'
        if occupied is not None:
            record['occupied_sentinel_socket_preserved']=occupied.fileno()!=-1
            assert record['occupied_sentinel_socket_preserved']
            occupied.close();occupied=None
        assert not qa.listeners(),'listener retained'
        qa.close_gui(proc);proc.wait(timeout=8);assert proc.returncode==0
        record.update(launcher_exit_code=0,owned_cleanup=True,sentinel_alive=True,kit_pid=kit,human_dialog_actions=0)
    except Exception as exc:
        error=str(exc);record['failure']=error;qa.copy_live(run or qa.private_run(),'negative_'+label)
        if proc.poll() is None:
            try:qa.close_gui(proc)
            except Exception:pass
        until=time.time()+50
        while proc.poll() is None and time.time()<until:
            qa.copy_live(run or qa.private_run(),'negative_'+label);time.sleep(.2)
        record.update(launcher_alive_at_end=proc.poll() is None,kit_alive_at_end=psutil.pid_exists(kit) if kit else False)
    finally:
        if receipt.exists():shutil.copyfile(receipt,qa.OUT/('negative_'+label+'_gui.json'))
        record['raw_logs']=[]
        for path in qa.LOGS.rglob('*.log'):
            if path not in logs or path.stat().st_mtime_ns!=logs[path]:
                dest=qa.OUT/('negative_'+label+'_'+path.name);shutil.copyfile(path,dest);record['raw_logs'].append(str(dest))
                if path.name.startswith('kit_'):
                    text=dest.read_text(encoding='utf8',errors='replace')
                    record['shutdown_cancelled']='Shutdown cancellation was requested' in text or 'Shutdown attempt was cancelled' in text
                    if record['shutdown_cancelled']:error=error or 'early-exit shutdown cancellation';record['failure']=error
        record['scene_sha256_after']=hashlib.sha256((qa.ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
        if record['scene_sha256_after']!=scene:error=error or 'saved scene changed';record['failure']=error
        if occupied is not None:occupied.close()
        record['sentinel_alive_final']=sentinel.poll() is None
        sentinel.stdin.close();sentinel.wait(timeout=5)
        record['passed']=error is None
        (qa.OUT/('negative_'+label+'_result.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
        print(json.dumps({k:record.get(k) for k in ('case','passed','failure','actual_error','seconds_to_error','owned_cleanup','shutdown_cancelled')}),flush=True)
    return error is None
if __name__=='__main__':
    for case in sys.argv[1:]:
        if not run_case(case):sys.exit(1)
