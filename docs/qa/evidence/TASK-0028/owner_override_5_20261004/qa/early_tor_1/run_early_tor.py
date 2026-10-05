"""Task3 launcher observer. Does not change native rendering/configuration."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
from owner_process_path import read_path
OWNER_PATH_READS=[]

ROOT=Path('D:/ov/LLM-PDA-Simulator')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import launch_kit1103 as launcher
migration=launcher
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
    expected_digest='b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533'
    tier1_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004/qa/tier1_desktop_routing_summary.json'
    tier1=json.loads(tier1_path.read_text(encoding='utf-8'))
    assert tier1['status']=='PASS' and tier1['gate_result']=='PRE_QA_READY'
    assert tier1['gate_required_count']==168 and tier1['expected_anchor_digest']==expected_digest
    assert tier1['source_checkpoint_matches'] is True
    if len(sys.argv)!=5:raise RuntimeError('Root168 receipt, Root diagnostic authority path, independently supplied authority SHA and explicit four indices required')
    indices=json.loads(sys.argv[4]);assert indices==[0,1,2,3]
    diagnostic_authority_path=Path(sys.argv[2]);expected_diagnostic_authority_sha=sys.argv[3]
    assert len(expected_diagnostic_authority_sha)==64 and hashlib.sha256(diagnostic_authority_path.read_bytes()).hexdigest()==expected_diagnostic_authority_sha
    diagnostic_authority=json.loads(diagnostic_authority_path.read_text(encoding='utf-8'))
    assert diagnostic_authority['result']=='READY_FOR_FOCUSED_QA' and diagnostic_authority['production_readiness']=='PASS_REUSED' and diagnostic_authority['case_indices']==indices
    root_gate_path=Path(sys.argv[1])
    root_gate=json.loads(root_gate_path.read_text(encoding='utf-8-sig'))
    assert root_gate['result']=='PRE_QA_READY' and len(root_gate['evidence'])==168 and not root_gate['failed_required_ids']
    assert root_gate['approved_anchor_digest']==expected_digest
    assert root_gate['candidate_obligation_digest']=='d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47'
    assert root_gate['execution']['actual_harness_execution'] is True
    expected_root_gate=ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004/orchestrator/pre_qa_desktop_routing_2.json'
    assert root_gate_path.resolve()==expected_root_gate.resolve()
    anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-desktop-routing-override4-preqa-anchor.json')
    anchor_digest=hashlib.sha256(json.dumps(json.loads(anchor.read_text(encoding='utf-8-sig')),sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest()
    assert anchor_digest==expected_digest
    approval_tuple={'task_id':'TASK-0028','task_revision':'xr-task-03-desktop-routing-override4','trust_design_revision':'xr-task-03-desktop-routing-override4','source_commit':'663bc46017d6ddff83acb283a8615e2e9c90b546','researcher_approval_reference':'2026-10-04-researcher-approved-xr-task3-extra-cycle-4'}
    approved=json.loads(anchor.read_text(encoding='utf-8-sig'))
    assert {key:approved[key] for key in approval_tuple}==approval_tuple
    sys.path.insert(0,str(ROOT))
    from tools.qa.qa_harness import parse_pre_qa_manifest,pre_qa_obligation_digest
    frozen=parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
    assert frozen['obligations']==approved['obligations']
    assert pre_qa_obligation_digest(frozen)=='d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47'
    authority_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004/orchestrator/desktop_routing_authority.json'
    assert hashlib.sha256(authority_path.read_bytes()).hexdigest()=='9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2'
    expected_sources={'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py': '9f5f274dbf3a871bf681a6c48e2bdf6015ae0341d990aa1da74471b3fe68594c', 'tests/test_meta_xr_simulator.py': '42ffe414eb601f2f455271f5a5cc50af33482a37474e09207fc2178f50185316', 'tests/test_kit1103_migration.py': 'abda9a736e341238918e26fa4bf994658205f4fb70329cccd4da85c43694a902', 'docs/XR_META_SIMULATOR.md': 'cebe0c3de5f91dfb68c8f92aa17ccdf56c7282da6689b9995c0003ae0e39b0fc', 'apps/kit1103/application_provenance.json': '2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151', 'apps/kit1103/llmpda.sim.kit': '2e1542554eb135f57d1302fda026b66251efc9d9bcade43c4f9edb0954e0137d', 'apps/kit1103/llmpda.sim.xr.kit': '55e8b93a223617bb5834f998c49ee8ebf403257763a3599ad5d188e19bf3fa55', 'tools/launch_kit1103.py': 'edbf77ac80c6ad1f5dde727718d6bc511d2ab64cd43523d224407d02c6e1f9de', 'tools/launch_meta_xr_simulator.py': '009f2634ddf4c3b2f0c6c0c4283dbf4bb7b4b96cc2b5da700f1c49bf679634ad'}
    assert len(expected_sources)==9 and all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected for path,expected in expected_sources.items())
    expected_local={'carry_controls_readonly.py': '531c0206862dd91c03a67212991b8df5c7ffd6acf7b502cd2d25ce27a1fe9b0c', 'callback_snapshot.py': '2010c076cbd103ac6b72b78c078707f61fbbd8ea6c5dd6067468b3a185ddd9b7', 'graph_readonly.py': 'fdfbb2c94e9e57b9369fa6586b7f78c35341146ecd9fddf6a45cd00635e0b70f', 'public_exclusive_binding_r2.py': 'e151c6d3a9fa99faeccd351a3389b2ccf90b923cd2a26bf11095acaf099a74e4', 'public_binding_receipt.json': 'e010bfd69282662f029663690abe5d1d61eba8cbb09c6f6b5c73354927a52b9b', 'owner_process_path.py': 'f12167160230ea32daa5120cd34f81073192ede3dfbb63146a8af27c346b0aae', 'early_tor_probe.py': 'c748e3315ad5db695428d5a1a524f3f971c02a2872c3e9f315d73bb1efcf901b', 'early_tor_semantics.py': '0eb58cf3c3fb58c1b7b1fb8fa03c97ae4d4c94fd51e42ab32e9f10ca134a2cb0', 'early_tor_fixture.json': '4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2', 'early_tor_fixture_receipt.json': '3706bb1ae655bbead46c29a58be21e4195f296a5577ff9d5df2543283d15267e'}
    assert all((HERE/name).is_file() and hashlib.sha256((HERE/name).read_bytes()).hexdigest()==expected for name,expected in expected_local.items())
    authority_files=diagnostic_authority['prepared_files']
    assert set(authority_files)==set(expected_local)|{Path(__file__).name}
    assert all(authority_files[n]==h for n,h in expected_local.items())
    assert authority_files[Path(__file__).name]==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    assert diagnostic_authority['production_anchor_canonical']==expected_digest
    assert diagnostic_authority['production_gate_sha256']==hashlib.sha256(root_gate_path.read_bytes()).hexdigest()
    assert diagnostic_authority['source_pins']==expected_sources
    root_gate_sha256=hashlib.sha256(root_gate_path.read_bytes()).hexdigest()
    assert tier1['root_gate_sha256']==root_gate_sha256
    tier1_sha256=hashlib.sha256(tier1_path.read_bytes()).hexdigest()
    run=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'-'+uuid.uuid4().hex
    out=HERE/'runs'/run;out.mkdir(parents=True)
    before=inventory();write(out/'processes_before.json',before)
    owner=[r for r in before if r['ProcessId']==27884]
    assert len(owner)==1 and Path(owner[0]['ExecutablePath']).resolve()==Path('D:/MetaXR/MetaXRSimulator.exe').resolve() and owner[0]['CreationDate']== '2026-10-03T18:34:44.0260680-07:00',owner
    assert not any(r['Name'].lower() in ('kit.exe','omniclienthub.exe') for r in before),'Preexisting Kit/Hub: stop before launch'
    command=launcher.build_command(KIT)
    command.extend(['--/log/file='+str(out/'kit_run.log'),'--/llmpdaTask3Qa/out='+str(out),'--/llmpdaTask3Qa/caseIndices='+json.dumps(indices),'--exec',str(HERE/'early_tor_probe.py')])
    shared_before=shared_profiles();write(out/'shared_profiles_before.json',shared_before)
    assert all(row['matches'] for row in shared_before),shared_before
    parent_env=os.environ.copy()
    env=launcher.build_child_environment(parent_env)
    assert os.environ.copy()==parent_env and env['OMNICLIENT_HUB_MODE']=='disabled'
    profile=migration.prepare_profile()  # actual launch boundary, never dry-run
    write(out/'profile_admission.json',{'path':str(profile),'marker_sha256':hashlib.sha256((profile/migration.PROFILE_MARKER).read_bytes()).hexdigest(),'marker':json.loads((profile/migration.PROFILE_MARKER).read_text()),'parent_unchanged':os.environ.copy()==parent_env})
    write(out/'launch.json',{'run_id':run,'argv':command,'owner_frontend_identity':owner[0],'root_readiness':str(root_gate_path),'root_gate_sha256':root_gate_sha256,'anchor_digest_independent':anchor_digest,'reused_tier1_receipt':str(tier1_path),'reused_tier1_sha256':tier1_sha256,'diagnostic_authority':str(diagnostic_authority_path),'diagnostic_authority_sha256_independent':expected_diagnostic_authority_sha,'readiness_context':'FOCUSED_EARLY_TOR_HMI; production168 readiness/offline reused exactly; separate Root diagnostic fixture authority; no prior campaign replay','environment_overrides':{k:env[k] for k in ('OMNICLIENT_HUB_MODE',)},
                           'parent_relevant_env':{k:parent_env.get(k) for k in ('XR_RUNTIME_JSON','OMNICLIENT_HUB_MODE')},
                           'utc':datetime.now(timezone.utc).isoformat()})
    write(HERE/'current_native_run.json',{'run_id':run,'out':str(out)})
    with (out/'kit_console.log').open('wb') as console:
        proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=console,stderr=subprocess.STDOUT,shell=False)
        wrapper={'run_id':run,'kit_pid':proc.pid,'termination_kind':'PENDING','forced_termination':False,'process_history':[]}
        write(out/'wrapper.json',wrapper)
        print(json.dumps({'run':run,'pid':proc.pid,'out':str(out)}),flush=True)
        start=time.monotonic();last_inventory=0;observed=set()
        wrapper['owned_shutdown_samples']=[];quit_request=None;last_shutdown_sample=0;rows=before
        before_identities={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in before}
        while proc.poll() is None and time.monotonic()-start<330:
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
        print(json.dumps({k:wrapper[k] for k in ('run_id','kit_pid','has_exited','process_exit_code','termination_kind','owner_meta_preserved')}),flush=True)
        return 0 if wrapper['has_exited'] and wrapper['process_exit_code']==0 and not wrapper['remaining_owned'] and wrapper['owner_meta_preserved'] and wrapper['shared_profile_rows_match'] and wrapper['all_owned_absent_within_30s'] else 1

if __name__=='__main__': raise SystemExit(main())


