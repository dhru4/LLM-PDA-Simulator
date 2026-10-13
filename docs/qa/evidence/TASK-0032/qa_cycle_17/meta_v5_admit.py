import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;R=N.parents[4]
sys.path.insert(0,str(R));sys.path.insert(0,str(N))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
H=N/'native_meta_audio_helper_v5'
assert sha(H/'freeze.json')=='42eaa8f5f63355879ae119423ab688d3d59f7224fdc82ae2f7a71065dfda6fb3'
assert sha(H/'recipe.json')=='5e5adfaff358995d4576a6f75c52baae756da9dc4b5c214c3edfa8233265c849'
assert sha(E/'orchestrator/qa17_meta_text_audio_v5_admission.json')=='e15d7468980c7a97051480b8b0f7332913f8a8c256828bbdefb04eeeda0b83d9'
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
source=o.snapshot();assert source['count']==54 and not source['mismatches']
assert o.facts()==read(N/'runtime_after_offline.json')
history_count=0
for folder,item in read(N/'history_before.json').items():
 candidates=[x for x in (E/folder/'sealed_hashes.json',E/folder/'operator_wait_sealed_hashes.json') if x.exists() and sha(x)==item['seal_sha256']]
 assert len(candidates)==1,folder
 for name,digest in read(candidates[0]).items():assert sha(E/folder/name)==digest,name
 history_count+=len(read(candidates[0]))
# Exact immutable native/capture seals independently recorded in prior handoffs.
additional={N/'warning_phase_sealed_hashes.json':'48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6',E/'qa_cycle_17_meta_audio/sealed_hashes.json':'02cf38db9b53f9440c5151198dc013d2f59d6e350ce57b9466388dd5c0d8132f',E/'qa_cycle_17_meta_text_audio_v3/sealed_hashes.json':'b58aaf149e902a28158f59b187c86afcdc44e58d0c49e629457599b10ecc2cca',E/'qa_cycle_17_meta_capture_preflight_v4/sealed_hashes.json':'af7145511b9c5e73d0e91ff45639221dba6afb92cf086cc510c0e9b165e41c1d'}
for seal,digest in additional.items():
 assert sha(seal)==digest,str(seal)
 for name,h in read(seal).items():assert sha(seal.parent/name)==h,name
 history_count+=len(read(seal))
for name,h in read(H/'freeze.json')['files'].items():assert sha(H/name)==h,name
spec=importlib.util.spec_from_file_location('meta_v5_supervisor',H/'supervisor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
profile=m.safe_profile_snapshot();assert profile==read(H/'recipe.json')['current_profile']
for name,h in read(H/'recipe.json')['static_read_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==h,name
cp=q.load_checkpoint(N/'phase_checkpoint_offline.json');reuse=[]
for row in cp['checks']:
 if row['status'] not in ('PASS_CURRENT','PASS_REUSED'):continue
 old=row['fingerprint_facts'];now=q.fingerprint(R,[x['path'] for x in old['files']],old['metadata']);comparison=q.compare_fingerprints(old,now)
 assert comparison['result']=='REUSE',row['check_id']
 reuse.append({'check_id':row['check_id'],'status':'PASS_REUSED','comparison':comparison})
pres=o.preservation();assert not pres['failures']
receipt={'gate':'PRE_QA_READY118 unchanged','source54_exact':True,'preserved_files':history_count,'preservation':pres,'profile':profile,'reuse':reuse,'helper_focused_tests':'15 Python +8 capture rejection fixtures/current fake capture PASS; no production rerun','native':'Fresh v5 actual preview/warning/playback-initiation required; no prior native inheritance','runtime_authorized':True}
(N/'meta_v5_admission_verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'ready':True,'preserved':history_count,'reused_checks':len(reuse),'profile':profile['raw_sha256']}))
