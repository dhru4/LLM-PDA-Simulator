from pathlib import Path
import sys, json, copy, difflib
sys.dont_write_bytecode = True
N = Path(__file__).resolve().parent
OLD = N / 'post_abort_stable_exit_v1'
H = N / 'post_abort_stable_exit_resume1_v1'
sys.path.insert(0, str(OLD))
import source_expectations_confirm as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
ROOT, E, read, sha = o.ROOT, o.E, o.read, o.sha
oldout = 'qa_cycle_18_post_abort_stable_exit_v1'
newout = oldout + '_resume1'
assert not H.exists() and not (E / newout).exists()
assert sha(OLD/'freeze.json') == '619683c91d1011d19056b14356304c17c80164c66d2a8ed714d389db29e0314d'
assert all(sha(OLD/n) == h for n,h in read(OLD/'freeze.json')['files'].items())
root_review = E/'orchestrator/qa18_stable_exit_operator_wait_final_review.json'
assert sha(root_review) == '998c38eedbfddf03db8c98620ee82fe779619b60b2201e6bec5121751a3fafe2'
source, runtime = o.snapshot(), o.facts()
assert not source['mismatches'] and runtime == read(OLD/'verification.json')['runtime']
assert q.sha256_json(read(o.ANCHOR)) == '5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR)) == '62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_32_post_abort_confirm_ready.json') == 'aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a'
profile = profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'))
assert profile['raw_sha256'] == 'c35a03a0f54d18d0d3a7739e2c13c8da9cd6f5ca5e95266d958dea802c94475d'
assert profile['settings'] == read(OLD/'current_profile.json')['settings']
recipe = read(OLD/'recipe.json')
assert all(sha(Path(p) if Path(p).is_absolute() else ROOT/p) == h for p,h in recipe['static_pins'].items())
package = read(OLD/'package_manifest.json')
assert len(package['files']) == 42 and all(sha(Path(package['path'])/p) == h for p,h in package['files'].items())
history, total = [], 0
for seal in sorted(E.rglob('*sealed_hashes.json')):
    entries = read(seal)
    for n,h in entries.items():
        assert sha(ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n) == h
    total += len(entries)
    history.append({'path':str(seal.relative_to(ROOT)), 'sha256':sha(seal), 'files':len(entries)})
assert total == 4557
pres = o.preservation()
assert not pres['failures']
H.mkdir()
def save(n,v):
    (H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
names = recipe['runtime_files'] + ['supervisor.py','source_expectations_confirm.py','cleanup_steps.py','diagnostic_schema.mjs','console_capture.mjs','confirm_second.mjs','running_exit.mjs','stable_exit_gate.mjs','test_stable_exit.mjs','browser_recipe.md']
equivalence, diff = [], []
for n in names:
    raw = (OLD/n).read_bytes()
    if n.endswith(('.mjs','.md')):
        changed = raw.replace(oldout.encode(),newout.encode())
    else:
        changed = raw
    (H/n).write_bytes(changed)
    assert changed.replace(newout.encode(),oldout.encode()) == raw
    equivalence.append({'file':n,'prior_sha256':sha(OLD/n),'current_sha256':sha(H/n),'change':'OUTPUT_NAMESPACE_ONLY' if changed != raw else 'BYTE_IDENTICAL'})
    if changed != raw:
        diff.extend(difflib.unified_diff(raw.decode().splitlines(True),changed.decode().splitlines(True),fromfile='prior/'+n,tofile='resume1/'+n))
save('current_profile.json',profile)
recipe.update(schema='task32_post_abort_stable_exit_resume1_v1',profile_facts=profile,proposed_output='docs/qa/evidence/TASK-0032/'+newout)
recipe['helper_tests']='PASS_REUSED six stable-exit fixtures by exact inverse namespace equivalence; no test replay. All prior mapped offline evidence preserved.'
save('recipe.json',recipe)
diff.extend(difflib.unified_diff((OLD/'recipe.json').read_text().splitlines(True),(H/'recipe.json').read_text().splitlines(True),fromfile='prior/recipe.json',tofile='resume1/recipe.json'))
(H/'scoped.diff').write_text(''.join(diff),encoding='utf-8')
cpfile=OLD/'phase_checkpoint_offline.json'
cp=q.load_checkpoint(cpfile)
assert not q.validate_checkpoint(cp)
rows=[]
for prior in cp['checks']:
    fp=prior['fingerprint_facts']
    assert q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata'])['digest']==fp['digest']
    for n,h in prior['evidence'].items():
        assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==h
    row=copy.deepcopy(prior)
    row['status']='PASS_REUSED'
    row['reference']=sha(cpfile)
    row['provenance']=q.make_reuse_evidence(check_id=row['check_id'],source_task=row['origin']['task'],source_cycle=row['origin']['cycle'],source_commit=row['origin']['commit'],current_candidate=o.CHECKPOINT_SHA,fingerprint_facts=fp,dependency_facts={'runtime':runtime,'prior_checkpoint_sha256':sha(cpfile),'prior_provenance':prior.get('provenance'),'namespace_equivalence':equivalence,'scope_count':prior.get('scope_count')},reason='Exact prior result/fingerprint/runtime retained; only evidence output namespace substituted, inverse substitution proves executable and fixture equivalence. No tests replayed; native setup must be fresh.')
    rows.append(row)
cp['checks']=rows
cp['resume_from_checkpoint_sha256']=sha(cpfile)
cp['runtime']='NOT_EXECUTED_HELD_PENDING_ROOT_ADMISSION'
q.save_checkpoint(H/'phase_checkpoint_offline.json',cp)
assert not q.validate_checkpoint(q.load_checkpoint(H/'phase_checkpoint_offline.json'))
save('reuse_decision.json',{'checks':[{ 'check_id':r['check_id'],'status':'PASS_REUSED','fingerprint_digest':r['fingerprint_digest']} for r in rows], 'namespace_equivalence':equivalence,'production_delta':[],'tests_executed':0,'native_setup_reuse':False,'old_failures_unchanged':True})
save('verification.json',{'source':source,'runtime':runtime,'static_count':len(recipe['static_pins']),'renderer_files':42,'prior_entries':total,'seals':history,'protected':pres,'profile':profile,'root_review_sha256':sha(root_review),'original_helper_freeze_sha256':sha(OLD/'freeze.json'),'checkpoint_validator_errors':[],'runtime_authorized':False,'accepted_installed_inventory':'Unchanged supervisor validates full accepted installed inventory before credentials at launch; not a new native admission here.'})
(H/'prepare_resume.py').write_bytes(Path(__file__).read_bytes())
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(H.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({'files':len(read(H/'freeze.json')['files']),'source':54,'static':98,'prior_sealed':total,'reused_checks':len(rows),'validator_errors':[],**{n:sha(H/n) for n in ('freeze.json','recipe.json','phase_checkpoint_offline.json','scoped.diff','reuse_decision.json','current_profile.json')}}))
