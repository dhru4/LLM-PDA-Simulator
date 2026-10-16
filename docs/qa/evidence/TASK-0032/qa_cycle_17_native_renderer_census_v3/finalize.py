import hashlib,json,sys
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=E/'qa_cycle_17/native_renderer_census_v3'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R));sys.path.insert(0,str(E/'qa_cycle_17'))
from tools.qa import qa_harness as q
import source_expectations_v17 as o
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54
assert all(sha(R/p)==h for p,h in source.items())
assert sha(H/'freeze.json')=='a1b88d6917358bac9d5a4af93a6ab06be8bf433264cfea81228b1c0734b8565c'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
count=0
for folder,meta in read(E/'qa_cycle_17/history_before.json').items():
 base=E/folder;seals=[p for p in (base/'sealed_hashes.json',base/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==meta['seal_sha256']];assert len(seals)==1
 for name,h in read(seals[0]).items():assert sha(base/name)==h;count+=1
for folder,name,h in [('qa_cycle_17','warning_phase_sealed_hashes.json','48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6'),('qa_cycle_17_meta_audio','sealed_hashes.json','02cf38db9b53f9440c5151198dc013d2f59d6e350ce57b9466388dd5c0d8132f'),('qa_cycle_17_meta_text_audio_v3','sealed_hashes.json','b58aaf149e902a28158f59b187c86afcdc44e58d0c49e629457599b10ecc2cca'),('qa_cycle_17_meta_capture_preflight_v4','sealed_hashes.json','af7145511b9c5e73d0e91ff45639221dba6afb92cf086cc510c0e9b165e41c1d'),('qa_cycle_17_meta_text_audio_v5','sealed_hashes.json','42b8a58c4874b4ee3491e3f8fc0d2567845bbd00a43a61191214de2761d90e38'),('qa_cycle_17_native_renderer_lifetime_v1','sealed_hashes.json','8032e7dea1ff0578e9fe3032481f29049381db58690610accddc4bf755f993d4')]:
 base=E/folder;assert sha(base/name)==h
 for p,h in read(base/name).items():assert sha(base/p)==h;count+=1
assert count==2764
pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');assert len(checks)==50 and all(x['passed'] for x in checks)
exitinfo=read(N/'exit.json');assert exitinfo['natural'] and exitinfo['code']==0
identity=read(N/'ownership.json')['identity'];assert not any(p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc'] for p in read(N/'processes_after.json'))
assert not read(N/'listeners_after.json')
before=[p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe'];after=[p for p in read(N/'processes_after.json') if p['Name'].lower()=='metaxrsimulator.exe'];assert before==after
obs=read(N/'lifetime_observations.json');cmp=read(N/'comparison.json')
assert cmp['empty_structural_bases_only'] and cmp['complete']
assert all(s['same_stage'] and s['captured_stage_id']==s['current_stage_id'] for s in obs)
assert len({s['root_sha256'] for s in obs})==1
assert all(s['service']['state']=='empty' and s['service']['trial_state']=='IDLE' and s['service']['time_s']==0 and not s['service']['events'] and not s['service']['logger_active'] and s['service']['hmi_history']==0 and not s['service']['source_visual']['visible'] for s in obs)
sys.path.insert(0,str(H));from census import empty_structural_roots
assert all(empty_structural_roots(obs[-1][b]) for b in ('usd','fabric'))
assert not obs[-1]['weak_view_alive']
summary=[{'phase':s['phase'],'update_ordinal':s['update_ordinal'],'weak_view_alive':s['weak_view_alive'],'backends':{b:{'complete':s[b]['complete'],'roots':s[b]['roots'],'type_counts':s[b]['type_counts'],'error_name':s[b]['error_name'],'limit':s[b]['limit']} for b in ('usd','fabric')}} for s in obs]
save('census_summary.json',summary)
save('preservation.json',{'source54_exact':True,'prior_files_exact':count,'protected':pres,'owned_process_absent':True,'listeners':[],'preexisting_meta_unchanged':True,'exit':exitinfo,'profile_before':read(N/'profile_before.json'),'profile_after':read(N/'profile_after.json'),'other_profile_drift':'UNKNOWN','exclusions':[]})
outcome={'result':'PASS','scope':'ONE direct-control no-prefetch owned-subtree census, not overall Task7','empty_structural_bases_only':True,'native_pass':50,'package_pass':len(read(N/'native_package_admission.json')['checks']),'trial_count':0,'audio_calls':0,'source_commands':0,'screenshots':0,'observations':summary,'interpretation':'Allocated and HELD:6 nodes including Mesh/Material/Shader. DROPPED after10 public updates: only one untyped zero-descendant base, no drawable attributes, system_path absent, wrapper expired; same final pre-stage-close result in USD and no-prefetch Fabric. No retained drawable/material/shader/other descendant within complete sampled owned subtree. Empty base remains. Intended container lifetime/global resources/original WarningView captured-query/claim guard remain unproved. Owner-authorized bounded uncertainty supports continuation without speculative production repair, base deletion or guard relaxation.','cleanup':'Public Meta stop/XR inactive/live zero-subscription shutdown/managed disable/global release/stage close unsaved PASS; natural exit0; no owned listeners/processes; original frontend unchanged.','full_task_pass':False};save('verdict.json',outcome)
cp=read(E/'qa_cycle_17_native_renderer_lifetime_v1/phase_checkpoint.json')
deps={'helper_freeze':sha(H/'freeze.json'),'recipe':read(H/'recipe.json'),'runtime_before':read(N/'runtime_before.json'),'runtime_after':read(N/'runtime_after.json'),'profile_before':read(N/'profile_before.json'),'profile_after':read(N/'profile_after.json')}
evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log')}
for name,scope in [('T32-renderer_owned_no_prefetch_census','Complete sampled owned subtree empty structural base only after own refs drop; not original WarningView/global release'),('T32-renderer_census_independent_Meta_cleanup','Public Meta release/stageclose/naturalexit0/owned absence only')]:
 cp['checks'].append({'check_id':name,'status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['native_meta','renderer_lifetime'],'dependencies':deps,'valid':True,'invalidation_reason':None,'dependency_facts':deps,'evidence':evidence,'scope':scope})
cp.update(state='SCOPED_CENSUS_PASS_TASK7_INCOMPLETE',verdict='PASS',verdict_scope='owned_subtree_diagnostic_only',overall_qa_complete=False,direct_census=outcome)
assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# Owned no-prefetch subtree diagnostic: scoped PASS

Exactly one zero-trial visible direct control ran. Eleven helper fixtures, package77 and native50 checks passed; eight unchanged offline phases were reused. There were no service/world/HMI/audio commands, browser actions or screenshots. The editor-owned service stayed EMPTY/IDLE/time0/events empty/logger inactive/source hidden. Captured/current stage identity and root-layer bytes stayed unchanged.

Actual public GetPrimAtPath(path,False) and GetChildren(False) bindings succeeded. Allocated and HELD censuses each had six nodes per backend: two untyped containers plus Xform, Mesh, Material and Shader. After QA-owned strong references were dropped and ten public updates/barriers completed, both complete USD and no-prefetch Fabric censuses contained only one untyped base with zero descendants and no drawable attributes. The draw-system path was absent and wrapper weakref expired. Final observation before stage close was identical. comparison.empty_structural_bases_only is true. No bounds overflow or query error occurred.

This proves absence of retained drawable/material/shader/other descendants only in the complete sampled owned subtree. The empty base remains. Intended base lifetime, global renderer resources and the original WarningView captured query/private claim predicate remain unproved. Per the owner's bounded uncertainty decision, this result supports continuing remaining acceptance without speculative production changes or weakening the existing guard. Prior diagnostic FAIL artifacts remain immutable.

All four public release operations succeeded once. Independent public Meta stop, XR inactive, live shutdown with zero subscriptions, managed disable/global release and unsaved stage close passed. Kit27416 exited naturally0; no owned process/listeners remain and the existing Meta frontend is unchanged. Source54 and all2764 prior sealed entries remain exact. Profile81e1cc65… changed to69fb67e5e4e0dd40e00d144d37c6792937c835944f359e1ada9144c56e89e332; three safe settings remain absent, other drift UNKNOWN, no restore/exclusions.

Overall Task7 remains incomplete. Preserve browser BOTH-view warning placement/expiry/reset and native Left-eye text/clear, waveform playback initiation and authoritative natural-completion positives. Prepare only remaining/invalidated acceptance cases, with new frozen recipes reviewed before execution; no replay of those established functional positives.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),**{n:sha(N/n) for n in ('report.md','verdict.json','phase_checkpoint.json','sealed_hashes.json')}}))
