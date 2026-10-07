"""Verify every prelaunch guard of the one-cycle Root compatibility decision."""
import hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[5];HERE=pathlib.Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as h
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
decision_path=BASE/'orchestrator/owner_qa4_20261007/runtime_compatibility_decision.json';decision=read(decision_path);assert decision['cycle']==4 and decision['task']=='TASK-0031';provenance=decision['source_provenance'];assert sha(ROOT/provenance['research_report'])==provenance['research_report_sha256']
package=pathlib.Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache')/provenance['installed_version'];installed={}
for relative,key in [('omni/kit/viewport/ready/viewport_ready.py','viewport_ready.py_sha256'),('omni/kit/viewport/ready/extension.py','extension.py_sha256'),('config/extension.toml','extension.toml_sha256')]:
 path=package/relative;assert sha(path)==provenance[key];installed[str(path)]=sha(path)
current=read(HERE/'runtime_dependencies_current.json');checkpoint=h.load_checkpoint(BASE/'qa_cycle_3/phase_checkpoint_final.json');key='/persistent/exts/omni.kit.viewport.ready/shader_count';comparison=[]
for check in checkpoint['checks']:
 for dependency in check.get('runtime_dependencies',[]):
  for point in ['before','after']:
   prior=dependency[point];assert set(prior['files'])==set(current['files']);assert prior['kit_build']==current['kit_build'] and prior['node_version']==current['node_version'] and prior['python_version']==current['python_version'] and prior['profile_admission']==current['profile_admission'];differing=[p for p,v in current['files'].items() if prior['files'][p]!=v]
   assert len(differing)==1 and differing[0].endswith('user.config.json');changed=[]
   assert set(prior['profile_setting_value_digests'])==set(current['profile_setting_value_digests'])
   for p,values in current['profile_setting_value_digests'].items():
    old=prior['profile_setting_value_digests'][p];assert set(old)==set(values)
    for name in values:
     if values[name]!=old[name]:changed.append({'file':p,'key':name,'before_digest':old[name],'current_digest':values[name]})
   assert len(changed)==1 and changed[0]['key']==key and changed[0]['file']==differing[0]
   raw=read(pathlib.Path(differing[0]));value=raw['persistent']['exts']['omni.kit.viewport.ready']['shader_count'];assert type(value) is int and value>=0
   comparison.append({'check_id':check['check_id'],'run':dependency['run'],'historical_point':point,'raw_profile_before':prior['files'][differing[0]],'raw_profile_current':current['files'][differing[0]],'changed_settings':changed,'identical_other_runtime_files':len(current['files'])-1,'key_sets_equal':True,'numeric_nonnegative_integer_counter':True})
inputs=read(HERE/'source_checkpoint_before.json')['source'];assert all(sha(ROOT/p)==v['sha256'] for p,v in inputs.items());prior=read(HERE/'prior_evidence_checkpoint.json')['files'];assert all(sha(ROOT/p)==v for p,v in prior.items())
result={'result':'PRELAUNCH_GUARDS_PASS','authority_path':str(decision_path.relative_to(ROOT)).replace('\\','/'),'authority_sha256':sha(decision_path),'installed_public_source_sha256':installed,'functional_assessment':'Installed source independently read: count is a previous-run UI denominator and cleanup output; actual NEW_FRAME/frame-handle readiness is separate. Exact one-leaf drift is compatible only under this QA4 decision, not raw equality or general exclusion.','raw_comparisons':comparison,'pending_native_guards':['fresh same-context scene/NEW_FRAME barrier','current same editor owner and authoritative available status','accepted full Kit receipt validation at ordinary launch'],'no_claims':['startup UI equivalence','compilation performance equivalence','physical timing or clock accuracy equivalence','headset/media'],'source21_history1291_unchanged':True}
p=HERE/'runtime_compatibility_guard_review.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'result':result['result'],'historical_comparisons':len(comparison),'other_runtime_files_equal':13}))
