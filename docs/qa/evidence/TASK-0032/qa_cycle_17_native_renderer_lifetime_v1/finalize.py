import hashlib,json,sys
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=E/'qa_cycle_17/native_renderer_lifetime_v1'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R));sys.path.insert(0,str(E/'qa_cycle_17'))
from tools.qa import qa_harness as q
import source_expectations_v17 as o
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54
assert all(sha(R/p)==h for p,h in source.items())
assert sha(H/'freeze.json')=='80ad36995128523d249fde2859a02aa6dbbf5574126e6d055163647f61653505'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
count=0
for folder,meta in read(E/'qa_cycle_17/history_before.json').items():
 base=E/folder;seals=[p for p in (base/'sealed_hashes.json',base/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==meta['seal_sha256']];assert len(seals)==1
 for name,h in read(seals[0]).items():assert sha(base/name)==h;count+=1
for folder,name,h in [('qa_cycle_17','warning_phase_sealed_hashes.json','48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6'),('qa_cycle_17_meta_audio','sealed_hashes.json','02cf38db9b53f9440c5151198dc013d2f59d6e350ce57b9466388dd5c0d8132f'),('qa_cycle_17_meta_text_audio_v3','sealed_hashes.json','b58aaf149e902a28158f59b187c86afcdc44e58d0c49e629457599b10ecc2cca'),('qa_cycle_17_meta_capture_preflight_v4','sealed_hashes.json','af7145511b9c5e73d0e91ff45639221dba6afb92cf086cc510c0e9b165e41c1d'),('qa_cycle_17_meta_text_audio_v5','sealed_hashes.json','42b8a58c4874b4ee3491e3f8fc0d2567845bbd00a43a61191214de2761d90e38')]:
 base=E/folder;assert sha(base/name)==h
 for p,h in read(base/name).items():assert sha(base/p)==h;count+=1
assert count==2733
pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');failures=[x for x in checks if not x['passed']]
assert [x['name'] for x in failures]==['dropped_view_and_namespaces_absent','final_namespace_and_wrapper_absent']
exitinfo=read(N/'exit.json');assert exitinfo['natural'] and exitinfo['code']==1
identity=read(N/'ownership.json')['identity'];owned=[p for p in read(N/'processes_after.json') if p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc']]
assert not owned and not read(N/'listeners_after.json')
before=[p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe'];after=[p for p in read(N/'processes_after.json') if p['Name'].lower()=='metaxrsimulator.exe'];assert before==after
obs=read(N/'lifetime_observations.json');cmp=read(N/'comparison.json');assert all(s['same_stage'] for s in obs)
assert len({s['root_sha256'] for s in obs})==1
assert all(s['service']['state']=='empty' and s['service']['trial_state']=='IDLE' and s['service']['time_s']==0 and not s['service']['events'] and not s['service']['logger_active'] and s['service']['hmi_history']==0 and not s['service']['source_visual']['visible'] for s in obs)
save('preservation.json',{'source54_exact':True,'prior_files_exact':count,'protected':pres,'owned_process_absent':True,'listeners':[],'preexisting_meta_unchanged':before==after,'exit':exitinfo,'profile_before':read(N/'profile_before.json'),'profile_after':read(N/'profile_after.json'),'other_profile_drift':'UNKNOWN','exclusions':[]})
outcome={'result':'FAIL','classification':'UNKNOWN','scope':'Zero-trial direct visible XRSceneView HELD-to-DROPPED namespace release','first_failure':failures[0],'secondary_failure':failures[1],'held':cmp['held'],'dropped':cmp['dropped'],'final_before_stage_close':obs[-1],'public_release_calls':cmp['operations'],'package_pass':len(read(N/'native_package_admission.json')['checks']),'native_pass':sum(x['passed'] for x in checks),'native_fail':len(failures),'trial_count':0,'audio_calls':0,'source_commands':0,'screenshots':0,'interpretation':'Wrapper expiration after own references drop is proven; exact base namespace remains present in USD and fresh Fabric without query error. Reference dropping alone is not sufficient for namespace-absence. Base-container versus live geometry distinction is UNKNOWN. Does not establish original WarningView claim/captured-query branch, product leak, or appropriate production correction.','cleanup':'All independent public Meta stop/XR inactive/live shutdown zero-subscription/managed disable/global release/stage close pass; natural exit1 and no owned resources. Namespace release failed before stage close and is not converted to PASS.','remaining_task':'Original visual/audio/current natural-completion positive evidence stays preserved. Other Task7 gates remain incomplete; no new acceptance run authorized.'};save('verdict.json',outcome)
cp=read(E/'qa_cycle_17_meta_text_audio_v5/phase_checkpoint.json');deps={'helper_freeze':sha(H/'freeze.json'),'recipe':read(H/'recipe.json'),'runtime_before':read(N/'runtime_before.json'),'runtime_after':read(N/'runtime_after.json'),'profile_before':read(N/'profile_before.json'),'profile_after':read(N/'profile_after.json')}
evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log')}
for name,status,scope in [('T32-renderer_direct_wrapper_drop','PASS_CURRENT','Visible direct-control own Python wrapper expired after refs dropped; no original WarningView claim'),('T32-renderer_direct_namespace_release','FAIL','USD/freshFabric base presence persists after shared30s/125updates and final Meta stop barrier'),('T32-renderer_direct_independent_Meta_cleanup','PASS_CURRENT','Public Meta live zero-subscription shutdown/disable/stageclose/naturalexit1/owned absence only; namespace failure preserved')]:
 cp['checks'].append({'check_id':name,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['native_meta','renderer_lifetime'],'dependencies':deps,'valid':status=='PASS_CURRENT','invalidation_reason':None if status=='PASS_CURRENT' else scope,'dependency_facts':deps,'evidence':evidence,'scope':scope})
cp.update(state='DIRECT_RENDERER_NAMESPACE_RELEASE_UNKNOWN',verdict='FAIL',overall_qa_complete=False,direct_control=outcome);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# Direct renderer lifetime diagnostic: FAIL / UNKNOWN

One zero-trial direct visible XRSceneView control ran using the approved unchanged camera/text geometry. No service/world/HMI/audio commands, browser actions or screenshots occurred. The existing editor service remained EMPTY/IDLE, time0, events empty, logger inactive, HMI history0 and source hidden in every retained observation. Root-layer digest and current/captured stage identity remained unchanged.

Public scene.clear, view.destroy, frame.clear and viewport.remove_scene_view each succeeded exactly once. HELD after five public updates/barrier: USD base present, fresh Fabric base present, Python wrapper alive. After dropping only QA-owned references the weakref expired, but both queried bases remained present without exception through125 updates within the shared30-second envelope. Final pre-stage-close query after public Meta stop and another frame barrier still had USD=true/Fabric=true/weakref=false. The namespace-absence assertion failed twice; later stage/process cleanup does not erase that evidence.

This disproves reference dropping alone as sufficient for this namespace-absence predicate. It does not identify whether the retained path is an empty base container or live geometry, establish a vendor/product leak, or expose original WarningView private claim/captured-Fabric behavior. Original v5 actual full native Left-eye text/clear, objective Windows playback initiation and authoritative natural COMPLETE remain preserved; no trial replay is needed to re-prove them.

Package77/native36 assertions passed, two namespace predicates failed. Public Meta stop restored resources; live public shutdown reported zero subscriptions before managed disable, global owner absent/core inactive, stage closed unsaved. Kit27552 naturalexit1, owned process/listeners absent, preexisting frontend unchanged. Source54/all2733 prior sealed files exact, eight eligible offline checks reused. Profile2d3d502b…→81e1cc65… retains three absent safe settings; other drift UNKNOWN with no restore/exclusion.

Smallest next plan: read the pinned vendor public custom_base_path destruction contract to distinguish the base container from renderer-owned descendant geometry. If still necessary, propose a reviewed minimal original-owner query/claim diagnostic. No new runtime, namespace deletion, production change or automatic repair is authorized by this result.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),**{n:sha(N/n) for n in ('report.md','verdict.json','phase_checkpoint.json','sealed_hashes.json')}}))
