import json,hashlib,sys
from pathlib import Path
H=Path(__file__).resolve().parent;E=H.parent;R=E.parents[3];sys.path.insert(0,str(R))
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=read(E/'qa_cycle_14/phase_checkpoint_final.json');row=next(x for x in old['checks'] if x['check_id']=='T32-browser_prepare_ui');assert row['status']=='PASS_CURRENT' and row['valid']
paths=[r['path'] for r in row['fingerprint_facts']['files'] if r['path'].startswith(('app_exts/llmpda.xr.gateway/','clients/xr_gateway/')) or (r['path'].startswith('clients/xr_participant/') and '/tests/' not in r['path'] and not r['path'].endswith('README.md')) or r['path'] in ['extension/llm_pda.simulator/llm_pda_simulator/extension.py','extension/llm_pda.simulator/llm_pda_simulator/study_service.py','extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py','tools/serve_xr_participant.py']]
runtime=row['dependency_facts']['runtime_before']['files'];after=row['dependency_facts']['runtime_after']['files']
relevant={p:h for p,h in runtime.items() if ('Chrome/' in p or 'Chrome\\' in p or 'websockets' in p or p.endswith('kit.exe') or p.endswith('kit\\python\\python.exe'))}
assert all(after[p]==h for p,h in relevant.items())
service_path='extension/llm_pda.simulator/llm_pda_simulator/study_service.py'
historical_service=next(x['sha256'] for x in row['fingerprint_facts']['files'] if x['path']==service_path)
assert historical_service=='6f9f6f290567947b76e85461bae119ce7df724087f2a2c533b04f79ee7d6ad45'
service_bytes=(R/service_path).read_bytes();start=service_bytes.index(b'    def visual_presentation(');end=service_bytes.index(b'    @property',start)
addition=service_bytes[start:end]
expected_addition=b'    def visual_presentation(self) -> dict[str, Any] | None:\n        """Read current executed visual output from this service\'s existing HMI."""\n        manager = self._runtime._manager\n        if manager is None or self.status().closed:\n            return None\n        return manager.hmi.visual_presentation()\n\n'
assert addition.replace(b'\r\n',b'\n')==expected_addition
projected_hash=hashlib.sha256(service_bytes[:start]+service_bytes[end:]).hexdigest();assert projected_hash==historical_service
paths.remove(service_path)
meta={'check_scope':'Ordinary production1s polling renews v4 socket at sequence240; post-renewal selected/stale projection and acceptedPREPARE, no persistent lost feedback. Not continuous every-frame UI proof.','runtime':relevant,'preexisting_study_service_surface_sha256':historical_service}
expected={'schema_version':1,'files':[x for x in row['fingerprint_facts']['files'] if x['path'] in paths],'metadata':meta};expected['digest']=q.sha256_json(expected)
currentmeta={**meta,'runtime':{p:sha(Path(p)) for p in relevant},'preexisting_study_service_surface_sha256':projected_hash};current=q.fingerprint(R,paths,currentmeta);comparison=q.compare_fingerprints(expected,current)
evidence={p:h for p,h in row['evidence'].items() if any(part in p for part in ('renewal','prepare','native_samples','command_journal'))}
for p,h in evidence.items():assert sha(E/'qa_cycle_14'/p)==h,p
changes=[{'path':p,'before':h,'current':currentmeta['runtime'][p]} for p,h in relevant.items() if h!=currentmeta['runtime'][p]]
result={'schema':'task32_renewal_targeted_reuse_v1','source_task':'TASK-0032','source_cycle':14,'source_check_id':row['check_id'],'source_checkpoint_sha256':sha(E/'qa_cycle_14/phase_checkpoint_final.json'),'source_commit':row['origin']['commit'],'result':'PASS_REUSED' if comparison['result']=='REUSE' else 'REUSE_NOT_ESTABLISHED','comparison':comparison,'expected_fingerprint':expected,'current_fingerprint':current,'runtime_changes':changes,'evidence':evidence,'mapping_rationale':{'included':'Entire gateway protocol/session/host/dispatcher/audit control path, browser productionapp/client/transport/interaction/panel/media/vendor and enrollment/proxy source, editor public service publication/studyservice/audit, actual browser and nativeKit/Python/websockets executables/modules recorded in historical evidence.','excluded_from_this_narrow_behavior':'Renderer WarningView/HMI placement and native GUI/viewport profile do not define browser sequence240/1s polling or WSS session renewal. Current raw profile drift remains UNKNOWN for native coverage; this is not a global profile exclusion or native result reuse. Observer code only measures public functions, is restored after30s before236s renewal. New observer receipts remain subject to their own current quality check. Bundled parentPython version affects HTTPS host, but renewal invokes existing browser WssTransport directly against nativeKit WSS without a new bootstrap fetch.','limits':'No inherited overallPASS/new-session guarantee/browser frame-continuity/trueREADY-through-renewal variant claimed. Historical selected visual entry was stale/notready beforePREPARE, and the preserved post-renewal projection is precisely that state. Other loss/reconnect variants remainNOT_EXECUTED.'},'no_runtime_or_wait_executed':True}
result['schema']='task32_renewal_targeted_reuse_v2'
result['preserved_initial_review_sha256']=sha(H/'renewal_reuse_review.json')
result['study_service_narrow_surface']={'path':service_path,'historical_full_sha256':historical_service,'current_full_sha256':sha(R/service_path),'current_preexisting_surface_sha256':projected_hash,'exact_added_method':addition.decode(),'rationale':'Only addition is a read-only visual_presentation accessor for the new native warning renderer. It is not invoked by the gateway renewal path. All preexisting service bytes reproduce the independently recorded historical hash. This scoped method-surface mapping does not reuse native warning, full service, or renderer acceptance.'}
result['mapping_rationale']['included']+=' StudyService is separately mapped to its exact unchanged preexisting method surface; full-file change and exact accessor addition are retained explicitly.'
(H/'renewal_reuse_review_v2.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':result['result'],'source_files':len(paths),'runtime_files':len(relevant),'changes':changes,'receipt_sha256':sha(H/'renewal_reuse_review_v2.json')}))
