"""Read-only validation of completed attempts and new immutable QA checkpoint."""
import copy,json,time
from pathlib import Path
from offline import ROOT,OUT,q,sha,save,snapshot,preservation,facts,ANCHOR,EXPECTED
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
assert not (OUT/'phase_checkpoint_final.json').exists()
source=snapshot();assert not source['mismatches'];save('source_final.json',source)
protected=preservation();assert not protected['failures'];save('preservation_final.json',protected)
history={}
for cycle in (0,1):
    prior=OUT.parent/f'qa_cycle_{cycle}';sealed=read(prior/'sealed_hashes.json')
    bad=[p for p,h in sealed.items() if sha(prior/p)!=h]
    assert not bad;history[str(cycle)]={'count':len(sealed),'mismatches':bad,'seal_sha256':sha(prior/'sealed_hashes.json')}
save('historical_preservation_final.json',history)
assert q.sha256_json(read(ANCHOR))==EXPECTED
save('authority_final.json',{'anchor_canonical_sha256':EXPECTED,'anchor_unchanged':True,'scope_sha256':sha(OUT.parent/'orchestrator/qa_scope_r1.md'),'candidate51':source,'no_production_changes':True})
save('runtime_final.json',facts())
checkpoint=q.load_checkpoint(OUT/'phase_checkpoint_offline.json')
current=checkpoint['checks'];review=[];drift=[]
authority=[r['path'] for r in current[0]['fingerprint_facts']['files'] if r['path'] not in source['sha256'] and 'qa_cycle_' not in r['path']]
def phase_row(check_id,helpers,metadata,evidence):
    paths=list(source['sha256'])+authority+[str((OUT/p).relative_to(ROOT)).replace('\\','/') for p in helpers]
    fp=q.fingerprint(ROOT,paths,metadata)
    return dict(check_id=check_id,status='PASS_CURRENT',origin={'task':'TASK-0032','cycle':2,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},candidate=source,reference=None,domains=['authority','task32_native','task32_browser'],dependencies=list(metadata),valid=True,invalidation_reason=None,fingerprint_digest=fp['digest'],fingerprint_facts=fp,dependency_facts=metadata,evidence=evidence)
