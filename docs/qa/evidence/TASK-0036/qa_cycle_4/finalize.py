"""Read-only evidence reconciliation after final-cycle failure; no runtime action."""
from pathlib import Path
import hashlib,json,time
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];OUT=HERE/'preflight'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=read(OUT/'completion-006.json');last=rows[-1];supervisor=read(OUT/'supervisor.json')
identity=[{'path':r['path'],'match':sha(ROOT/r['path'])==r['sha256']} for r in read(HERE/'candidate-identity.json')]
logs=read(OUT/'scientific-logs.json');preserved=all(sha(Path(r['source']))==r['sha256'] and sha(OUT/r['copy'])==r['sha256'] for r in logs)
summary={'verdict':'FAIL','cycle':4,'retry':3,'circuit':'TRIPPED','at':time.time(),'classification':'Root review required: earlier status-stale environment failure; immediate completion assertion is potentially a fixture timing error; no frontend defect established',
 'chronology':supervisor['events'],'first_explicit_assertion':read(OUT/'native-failure.json'),
 'completion_operand':{'at':last['at'],'platform_state':last['state'],'trial_state':last['trial']['state'],'time_s':last['trial']['time_s'],'timeline':last['timeline'],'logger_active':last['trial']['logger']['active'],'warning_visible':last['warning_view']['visible']},
 'observed_warning':{'hmi_visible_samples':sum(bool(r['visual'] and r['visual']['visible']) for r in rows),'native_warning_view_visible_samples':sum(r['warning_view']['visible'] for r in rows),'audio_backend_success_samples':sum((r['trial']['hmi'].get('last_warning') or {}).get('backend_status',{}).get('auditory_tone') is True for r in rows),'last_warning':last['trial']['hmi']['last_warning']},
 'pre_failure_pass_receipts':[c['receipt'] for c in supervisor['checks']],
 'cleanup':{k:supervisor.get(k) for k in ['worker_stopped','child_exit_code','lease_absent','run_absent','listeners']},
 'cleanup_handoff':'preflight/retained-cleanup-handoff.json','candidate':identity,'scientific_files':len(logs),'scientific_originals_and_archives_preserved':preserved,
 'browser_fixture':'NOT_EXECUTED; stopped before user enrollment','remaining':['second preflight recovery and normal cleanup PASS','planned natural control renewal','normal Connect pending/repeated retries and no duplicate commands/pollers','restored-media Connect+EnterXR repeated recovery','runtime stale error/generation recovery','actual browser warning composition and remaining affected regression','full task QA PASS']}
assert all(r['match'] for r in identity) and preserved
(HERE/'verdict.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:summary[k] for k in ['verdict','completion_operand','scientific_files','scientific_originals_and_archives_preserved']}))
