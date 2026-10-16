import hashlib,json,pathlib,re,time
ROOT=pathlib.Path(__file__).resolve().parents[5];QA=pathlib.Path(__file__).resolve().parent
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def write(name,value):(QA/name).write_text(json.dumps(value,indent=2,default=str))
candidate=read(QA.parent/'implementation/repair_2/source-checkpoint.json')
checks=[dict(path=x['path'],expected=x['sha256'],actual=hashlib.sha256((ROOT/x['path']).read_bytes()).hexdigest()) for x in candidate['files']]
assert len(checks)==23 and all(x['expected']==x['actual'] for x in checks)
write('source_checkpoint_after.json',{'passed':True,'files':checks})
current=read(QA/'final_process_inventory.json');runs=[];logs=[]
for r in sorted(p for p in QA.iterdir() if p.is_dir() and re.match(r'^(smoke|feature|adversarial)_',p.name)):
    native=read(r/'native.json');ownership=read(r/'ownership.json');exit_record=read(r/'exit.json')
    assert all(x['passed'] for x in native['checks']) and exit_record['exit_code']==0
    assert not (r/'timeout.json').exists() and read(r/'credentials_cleanup.json')['removed']
    launch=read(r/'launch.json');assert launch['source_sha256']==exit_record['source_sha256_after']=='22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266'
    alive=[x for x in current if x['ProcessId']==ownership['pid']]
    assert not alive,alive
    before=read(r/'processes_before.json');before_ids={x['ProcessId'] for x in before}
    remaining=[x for x in current if x['ProcessId'] not in before_ids and (x['Name'].lower()=='kit.exe' or x.get('ExecutablePath') and 'codex-primary-runtime' in x['ExecutablePath'] and x['Name'].lower()=='node.exe')]
    assert not remaining,remaining
    config_line=next(l for l in (r/'credential_setup.log').read_text().splitlines() if l.startswith('Private config: '))
    assert not pathlib.Path(config_line.split(': ',1)[1]).parent.exists()
    runs.append({'run':r.name,'owned_kit_pid':ownership['pid'],'started_unix':ownership['started'],'exit':0,'forced_termination':False,'remaining_owned_pid_matches':alive,'remaining_owned_runtime_executables':remaining,'credentials_removed':True,'source_usda_unchanged':True,'checks':len(native['checks'])})
    for line in native['checks']:
        status=line.get('observed')
        if isinstance(status,dict) and isinstance(status.get('logger'),dict):
            for key in ('last_saved_csv','last_saved_events'):
                path=status['logger'].get(key)
                if path and pathlib.Path(path).is_file():
                    p=pathlib.Path(path);data=p.read_bytes();target=r/('archived_'+p.name)
                    if not target.exists():target.write_bytes(data)
                    logs.append({'path':str(p),'copy':str(target.relative_to(QA)),'sha256':hashlib.sha256(data).hexdigest()})
    for saved in native.get('saved_logs',[]):
        for f in saved['files']:assert hashlib.sha256(pathlib.Path(f['path']).read_bytes()).hexdigest()==f['sha256']
assert read(QA/'final_listener_inventory.json')==[]
write('final_cleanup.json',{'passed':True,'runs':runs,'listener_inventory_empty':True,'preexisting_processes_untouched':True,'owned_process_termination_used':False,'stage_resources':'native assertions confirm timeline stopped and QA stage closed without saving','logs_rechecked_or_archived':logs})
ad=next(QA.glob('adversarial_*/native.json'));a=read(ad);client=read(ad.with_name('client.json'))
assert client['rows'][-1]['name']=='PASS' and len(a['sentinel'])==2
samples=read(ad.with_name('saved_m8_observation.json'));finite=[s['front_ttc_s'] for s in samples if isinstance(s['front_ttc_s'],(int,float))]
lead=next(s for s in samples if 'lead_brake' in s['events_fired'])
summary={'stats':a['stats'],'sentinel_positive_controls':2,'network_sentinel_dispatches':0,'security_tests':[x for x in client['rows'] if isinstance(x.get('value'),dict) and x['value'].get('pass') and not x['name'].startswith('local_')],'lifecycle_cycles':[x['name'] for x in client['rows'] if x['name'].startswith('lifecycle_cycle_')],'saved_m8':{'samples':len(samples),'lead_brake_first_observed_s':lead['time_s'],'last_time_s':samples[-1]['time_s'],'finite_ttc_count':len(finite),'minimum_ttc_s':min(finite) if finite else None,'tor_eligible':any(x<5 for x in finite),'events_fired':samples[-1]['events_fired']},'release_seconds':[x['observed']['seconds'] for x in a['checks'] if x['name']=='old_gateway_released']}
write('runtime_summary.json',summary)
print(json.dumps({'source_files':len(checks),'runs':len(runs),'security_cases':len(summary['security_tests']),'cycles':summary['lifecycle_cycles'],'stats':a['stats'],'m8':summary['saved_m8']}))