for phase,run_name in [('smoke','smoke_602b874a77534421a91f04c83bc515f4'),('feature_baseline','feature_613dbf8b7e5949568135c2506faf3f96')]:
    run=OUT/run_name;native=read(run/'native.json');client=read(run/'client.json');exit=read(run/'exit.json');cleanup=read(run/'final_owned_cleanup.json')
    assert all(x['passed'] for x in native['checks']) and client['pass'] and exit['exit_code']==0 and exit['natural']
    assert not cleanup['remaining_owned'] and not cleanup['relevant_listeners'] and read(run/'credentials_cleanup.json')['removed']
    assert not read(run/'source_before.json')['mismatches'] and not read(run/'source_after.json')['mismatches']
    assert read(run/'launch.json')['source_scene_sha256']==exit['source_scene_sha256_after']
    log=(run/'kit.log').read_text(errors='replace');assert '[Error]' not in log and 'AssertionError' not in log and 'Traceback (most recent call last)' not in log
    journal=[json.loads(line) for line in (run/'command_journal.ndjson').read_text().splitlines()]
    assert journal[0]['schema']=='llmpda_xr_command_audit_v2';intents={};outcomes=[]
    exact={'schema','journal_id','audit_sequence','phase','xr_session_id','command','request_id','request_sequence','server_receive_monotonic_ns','server_receive_utc_ns','accepted','resulting_state','reason'}
    begin=min(x['time'] for x in native['checks']);end=read(run/'quit.json')['time'];last=0
    for row in journal[1:]:
        assert set(row)==exact and row['schema']=='llmpda_xr_command_audit_v2'
        assert row['server_receive_monotonic_ns'].isdigit() and row['server_receive_utc_ns'].isdigit()
        assert begin*1e9<=int(row['server_receive_utc_ns'])<=end*1e9
        if row['phase']=='intent':
            assert int(row['server_receive_monotonic_ns'])>=last;last=int(row['server_receive_monotonic_ns']);intents[row['audit_sequence']]=row
        else:
            outcomes.append(row);intent=intents[row['audit_sequence']]
            assert all(row[k]==intent[k] for k in exact-{'phase','accepted','resulting_state','reason'})
            assert row['accepted'] is True
    if phase=='smoke':
        receipts=[client[k] for k in ('prepare','start','reset')]
        assert len(receipts)==len(outcomes)==3
        for receipt,row in zip(receipts,outcomes):assert all(receipt[k]==row[k] for k in ('command','accepted','resulting_state','reason'))
    else:
        receipts=[m for m in client['wire'] if m['type']=='result' and 'command' in m['payload']]
        for message in receipts:
            matches=[r for r in outcomes if r['request_id']==message['request_id'] and r['xr_session_id']==message['session_id']];assert len(matches)==1
            assert all(matches[0][k]==message['payload'][k] for k in ('command','accepted','resulting_state','reason'))
        assert len(receipts)==len(outcomes)==9
    before=read(run/'runtime_dependencies_before.json');after=read(run/'runtime_dependencies_after.json')
    changes={p:{'before':v,'after':after['files'].get(p)} for p,v in before['files'].items() if after['files'].get(p)!=v}
    settings={}
    for profile,entries in before['profile_setting_value_digests'].items():
        other=after['profile_setting_value_digests'][profile]
        diff={k:{'before':entries.get(k),'after':other.get(k)} for k in set(entries)|set(other) if entries.get(k)!=other.get(k)}
        if diff:settings[profile]=diff
    drift.append({'run':run_name,'raw_file_changes':changes,'setting_changes':settings,'exclusions':[],'future_reuse':'Exact current comparison required; drift is not waived'})
    helpers=['capture_runtime_dependencies.py','offline.py','native_smoke.py','smoke_client.mjs','run_native_smoke.py'] if phase=='smoke' else ['capture_runtime_dependencies.py','offline.py','build_feature_helpers.py','native_feature.py','feature_client.mjs','run_native_feature.py']
    frozen=read(run/'helper_inputs_before.json');assert all(sha(OUT/p)==frozen[str(OUT/p)] for p in helpers)
    meta={'runtime_before':before,'runtime_after':after,'python_node_before':read(OUT/'runtime_before.json'),'python_node_after':facts(),'inputs':read(run/'approved_input_hashes.json'),'private_config_fingerprints':read(run/'private_input_fingerprints.json'),'helper_freeze':frozen,'launch':read(run/'launch.json'),'profile_exclusions':[],'diagnostic_provenance':'Node24 production InterfaceClient via ws, verified ephemeral CA; not browser/IWER/media','future_reuse_limit':'ws adapter bundle path/version observed; no independent before-launch bundle byte digest recorded. Fail closed on missing required dependency facts.'}
    evid={str(p.relative_to(OUT)):sha(p) for p in run.rglob('*') if p.is_file()}
    row=phase_row('T32-native_'+phase,helpers,meta,evid)
    if phase=='smoke':current[current.index(next(r for r in current if r['check_id']=='T32-native_smoke'))]=row
    else:current.append(row)
    review.append({'run':run_name,'native_assertions':len(native['checks']),'client_assertions':len(client['checks']),'journal_intents':len(intents),'journal_outcomes':len(outcomes),'receipt_correlation':'exact request/session for feature; ordered command/outcome smoke','receive_clocks':'digits, monotonic intent order, UTC bounded by actual native run','natural_exit':0,'cleanup':'PASS','known_log_warnings':['CloudXR may log cancelling an already scheduled frame during shutdown; no Error/AssertionError/Python traceback found']})
