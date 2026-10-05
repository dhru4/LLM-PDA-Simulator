"""Evidence-only assessment and approved desktop-after helper preparation; no launch."""
import ast,difflib,hashlib,json,runpy
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
QA=Path(__file__).resolve().parent
BASE=QA/'candidate_initial_view_acceptance_1'
RUN=BASE/'runs/20261003T235207638953Z-49843779b6f24752b66ce4e53fc8d138'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf-8')
def main():
    module=runpy.run_path(str(BASE/'run_tier1_initial_view_pin1.py'))
    module['scope'].__globals__['OUT']=RUN
    module['scope']('scope_after_native.json')
    snapshot=json.loads((QA.parent/'prior_task3_snapshot.json').read_text())
    rows=[{'path':r['path'],'expected':r['sha256'],'actual':sha(Path(r['path']))} for r in snapshot['files']]
    assert len(rows)==787 and all(r['expected']==r['actual'] for r in rows)
    write(RUN/'prior787_after.json',{'count':len(rows),'mismatches':[],'rows':rows})
    n=json.loads((RUN/'native_evidence.json').read_text());w=json.loads((RUN/'wrapper.json').read_text())
    errors=[line for line in (RUN/'kit_run.log').read_text(encoding='utf-8',errors='replace').splitlines() if '[Error]' in line or '[Fatal]' in line or 'Traceback (most recent call last)' in line]
    write(RUN/'native_log_assessment.json',{'error_fatal_traceback_rows':errors,'result':'PASS' if not errors else 'FAIL','exception_patterns_added':False})
    assert not errors and not n['exceptions'] and all(c['passed'] for c in n['checks'])
    assert w['process_exit_code']==0 and w['all_owned_absent_within_30s'] and w['owner_meta_preserved']
    elapsed=n['native_disable_request']['monotonic']-n['activation_request']['monotonic']
    write(RUN/'scoped_smoke_result.json',{'signed_by':'Independent Omniverse QA Agent','result':'PASS','scope':'candidate initial-view color/source/lifecycle smoke only; not overall Task3 QA',
        'kit_pid':w['kit_pid'],'owned_births':len(w['process_history']),'natural_exit':w['process_exit_code'],
        'owned_absence_seconds':w['owned_shutdown_samples'][-1]['quit_elapsed_seconds'],'remaining_owned':w['remaining_owned'],
        'activation_to_stop_seconds':elapsed,'max50_met':elapsed<50,'stop_by45_met':elapsed<=45,
        'qa_method_error':'TEST_ERROR: repeated whole-source serialization and growing JSON writes delayed planned stop45; old evidence preserved; max50 met. No candidate timing/performance conclusion.',
        'automatic_meta_visual':'NOT_CAPTURED: active screenshot occluded; usable screenshot after stop',
        'owner_visual_observation':'owner_visible_observation.md: firsthand intermittent scene, warning continuity unresolved',
        'overall_task3':'NOT_APPROVED; remaining baseline/head/driver/reconnect/desktop-after checks unexecuted',
        'protected_source_prior_scope':'scope_after_native.json + prior787_after.json',
        'configuration_changes':False,'qa_teleport_calls':0})
    old=ROOT/'docs/qa/evidence/TASK-0028/qa_repair_3/acceptance'
    dest=QA/'desktop_after_initial_view_1';dest.mkdir(exist_ok=False)
    probe=old/'desktop_smoke_probe_owner_r5.py'
    (dest/probe.name).write_bytes(probe.read_bytes())
    original=(old/'run_desktop_smoke_owner_r8.py').read_text()
    current=(BASE/'run_meta_visible.py').read_text()
    revised=original.replace("HERE/'tier1_profile1_summary.json'","HERE.parent/'candidate_initial_view_acceptance_1/tier1_initial_view_pin1_summary.json'")
    revised=revised.replace("==141","==151").replace('2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0','c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa')
    admission=current[current.index("    if len(sys.argv)!=2"):current.index("    tier1_sha256=")]
    revised=revised.replace("    tier1_sha256=",admission+"    tier1_sha256=",1)
    revised=revised.replace("        start=time.monotonic();last_inventory=0;observed=set()","        start=time.monotonic();last_inventory=0;observed=set()\n        before_identities={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in before}")
    start=revised.index("                rows=inventory();owned={proc.pid}")
    end=revised.index("                write(out/'wrapper.json',wrapper);last_inventory",start)
    actual=current[current.index("                rows=inventory();owned_rows="):current.index("                write(out/'wrapper.json',wrapper);last_inventory")]
    revised=revised[:start]+actual+revised[end:]
    (dest/'run_desktop_after.py').write_text(revised,encoding='utf-8')
    (dest/'run_desktop_after.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),revised.splitlines(True),fromfile=str(old/'run_desktop_smoke_owner_r8.py'),tofile='run_desktop_after.py')),encoding='utf-8')
    ast.parse(revised);ast.parse(probe.read_text())
    write(dest/'preparation_checkpoint.json',{'prepared_no_launch':True,'base_wrapper_sha256':sha(old/'run_desktop_smoke_owner_r8.py'),'probe_unchanged_sha256':sha(probe),'new_wrapper_sha256':sha(dest/'run_desktop_after.py'),'ast':'PASS','root_gate_required':151,'expected_digest':'c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa','changes':'receipt/anchor/readiness admission and previously reviewed chronological owned-birth observer only'})
    print(json.dumps({'smoke_scoped':'PASS','stop_seconds':elapsed,'desktop_preparation':str(dest),'checkpoint':json.loads((dest/'preparation_checkpoint.json').read_text())}))
if __name__=='__main__':main()
