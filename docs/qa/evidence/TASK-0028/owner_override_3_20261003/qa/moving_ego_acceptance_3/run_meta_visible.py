"""Task3 launcher observer. Does not change native rendering/configuration."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
import threading
from owner_process_path import read_path
OWNER_PATH_READS=[]
from collect_identity import collect_identity
from collect_layer import collect_layer

ROOT=Path('D:/ov/LLM-PDA-Simulator')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import launch_kit1103 as migration, launch_meta_xr_simulator as launcher
import os
KIT=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')


def write(path,value):path.write_text(json.dumps(value,indent=2),encoding='utf-8')
def inventory():
    code="Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,@{N='CreationDate';E={$_.CreationDate.ToString('o')}} | ConvertTo-Json -Depth 4 -Compress"
    p=subprocess.run(['powershell','-NoProfile','-Command',code],capture_output=True,text=True,timeout=20)
    if p.returncode: raise RuntimeError(p.stderr)
    rows=json.loads(p.stdout)
    for row in rows:
        if row['ProcessId']==27884 and row['CreationDate']=='2026-10-03T18:34:44.0260680-07:00' and row['ExecutablePath'] is None:
            result=read_path(27884)
            OWNER_PATH_READS.append({'utc':datetime.now(timezone.utc).isoformat(),'cim_executable_path':None,'birth':row['CreationDate'],'public_path_read':result})
            # Process may disappear after CIM snapshot; retain UNKNOWN and continue cleanup.
            # Initial launch still requires exact executable/birth below.
            if result['path'] is not None and result['handle_closed']:row['ExecutablePath']=result['path']
    return rows

UIAPP_GENERATED_LOGICAL = 'C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae/config/extension.gen.toml'
UIAPP_GENERATED_CANONICAL = 'C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2/config/extension.gen.toml'
UIAPP_GENERATED_BASELINE_SHA = '1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618'
UIAPP_GENERATED_ORDERONLY_SHA = '49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f'

def _generated_uiapp_preserved(logical, canonical, expected_sha, actual_sha, alias_reparse):
    # Exact two preserved byte variants only. No semantic/global-cache exception.
    return (logical == UIAPP_GENERATED_LOGICAL and canonical == UIAPP_GENERATED_CANONICAL
            and expected_sha == UIAPP_GENERATED_BASELINE_SHA and alias_reparse is True
            and actual_sha in (UIAPP_GENERATED_BASELINE_SHA, UIAPP_GENERATED_ORDERONLY_SHA))

def shared_profiles():
    authority=json.loads((ROOT/'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a3/before.json').read_text())
    rows=[]
    for prior in authority['profiles']:
        path=Path(prior['path']);actual=hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        raw_matches = path.exists()==prior['exists'] and actual==prior['sha256']
        scope_valid = raw_matches
        if path.absolute().as_posix() == UIAPP_GENERATED_LOGICAL:
            scope_valid = path.is_file() and prior['exists'] is True and _generated_uiapp_preserved(
                path.absolute().as_posix(),path.resolve().as_posix(),prior['sha256'],actual,
                bool(getattr(path.parent.parent.lstat(),'st_file_attributes',0)&0x400))
        rows.append({'path':str(path),'exists':path.exists(),'sha256':actual,'expected':prior['sha256'],
                     'raw_matches':raw_matches,'scope_valid':scope_valid,'matches':scope_valid})
    return rows

def shutdown_sample(proc,rows,identities_for_deadline,quit_request):
    now=time.monotonic()
    remaining=[r for r in rows if (r['ProcessId'],r['CreationDate'],r['ExecutablePath']) in identities_for_deadline]
    ids=[identity[0] for identity in identities_for_deadline]
    identity_by_pid={r['ProcessId']:(r['CreationDate'],r['ExecutablePath']) for r in rows}
    identity_discrimination=[{'pid':identity[0],'expected_birth':identity[1],'expected_executable':identity[2],'current':identity_by_pid.get(identity[0]),'classification':'same_owned_birth' if identity_by_pid.get(identity[0])==(identity[1],identity[2]) else ('PID_REUSED' if identity[0] in identity_by_pid else 'ABSENT')} for identity in identities_for_deadline]
    code='$taskOwnedIds=@('+','.join(str(v) for v in ids)+'); @(Get-NetTCPConnection -ErrorAction SilentlyContinue | Where-Object {$_.OwningProcess -in $taskOwnedIds}) | Select-Object LocalAddress,LocalPort,State,OwningProcess | ConvertTo-Json -Depth 3 -Compress'
    endpoint_proc=subprocess.run(['powershell','-NoProfile','-Command',code],capture_output=True,text=True,timeout=5)
    if endpoint_proc.returncode:raise RuntimeError('QA_TEST_ERROR owned endpoint observation: '+endpoint_proc.stderr)
    endpoints=json.loads(endpoint_proc.stdout) if endpoint_proc.stdout.strip() else []
    if isinstance(endpoints,dict):endpoints=[endpoints]
    completion=time.monotonic()
    possible_owned_endpoints=[e for e in endpoints if identity_by_pid.get(e['OwningProcess'])==next((identity[1:] for identity in identities_for_deadline if identity[0]==e['OwningProcess']),None)]
    ambiguous_endpoints=[e for e in endpoints if e['OwningProcess'] not in identity_by_pid]
    sample={'quit_elapsed_seconds':completion-quit_request['monotonic'],'sample_begin_monotonic':now,'post_endpoint_query_monotonic':completion,'actual_poll':proc.poll(),'remaining_owned':remaining,'queried_all_observed_owned_ids':ids,'identity_discrimination':identity_discrimination,'all_queried_endpoint_rows':endpoints,'owned_endpoints':possible_owned_endpoints,'ambiguous_endpoints':ambiguous_endpoints}
    return sample

def main():
    # Root independently supplied trusted literals; no candidate digest/default.
    expected_digest='b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8'
    tier1_path=HERE.parent/'tier1_moving_anchor_summary.json'
    tier1=json.loads(tier1_path.read_text(encoding='utf-8'))
    assert tier1['status']=='PASS' and tier1['gate_result']=='PRE_QA_READY'
    assert tier1['gate_required_count']==161 and tier1['expected_anchor_digest']==expected_digest
    assert tier1['source_checkpoint_matches'] is True
    if len(sys.argv)!=2:raise RuntimeError('Fresh Root161 readiness receipt required; no historical154 admission')
    root_gate_path=Path(sys.argv[1])
    root_gate=json.loads(root_gate_path.read_text(encoding='utf-8-sig'))
    assert root_gate['result']=='PRE_QA_READY' and len(root_gate['evidence'])==161 and not root_gate['failed_required_ids']
    assert root_gate['approved_anchor_digest']==expected_digest
    anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-moving-ego-anchor-override3-preqa-anchor.json')
    anchor_digest=hashlib.sha256(json.dumps(json.loads(anchor.read_text(encoding='utf-8-sig')),sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest()
    assert anchor_digest==expected_digest
    authority_path=HERE.parent.parent/'orchestrator/moving_anchor_authority.json'
    assert hashlib.sha256(authority_path.read_bytes()).hexdigest()=='e8dc205a4596437bbe714cf4e3e8a41ee98eaa22bb717ce43ee6f9aaaad432f0'
    expected_sources={'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py': '9f5f274dbf3a871bf681a6c48e2bdf6015ae0341d990aa1da74471b3fe68594c', 'tests/test_meta_xr_simulator.py': '42ffe414eb601f2f455271f5a5cc50af33482a37474e09207fc2178f50185316', 'tests/test_kit1103_migration.py': '434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621', 'docs/XR_META_SIMULATOR.md': 'd9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c', 'apps/kit1103/application_provenance.json': '2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151', 'apps/kit1103/llmpda.sim.kit': '2e1542554eb135f57d1302fda026b66251efc9d9bcade43c4f9edb0954e0137d', 'apps/kit1103/llmpda.sim.xr.kit': '55e8b93a223617bb5834f998c49ee8ebf403257763a3599ad5d188e19bf3fa55', 'tools/launch_kit1103.py': 'c9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb', 'tools/launch_meta_xr_simulator.py': '009f2634ddf4c3b2f0c6c0c4283dbf4bb7b4b96cc2b5da700f1c49bf679634ad'}
    assert len(expected_sources)==9 and all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected for path,expected in expected_sources.items())
    expected_local={'callback_snapshot.py': '2010c076cbd103ac6b72b78c078707f61fbbd8ea6c5dd6067468b3a185ddd9b7', 'carry_controls_readonly.py': '531c0206862dd91c03a67212991b8df5c7ffd6acf7b502cd2d25ce27a1fe9b0c', 'collect_identity.py': '8841480acbbe2228ddbf6767406f8a60c83f0967c2760b7672cd4720c0ff21ce', 'collect_layer.py': '612487382cea190e596dd50f8c0caaac439f2d616b95190c109b0a80ec864f46', 'collector.py': '0e3e945833dc5bf7379f679d5688d03dfbcf54d80524d24c009ae606297f6fc9', 'graph_readonly.py': 'fdfbb2c94e9e57b9369fa6586b7f78c35341146ecd9fddf6a45cd00635e0b70f', 'meta_visible_probe.py': '156bb0f2c5fc92403e04176b51745f30b785186165cc275d806680a15eb43deb', 'moving_source_readonly.py': '5be3cf46f4de479918a1b75e81e1d04d9ba9d5bbedfa198b6a343eea5b8ebd48', 'owner_process_path.py': 'f12167160230ea32daa5120cd34f81073192ede3dfbb63146a8af27c346b0aae', 'public_binding_receipt.json': 'e010bfd69282662f029663690abe5d1d61eba8cbb09c6f6b5c73354927a52b9b', 'public_exclusive_binding_r2.py': 'e151c6d3a9fa99faeccd351a3389b2ccf90b923cd2a26bf11095acaf099a74e4', 'reference_reuse_receipt.json': '15d89f80060af6e5a0c4acd5f3140ac98f48cdbf63ceceba25b886678e75f962', 'scale_readonly.py': '9fce99e88f0141e2f2287b99c1496e131530e5dd36b85490852f7c00ff7960fa', 'source_reader_selfcheck.py': '808b65a91f0397e2abe10cc9993becd9cedf29608583bcc16e9d0ebc0cadf0e9'}
    assert all((HERE/name).is_file() and hashlib.sha256((HERE/name).read_bytes()).hexdigest()==expected for name,expected in expected_local.items())
    root_gate_sha256=hashlib.sha256(root_gate_path.read_bytes()).hexdigest()
    assert tier1['root_gate_sha256']==root_gate_sha256
    tier1_sha256=hashlib.sha256(tier1_path.read_bytes()).hexdigest()
    run=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'-'+uuid.uuid4().hex
    out=HERE/'runs'/run;out.mkdir(parents=True)
    before=inventory();write(out/'processes_before.json',before)
    owner=[r for r in before if r['ProcessId']==27884]
    assert len(owner)==1 and Path(owner[0]['ExecutablePath']).resolve()==Path('D:/MetaXR/MetaXRSimulator.exe').resolve() and owner[0]['CreationDate']== '2026-10-03T18:34:44.0260680-07:00',owner
    assert not any(r['Name'].lower() in ('kit.exe','omniclienthub.exe') for r in before),'Preexisting Kit/Hub: stop before launch'
    runtime=launcher.validate_inputs(KIT,launcher.DEFAULT_RUNTIME_MANIFEST,ROOT/'scenes/highway_v4_interface.json')
    command=launcher.build_command(KIT,ROOT/'scenes/highway_v4_interface.json',migration_receipt=migration.DEFAULT_RECEIPT)
    command.extend(['--/log/file='+str(out/'kit_run.log'),'--/llmpdaTask3Qa/out='+str(out),'--exec',str(HERE/'meta_visible_probe.py')])
    shared_before=shared_profiles();write(out/'shared_profiles_before.json',shared_before)
    assert all(row['matches'] for row in shared_before),shared_before
    parent_env=os.environ.copy()
    env=launcher.build_child_environment(runtime,parent_env)
    assert os.environ.copy()==parent_env and env['OMNICLIENT_HUB_MODE']=='disabled'
    profile=migration.prepare_profile()  # actual launch boundary, never dry-run
    write(out/'profile_admission.json',{'path':str(profile),'marker_sha256':hashlib.sha256((profile/migration.PROFILE_MARKER).read_bytes()).hexdigest(),'marker':json.loads((profile/migration.PROFILE_MARKER).read_text()),'parent_unchanged':os.environ.copy()==parent_env})
    write(out/'launch.json',{'run_id':run,'argv':command,'owner_frontend_identity':owner[0],'root_readiness':str(root_gate_path),'root_gate_sha256':root_gate_sha256,'anchor_digest_independent':anchor_digest,'reused_predecessor_tier1_receipt':str(tier1_path),'reused_predecessor_tier1_sha256':tier1_sha256,'readiness_context':'UNCHANGED_CANDIDATE_CONTROLLED_DIAGNOSTIC; not successor acceptance or fresh gate execution','environment_overrides':{k:env[k] for k in ('OMNICLIENT_HUB_MODE','XR_RUNTIME_JSON')},
                           'parent_relevant_env':{k:parent_env.get(k) for k in ('XR_RUNTIME_JSON','OMNICLIENT_HUB_MODE')},
                           'utc':datetime.now(timezone.utc).isoformat()})
    write(HERE/'current_native_run.json',{'run_id':run,'out':str(out)})
    with (out/'kit_console.log').open('wb') as console:
        proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=console,stderr=subprocess.STDOUT,shell=False)
        wrapper={'run_id':run,'kit_pid':proc.pid,'termination_kind':'PENDING','forced_termination':False,'process_history':[]}
        write(out/'wrapper.json',wrapper)
        print(json.dumps({'run':run,'pid':proc.pid,'out':str(out)}),flush=True)
        start=time.monotonic();last_inventory=0;observed=set();meta_thread=None;identity_thread=None;layer_thread=None
        wrapper['owned_shutdown_samples']=[];quit_request=None;last_shutdown_sample=0;rows=before
        before_identities={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in before}
        while proc.poll() is None and time.monotonic()-start<420:
            if time.monotonic()-last_inventory>2:
                rows=inventory();owned_rows=[r for r in rows if r['ProcessId']==proc.pid and r['Name'].lower()=='kit.exe' and (r['ProcessId'],r['CreationDate'],r['ExecutablePath']) not in before_identities]
                from datetime import datetime as birth_parser
                for _ in range(4):
                    for r in rows:
                        identity=(r['ProcessId'],r['CreationDate'],r['ExecutablePath'])
                        if identity in before_identities or any(r is q for q in owned_rows):continue
                        if any(r['ParentProcessId']==parent['ProcessId'] and birth_parser.fromisoformat(r['CreationDate'])>=birth_parser.fromisoformat(parent['CreationDate']) for parent in owned_rows):owned_rows.append(r)
                for r in owned_rows:
                    identity=(r['ProcessId'],r['CreationDate'])
                    if identity not in observed:
                        wrapper['process_history'].append(r);observed.add(identity)
                write(out/'wrapper.json',wrapper);last_inventory=time.monotonic()
            if identity_thread is None and (out/'native_identity_ready.json').exists():
                ready=json.loads((out/'native_identity_ready.json').read_text())
                notice={'event':'ACTUAL_NATIVE_SESSION_READY','run_id':run,'kit_pid':proc.pid,'out':str(out),'utc':datetime.now(timezone.utc).isoformat(),'session_handle':ready['actual']['session_handle'],'xr_enabled':ready['actual']['xr_enabled'],'display_enabled':ready['actual']['display_enabled']}
                write(out/'session_notification.json',notice);print(json.dumps(notice),flush=True)
                identity_thread=threading.Thread(target=collect_identity,args=(out,),daemon=True);identity_thread.start()
            marker=out/'app_quit_call_begin.json'
            if quit_request is None and marker.exists():quit_request=json.loads(marker.read_text())
            if quit_request:
                # Conservative deadline starts at the tiny BEFORE-call marker; never extended.
                identities_for_deadline={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in wrapper['process_history']}
                if time.monotonic()-last_shutdown_sample>=.5:
                    rows=inventory();sample=shutdown_sample(proc,rows,identities_for_deadline,quit_request)
                    wrapper['owned_shutdown_samples'].append(sample);last_shutdown_sample=time.monotonic()
                    wrapper['all_owned_absent_within_30s']=sample['actual_poll']==0 and not sample['remaining_owned'] and not sample['owned_endpoints'] and not sample['ambiguous_endpoints'] and sample['quit_elapsed_seconds']<=30
                    write(out/'wrapper.json',wrapper)
                if time.monotonic()-quit_request['monotonic']>=30:
                    wrapper['shutdown_timeout']=not wrapper.get('all_owned_absent_within_30s',False);break
            time.sleep(0.3)
        wrapper.update(has_exited=proc.poll() is not None,process_exit_code=proc.poll(),termination_kind='NATURAL' if proc.poll() is not None else 'UNRESOLVED',elapsed_seconds=time.monotonic()-start)
        # Save actual Popen poll result before any fallible cleanup reader.
        write(out/'wrapper.json',wrapper)
        if quit_request is None and (out/'app_quit_call_begin.json').exists():quit_request=json.loads((out/'app_quit_call_begin.json').read_text())
        identities_for_deadline={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in wrapper['process_history']}
        if quit_request:
            while not wrapper.get('all_owned_absent_within_30s',False):
                rows=inventory();sample=shutdown_sample(proc,rows,identities_for_deadline,quit_request)
                wrapper['owned_shutdown_samples'].append(sample)
                wrapper['all_owned_absent_within_30s']=sample['actual_poll']==0 and not sample['remaining_owned'] and not sample['owned_endpoints'] and not sample['ambiguous_endpoints'] and sample['quit_elapsed_seconds']<=30
                write(out/'wrapper.json',wrapper)
                if wrapper['all_owned_absent_within_30s'] or sample['quit_elapsed_seconds']>=30:break
                time.sleep(min(.5,max(0,30-sample['quit_elapsed_seconds'])))
            wrapper['shutdown_timeout']=not wrapper['all_owned_absent_within_30s']
        else:
            wrapper['all_owned_absent_within_30s']=False
            wrapper['shutdown_deadline_observation']='NOT_CAPTURED: no actual-quit marker'
            rows=inventory()
        # Refresh actual poll after independent deadline observation; no inferred exit code.
        wrapper.update(has_exited=proc.poll() is not None,process_exit_code=proc.poll(),termination_kind='NATURAL' if proc.poll() is not None else 'UNRESOLVED')
        write(out/'wrapper.json',wrapper)
        try:
            shared_after=shared_profiles();write(out/'shared_profiles_after.json',shared_after)
            wrapper['shared_profile_rows_match']=all(row['scope_valid'] for row in shared_after)
        except Exception as exc:
            wrapper['shared_profile_rows_match']=False
            wrapper['shared_profile_collection_error']={'type':type(exc).__name__,'message':str(exc)}
        write(out/'processes_after.json',rows)
        identities={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in wrapper['process_history']}
        wrapper['remaining_owned']=[r for r in rows if (r['ProcessId'],r['CreationDate'],r['ExecutablePath']) in identities]
        wrapper['owner_meta_after']=[r for r in rows if r['ProcessId']==27884]
        wrapper['owner_meta_preserved']=wrapper['owner_meta_after']==owner
        wrapper['owner_public_path_readbacks']=OWNER_PATH_READS
        write(out/'wrapper.json',wrapper)
        if identity_thread is not None:
            identity_thread.join(timeout=26);wrapper['identity_collector_joined']=not identity_thread.is_alive()
        if layer_thread is not None:
            layer_thread.join(timeout=8);wrapper['layer_collector_joined']=not layer_thread.is_alive()
        else:wrapper['layer_collector_status']='NOT_EXECUTED: actual output/current endpoint not available'
        if meta_thread is not None:
            join_begin=time.monotonic();meta_thread.join(timeout=32)
            wrapper['meta_collector_completion']={'joined':not meta_thread.is_alive(),'join_seconds':time.monotonic()-join_begin,'completion_artifact':(out/'meta_collection_thread_completed.json').exists()}
        else: wrapper['meta_collector_completion']={'status':'NOT_EXECUTED: selected runtime native MP4 known unsupported; Root-supported contemporaneous frontend/compositor visual proof required'}
        write(out/'wrapper.json',wrapper)
        print(json.dumps({k:wrapper[k] for k in ('run_id','kit_pid','has_exited','process_exit_code','termination_kind','owner_meta_preserved')}),flush=True)
        return 0 if wrapper['has_exited'] and wrapper['process_exit_code']==0 and not wrapper['remaining_owned'] and wrapper['owner_meta_preserved'] and wrapper['shared_profile_rows_match'] and wrapper['all_owned_absent_within_30s'] else 1

if __name__=='__main__': raise SystemExit(main())


