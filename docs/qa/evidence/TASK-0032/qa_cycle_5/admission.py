import sys, os, json
sys.dont_write_bytecode=True
import offline as o
q=o.q
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
from tools.serve_xr_participant import websocket_api
api=websocket_api()
import websockets
assert websockets.__version__=='12.0'
o.save('parent_dependency_preflight.json',{'version':websockets.__version__,'file':websockets.__file__,'sha256':o.sha(websockets.__file__),'configured_parent':True,'credentials_created':False})
source=o.snapshot(); assert not source['mismatches']; o.save('source_admission.json',source)
seals={'qa_cycle_0':('sealed_hashes.json','93bc9332fdfb19c6de1dea19d045317559375039a5d074ae2abeb7896481e33b'),'qa_cycle_1':('sealed_hashes.json','175aacea413e87c5ac59b56312d66edda66daff133b8126959c240cbd7c3fd0e'),'qa_cycle_2':('sealed_hashes.json','2c5a36b4670cff34711811b565f9cdb50a809f46671374fc7d94240b0e1d7bba'),'qa_environment_resume_20261007':('sealed_hashes.json','6bc4c6c17e3bb2960a104c585f86d9acb35281093ee41de0c8ad2d9961d64099'),'qa_cycle_3':('sealed_hashes.json','2a1fc6766c9fa57d5c44be5d6d871b54fe47307407c350b201ff725e79893922'),'qa_cycle_4':('operator_wait_sealed_hashes.json','a6ac731e119431dcef334edc8228fa118f88619135e49dd8462f79c3e3e728fe'),'qa_cycle_4_resume_20261008':('operator_wait_sealed_hashes.json','93a8717c1c4b35ed2dc86dab39391896340087c48b9760f987dc7a5cf9b6ba9e'),'qa_cycle_4_resume_20261008_02':('sealed_hashes.json','8088b3d568fb2cbac4b8f41d869272e05d56078ea024f39496f1f7fa14543640')}
history={}
for directory,(name,expected) in seals.items():
    base=o.OUT.parent/directory; assert o.sha(base/name)==expected
    seal=json.loads((base/name).read_text(encoding='utf-8-sig'))
    bad=[p for p,h in seal.items() if o.sha(base/p)!=h]; assert not bad
    history[directory]={'count':len(seal),'seal_sha256':expected,'mismatches':bad}
o.save('history_before.json',history)
root_gate=o.OUT.parent/'orchestrator/pre_qa_09_repair05.json'
assert o.sha(root_gate)=='bbb67b7876be6975b106fa97972ebed94ca4146d6ee4ea5fb454c69a4d232665'
prior=q.load_checkpoint(o.OUT.parent/'qa_cycle_3/phase_checkpoint_final.json'); assert not q.validate_checkpoint(prior)
impact=[]
for row in prior['checks']:
    if row['status']!='PASS_CURRENT':continue
    fp=row['fingerprint_facts']; current=q.fingerprint(o.ROOT,[f['path'] for f in fp['files']],fp['metadata'])
    impact.append({'check_id':row['check_id'],'comparison':q.compare_fingerprints(fp,current)})
o.save('checkpoint_reuse_decision.json',{'offline_comparisons':impact,'fresh_offline_required':True,'native_observations_preserved':True,'native_reuse_not_claimed':'Raw profile drift and historical provenance limitations retained; a fresh bounded public readiness observer accompanies the repaired browser retest, without repeating unrelated scientific trials.','remaining_required':'Meta normal entry/selection; separate IWER/decoded stereo; native remainder; edge/security; confidence','profile_exclusions':[]})
print(json.dumps({'source':source['count'],'history':{k:v['count'] for k,v in history.items()},'offline_comparisons':impact}),flush=True)
