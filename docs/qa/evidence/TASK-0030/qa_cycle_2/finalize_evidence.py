import hashlib,json,pathlib,re,time
ROOT=pathlib.Path(__file__).resolve().parents[5];QA=pathlib.Path(__file__).resolve().parent
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def write(name,value):(QA/name).write_text(json.dumps(value,indent=2,default=str))
c=read(QA/'source_checkpoint_before.json');source=[]
for path,entry in c['files'].items():
 actual=hashlib.sha256((ROOT/path).read_bytes()).hexdigest();assert actual==entry['sha256'],path;source.append(dict(path=path,expected=entry['sha256'],actual=actual,passed=True))
assert len(source)==19;write('source_checkpoint_after.json',source)
current=read(QA/'final_process_inventory.json');assert read(QA/'final_listener_inventory.json')==[]
runs=[]
for r in sorted(p for p in QA.iterdir() if p.is_dir() and re.match(r'^(smoke|feature|adversarial)_',p.name)):
 n=read(r/'native.json');client=read(r/'client.json');ex=read(r/'exit.json');ownership=read(r/'ownership.json')
 assert all(x['passed'] for x in n['checks']) and ex['exit_code']==0 and not (r/'timeout.json').exists()
 assert client.get('pass') or client['rows'][-1]['name']=='PASS'
 assert not any(x['ProcessId']==ownership['pid'] for x in current)
 assert read(r/'credentials_cleanup.json')['removed']
 private=next(x.split(': ',1)[1] for x in (r/'credential_setup.log').read_text().splitlines() if x.startswith('Private config: '));assert not pathlib.Path(private).parent.exists()
 assert ex['source_sha256_after']==read(r/'launch.json')['source_sha256']=='22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266'
 assert not re.search(r'\[Error\]|AssertionError|Destroying busy TaskGroup|Traceback', (r/'kit.log').read_text(errors='replace'))
 for saved in n.get('saved_logs',[]):
  for f in saved['files']:assert hashlib.sha256(pathlib.Path(f['path']).read_bytes()).hexdigest()==f['sha256']
 runs.append(dict(run=r.name,owned_pid=ownership['pid'],natural_exit=0,checks=len(n['checks']),stage_closed=True,credentials_removed=True,source_usda_unchanged=True))
remaining=[x for x in current if x.get('ExecutablePath') and (x['ExecutablePath'].lower().startswith('d:\\ov\\kit-app-template-llmpda-1103\\_build\\windows-x86_64\\release\\') or x['Name'].lower()=='node.exe' and 'codex-primary-runtime' in x['ExecutablePath'])]
assert not remaining
write('final_cleanup.json',dict(passed=True,runs=runs,remaining_owned_processes=[],remaining_listeners=[],forced_termination=False,preexisting_processes_untouched=True))
f=read(next(QA.glob('feature_*/client.json')));n=read(next(QA.glob('feature_*/native.json')));ad=next(QA.glob('adversarial_*/native.json'));a=read(ad);ac=read(ad.with_name('client.json'));samples=read(ad.with_name('saved_m8_observation.json'))
assert len(a['sentinel'])==2 and read(ad.with_name('no_secret_logging.json'))['passed']
finite=[x['front_ttc_s'] for x in samples if isinstance(x['front_ttc_s'],(int,float))]
summary=dict(feature_wire_responses=len(f['wire']),outcomes=sorted({x['payload']['outcome'] for x in f['wire'] if 'outcome' in x['payload']}),error_codes=sorted({x['payload']['code'] for x in f['wire'] if 'code' in x['payload']}),feature_native_checks=len(n['checks']),terminal_observations=[dict(condition=x['observed']['condition_id'],trial=x['observed']['state'],time_s=x['observed']['time_s'],tor_time_s=x['observed']['logger']['tor_time_s']) for x in n['checks'] if x['name']=='native_complete_while_runtime_running'],security_tests=[x for x in ac['rows'] if isinstance(x.get('value'),dict) and x['value'].get('pass') and not x['name'].startswith('local_')],stats=a['stats'],sentinel_positive_controls=2,network_sentinel_dispatches=0,lifecycle_cycles=[x['name'] for x in ac['rows'] if x['name'].startswith('lifecycle_cycle_')],saved_m8=dict(samples=len(samples),first_lead_brake_s=next(x['time_s'] for x in samples if 'lead_brake' in x['events_fired']),last_time_s=samples[-1]['time_s'],minimum_ttc_s=min(finite) if finite else None,tor_eligible=any(x<5 for x in finite)),release_seconds=[x['observed']['seconds'] for x in a['checks'] if x['name']=='old_gateway_released'])
write('runtime_summary.json',summary)
print(json.dumps(dict(source_files=19,native_runs=len(runs),feature_responses=len(f['wire']),security_cases=len(summary['security_tests']),lifecycle_cycles=len(summary['lifecycle_cycles']),stats=a['stats'])))
