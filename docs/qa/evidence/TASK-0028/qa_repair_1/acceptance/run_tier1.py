"""Independent initial Task3 offline QA; evidence-local, no native launch."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

EXPECTED_ANCHOR = '31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7'
ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-r1-preqa-anchor.json')
MANIFEST = ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
SNAPSHOT_SHA = '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
HEAD = '663bc46017d6ddff83acb283a8615e2e9c90b546'
KIT = 'D:/ov/kit-app-template/_build/windows-x86_64/release'

def write(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2), encoding='utf-8')

def hash_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def scope(output='scope_initial.json'):
    snap_path = ROOT/'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
    assert hash_file(snap_path) == SNAPSHOT_SHA, 'Task2 snapshot authority digest'
    snapshot = json.loads(snap_path.read_text())
    startup = json.loads((ROOT/'docs/qa/evidence/TASK-0027/orchestrator/startup_record.json').read_text())
    groups = {'task2': snapshot, 'protected': startup['protected_source_files'], 'unrelated': startup['preexisting_untracked_files']}
    assert {k:len(v) for k,v in groups.items()} == {'task2':896,'protected':74,'unrelated':303}
    rows=[]
    for group, values in groups.items():
        for row in values:
            current=hash_file(ROOT/row['path'])
            rows.append({'group':group,**row,'actual_sha256':current,'match':current==row['sha256']})
    source=[{'path':p,'sha256':s} for p,s in {'app_exts/llmpda.xr.meta_simulator/config/extension.toml': '9b787b87a22b8d071e07594f2b378cba41d1273fbe2e315f451ba0db56beac1a', 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/__init__.py': 'b0c44fe8207f61c26f9620707e93e5f69813d33d21ec8946ea14be0030b4f65f', 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py': '1263b0cb96e3e998a6fb3dcdd3cb777d2b50c107b0b1fd40393ce8cb3eee35ca', 'tools/launch_meta_xr_simulator.py': 'aa1c79762d62d6aeffd1af6768101bdf7d0e0f65ae8c8010cf7c10f1d089dad7', 'tests/test_meta_xr_simulator.py': '9de71da01b4c12bb897931920d5e93483154dc33bc23b9300e5dea50cf082a31', 'docs/XR_META_SIMULATOR.md': '6843b8b6a60751d64ad8a2cfcb27f1cb40b551cbde29d0f3144186a0dfb1316c'}.items()]
    for row in source:
        current=hash_file(ROOT/row['path'])
        rows.append({'group':'candidate',**row,'actual_sha256':current,'match':current==row['sha256']})
    branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    old_ref=subprocess.check_output(['git','rev-parse','xr/task-02-webxr-streaming'],cwd=ROOT,text=True).strip()
    report={'branch':branch,'head':head,'task2_ref':old_ref,'groups':{k:len(v) for k,v in groups.items()},'candidate':len(source),'rows':rows,'failed':[x['path'] for x in rows if not x['match']]}
    write(output,report)
    assert branch=='codex/xr-task-03-meta-xr-simulator' and head==HEAD and old_ref==HEAD
    assert not report['failed'], report['failed']

def main():
    scope()
    record=q.parse_pre_qa_manifest(MANIFEST)
    gate=q.run_pre_qa_gate(ROOT,record,approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED_ANCHOR)
    write('independent_pre_qa.json',gate)
    assert gate['result']=='PRE_QA_READY' and len(gate['evidence'])==105 and not gate['failed_required_ids']
    assert gate['approval_tuple']=={'task_id':'TASK-0028','task_revision':'xr-task-03-r1-meta-system-openxr','trust_design_revision':'xr-task-03-r1-meta-system-openxr','source_commit':HEAD,'researcher_approval_reference':'2026-10-02-researcher-start-xr-task3-meta-simulator'}
    checks=[
      ('applications',['tools/validate_applications.py']),
      ('project',['tools/validate_project.py']),
      ('usd',['tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),
      ('unit_discovery',['-m','unittest','discover','-s','tests','-v']),
      ('build_1',['tools/build_extension.py']),
      ('build_2',['tools/build_extension.py']),
      ('desktop_dry_run',['tools/launch_simulator.py','--kit-root',KIT,'--mode','desktop','--dry-run']),
      ('xr_dry_run',['tools/launch_simulator.py','--kit-root',KIT,'--mode','xr','--dry-run']),
      ('meta_dry_run',['tools/launch_meta_xr_simulator.py','--kit-root',KIT,'--dry-run']),
      ('meta_opt_in_dry_run',['tools/launch_meta_xr_simulator.py','--kit-root',KIT,'--start-viewing','--dry-run'])]
    results=[]
    for name,args in checks:
        started=time.monotonic()
        proc=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True,timeout=180)
        (OUT/(name+'.log')).write_text(proc.stdout+'\n'+proc.stderr,encoding='utf-8')
        result={'name':name,'argv':[sys.executable,*args],'exit':proc.returncode,'seconds':time.monotonic()-started}
        if name.startswith('build_'):
            result['zip_sha256']=hash_file(ROOT/'dist/llm_pda.simulator-0.8.0.zip')
        results.append(result)
        write('tier1_summary.json',{'status':'RUNNING' if proc.returncode==0 else 'FAIL','results':results})
        print(name,proc.returncode,flush=True)
        if proc.returncode!=0:
            return 1
    assert results[4]['zip_sha256']==results[5]['zip_sha256']=='584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4'
    assert 'Ran 366 tests' in (OUT/'unit_discovery.log').read_text()
    write('tier1_summary.json',{'status':'PASS','results':results,'native_runtime':'NOT_EXECUTED'})
    return 0

if __name__=='__main__':
    raise SystemExit(main())