save('native_evidence_review.json',review);save('profile_dependency_review.json',drift)
bundle=Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js')
save('ws_adapter_after_only.json',{'path':str(bundle),'sha256':sha(bundle),'provenance':'read after both native runs; not retroactive before-run proof'})
save('feature_copy_provenance_review.json',{'source':str(ROOT/'docs/qa/evidence/TASK-0031/qa_cycle_3/native_feature.py'),'raw_sha256':sha(ROOT/'docs/qa/evidence/TASK-0031/qa_cycle_3/native_feature.py'),'earlier_adaptation_receipt_hash_kind':'Python read_text normalized-newline source-text digest, not raw source-file digest','old_evidence_modified':False})
blocker={'status':'FAIL','classification':'ENVIRONMENT_ERROR','tier':3,'check':'browser trusted deployment prerequisite','expected':'Operator-approved trusted HTTPS/WSS hostname with matching certificate/key deployment and exact Origin/SAN, required for real browser/IWER/native decoded stereo','observed':'No deployment hostname or certificate/key paths supplied. Root confirmed owner answer still pending after native smoke. Planning inventory did not establish trusted deployment; zero scoped certificate matches is not proof no certificate exists elsewhere.','actual_browser_checks':'NOT_EXECUTED','planning_receipt':{'path':'qa_planning/host_browser_trust_inventory.json','sha256':sha(OUT.parent/'qa_planning/host_browser_trust_inventory.json')},'trust_changes':False,'tls_bypass':False,'node_is_browser_proof':False,'physical_headset_required':False}
save('browser_prerequisite_failure.json',blocker)
current.append(dict(check_id='T32-browser_trust_prerequisite',status='FAIL',origin={'task':'TASK-0032','cycle':2},candidate=source,reference=None,domains=['task32_browser'],dependencies=['operator approved trusted deployment'],valid=False,invalidation_reason=blocker['observed'],evidence={'browser_prerequisite_failure.json':sha(OUT/'browser_prerequisite_failure.json')}))
for row in current:
    if row['status']=='NOT_EXECUTED':row['invalidation_reason']='Required coverage remains incomplete after Tier3 trusted-browser deployment prerequisite failure; no later-tier execution'
checkpoint.update(overall='FAIL',first_failed_tier=3,classification='ENVIRONMENT_ERROR',profile_exclusions=[],reused_phases=['T32-javascript'])
checkpoint['map']['check_dependencies']={row['check_id']:{'domains':row['domains'],'dependencies':row['dependencies']} for row in current}
q.save_checkpoint(OUT/'phase_checkpoint_final.json',checkpoint)
save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(q.load_checkpoint(OUT/'phase_checkpoint_final.json')),'sha256':sha(OUT/'phase_checkpoint_final.json')})
save('checkpoint_dependency_map_final.json',checkpoint['map'])
save('verdict.json',{'task':'TASK-0032','cycle':2,'verdict':'FAIL','classification':'ENVIRONMENT_ERROR','first_failed_tier':3,'fresh':['protocol regression5','four repo commands/Python484','native smoke20+client10','native feature baseline40+client25'],'reused':['standalone JavaScript33, exact harness fingerprint/impact'],'required_not_executed':['browser enrollment/bootstrap cookie/production UI','synthetic IWER head-look/hand-pinch','native CloudXR decoded stereo in browser','remaining native full regression including compatibility/service-stage replacement','edge/security/replay/fault/quarantine/bounds/loss/reconnect/repeated cleanup','final runtime confidence'],'native_review':'native_evidence_review.json','checkpoint':'phase_checkpoint_final.json','source51_unchanged':True,'prior_qa_preserved':history,'production_edits':False,'git_mutations':False})
print(json.dumps({'checkpoint':sha(OUT/'phase_checkpoint_final.json'),'verdict':sha(OUT/'verdict.json'),'native':review},indent=2))
