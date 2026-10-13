import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;R=N.parents[4];H=N/'browser_residual_v2'
sys.path.insert(0,str(R));sys.path.insert(0,str(N))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
assert sha(H/'freeze.json')=='d9a91e6c21effd1d7d97a9be5be767baeb3aefb900afcf05d7548a987530ef82'
assert sha(H/'recipe.json')=='975f7db2820794430ed4a586ecf1f687506c5879e52508352feb4d6212502304'
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
assert sha(E/'orchestrator/qa17_browser_residual_resume2_admission.json')=='0e5b44821edf35bd0623d5a6c21697702e22ed9f301bc55adbfc6fcb94f0e1eb'
assert read(E/'orchestrator/qa17_browser_residual_resume2_admission.json')['runtime_authorized'] is True
assert o.snapshot()['count']==54 and not o.snapshot()['mismatches']
assert o.facts()==read(N/'runtime_after_offline.json')
sys.path.insert(0,str(H));spec=importlib.util.spec_from_file_location('residuals_supervisor',H/'supervisor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.facts()['profile']==read(E/'orchestrator/qa17_browser_residual_resume2_admission.json')['profile_facts']
for name,h in read(H/'freeze.json')['files'].items():assert sha(H/name)==h,name
for name,h in read(H/'recipe.json')['static_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==h,name
count=0
for folder,meta in read(N/'history_before.json').items():
 base=E/folder;seals=[p for p in (base/'sealed_hashes.json',base/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==meta['seal_sha256']];assert len(seals)==1
 for name,h in read(seals[0]).items():assert sha(base/name)==h;count+=1
for base,seal,h in [(N,'warning_phase_sealed_hashes.json','48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6'),(E/'qa_cycle_17_meta_audio','sealed_hashes.json','02cf38db9b53f9440c5151198dc013d2f59d6e350ce57b9466388dd5c0d8132f'),(E/'qa_cycle_17_meta_text_audio_v3','sealed_hashes.json','b58aaf149e902a28158f59b187c86afcdc44e58d0c49e629457599b10ecc2cca'),(E/'qa_cycle_17_meta_capture_preflight_v4','sealed_hashes.json','af7145511b9c5e73d0e91ff45639221dba6afb92cf086cc510c0e9b165e41c1d'),(E/'qa_cycle_17_meta_text_audio_v5','sealed_hashes.json','42b8a58c4874b4ee3491e3f8fc0d2567845bbd00a43a61191214de2761d90e38')]:
 assert sha(base/seal)==h
 for name,digest in read(base/seal).items():assert sha(base/name)==digest;count+=1
base=E/'qa_cycle_17_native_renderer_lifetime_v1'
assert sha(base/'sealed_hashes.json')=='8032e7dea1ff0578e9fe3032481f29049381db58690610accddc4bf755f993d4'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
reuse=[]
base=E/'qa_cycle_17_native_renderer_census_v3'
assert sha(base/'sealed_hashes.json')=='1f8c31566e99048967a76c3b22fa40fe92bbb3e8a45a6de7a6f39c6c03a73a72'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
for row in q.load_checkpoint(N/'phase_checkpoint_offline.json')['checks']:
 if row['status'] not in ('PASS_CURRENT','PASS_REUSED'):continue
 old=row['fingerprint_facts'];current=q.fingerprint(R,[x['path'] for x in old['files']],old['metadata']);comparison=q.compare_fingerprints(old,current);assert comparison['result']=='REUSE'
 reuse.append({'check_id':row['check_id'],'status':'PASS_REUSED','comparison':comparison})
base=E/'qa_cycle_17_native_residuals_v2';assert sha(base/'sealed_hashes.json')=='63e2b5e52c901ff931909cec0c14070563b4c5b357a883783176bd01c87a464e'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
pres=o.preservation();assert not pres['failures']
base=E/'qa_cycle_17_native_residuals_v3';assert sha(base/'sealed_hashes.json')=='6c2157128f2c30fdd6b4325eefb82fdde7ddad9eb3a2ca59e999f99a4d1913f1'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
base=E/'qa_cycle_17_native_residuals_v4';assert sha(base/'sealed_hashes.json')=='03ee5aadbb704583d179caff357b313d6d29beae48e33e05008f15c81ee64917'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
base=E/'qa_cycle_17_native_security_v1';assert sha(base/'sealed_hashes.json')=='162c228faf81d1194b4a5c5f6cbc54c7fa2fff7a8771c7eead10c6d832ced180'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
base=E/'qa_cycle_17_native_audit_pre_v1';assert sha(base/'sealed_hashes.json')=='a98602fc8bfd111bacec81231a9fa51fb9305148ea78e11cbafe64bb7a411bc0'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
base=E/'qa_cycle_17_native_audit_post_v1';assert sha(base/'sealed_hashes.json')=='9136e19a275ce6f5728962ac44fe178079da2aae115365937d3ca0b75360a740'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
base=E/'qa_cycle_17_browser_residual_v1';assert sha(base/'sealed_hashes.json')=='7e4cf0f0c0836b8150bf50f9bbc6e2f2041b0a3c896f68946af7277543d0dfb0'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
base=N/'final_reconciliation_B1_pending';assert sha(base/'sealed_hashes.json')=='a745b3cc4b39279a611c4cb7581356f8c41ecd1f4decbcb5e414d601f98c5609'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
base=E/'qa_cycle_17_browser_residual_v1_resume1'
assert sha(base/'sealed_hashes.json')=='f45b6933d2d56aeacbd29c05986e5c2c64db368cf48a54a02527b0c477d3e266'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h;count+=1
result={'gate':'PRE_QA_READY118 unchanged','source54_exact':True,'preserved_files':count,'preservation':pres,'profiles':m.facts()['profile'],'reuse':reuse,'runtime':'B1 two no_warning trials: remaining confirmation/EXIT and control/native-profile loss, no repeated warning/audio/quality','admission_sha256':sha(E/'orchestrator/qa17_browser_residual_resume2_admission.json')}
(N/'browser_residual_resume2_admission_verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'ready':True,'preserved_files':count,'reused_checks':len(reuse)}))




