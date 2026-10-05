"""File-only QA preparation. No candidate/native test or launch."""
from pathlib import Path
import ast,hashlib,json,shutil,difflib
ROOT=Path('D:/ov/LLM-PDA-Simulator')
QA=ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa'
OLD=QA/'submission_diagnostic_1';NEW=QA/'candidate_initial_view_acceptance_1'
NEW.mkdir(exist_ok=False)
for name in ('meta_visible_probe.py','run_meta_visible.py','collector.py','graph_readonly.py'):
    shutil.copyfile(OLD/name,NEW/name)
shutil.copyfile(QA/'initial_view_diagnostic_1/collect_identity.py',NEW/'collect_identity.py')
p=NEW/'meta_visible_probe.py';s=p.read_text()
s=s.replace("        check('task2_not_enabled'", "        check('fresh_candidate_initial_counts_zero',all(owner.get_status()[k]==0 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and owner.get_status()['output_confirmed'] is False,owner.get_status())\n        check('task2_not_enabled'",1)
s=s.replace("            check('public_candidate_no_runtime_cleanup_error'", "            status=owner.get_status()\n            check('candidate_no_duplicate_initialization',all(type(status[k]) is int and 0<=status[k]<=1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),status)\n            check('output_confirmation_requires_single_initial_view',status['output_confirmed'] is False or (status['output_confirmed'] is True and all(status[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count'))),status)\n            check('public_candidate_no_runtime_cleanup_error'",1)
s=s.replace("and owner.get_status()['calibration_count']==1 and not STATE['capture_requests']", "and all(owner.get_status()[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and owner.get_status()['output_confirmed'] is True and not STATE['capture_requests']")
s=s.replace("        if not STATE['capture_requests']:raise AssertionError('actual_native_output_and_calibration')", "        check('candidate_owned_initial_view_and_confirmed_output',all(owner.get_status()[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and owner.get_status()['output_confirmed'] is True,owner.get_status())\n        if not STATE['capture_requests']:raise AssertionError('actual_native_output_and_calibration')")
s=s.replace("'PASS_DIAGNOSTIC_NATIVE_PENDING_REAL_MEDIA_REVIEW'", "'NATIVE_SMOKE_PASS_PENDING_META_VISUAL_AND_REMAINING_ACCEPTANCE'")
s=s.replace('QA bounded Meta VR Glasses comparison end','QA bounded candidate initial-view smoke end')
p.write_text(s,encoding='utf-8')
p=NEW/'run_meta_visible.py';s=p.read_text()
s=s.replace('from collect_meta import collect\n','')
s=s.replace("ROOT/'docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/tier1_profile1_summary.json'", "HERE/'tier1_initial_view_summary.json'")
s=s.replace("tier1['gate_required_count']==141", "tier1['gate_required_count']==150")
s=s.replace('2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0','e67249dec1d4165bdd1decd58a48540d07321b71de1ef91b2a154fe0017fbb01')
s=s.replace("root_gate_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/pre_qa_diagnostic_elevated.json'", "if len(sys.argv)!=2:raise RuntimeError('Fresh Root readiness path must be supplied by dispatch')\n    root_gate_path=Path(sys.argv[1])")
s=s.replace("len(root_gate['evidence'])==141", "len(root_gate['evidence'])==150")
s=s.replace('xr-task-03-kit1103-profile1-preqa-anchor.json','xr-task-03-initial-view-override1-preqa-anchor.json')
a=s.index("            if meta_thread is None and (out/'native_display_ready.json').exists():")
b=s.index("            evidence_path=out/'native_evidence.json'",a)
s=s[:a]+s[b:]
s=s.replace('identity_thread.join(timeout=50)','identity_thread.join(timeout=10)')
s=s.replace("else: wrapper['meta_collector_completion']={'status':'NOT_STARTED: native display-ready marker unavailable'}", "else: wrapper['meta_collector_completion']={'status':'NOT_EXECUTED: selected runtime native MP4 known unsupported; Root-supported contemporaneous frontend/compositor visual proof required'}")
p.write_text(s,encoding='utf-8')
rows=[]
for p in NEW.glob('*.py'):
    tree=ast.parse(p.read_text())
    forbidden=[n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute) and n.attr in ('schedule_teleport_to_view','schedule_set_stage_anchor','detach_stage_anchor')]
    assert not forbidden,(p,forbidden)
    assert 'initial_view_observer' not in p.read_text()
    rows.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for name in ('meta_visible_probe.py','run_meta_visible.py'):
    (NEW/(name+'.diff')).write_text(''.join(difflib.unified_diff((OLD/name).read_text().splitlines(True),(NEW/name).read_text().splitlines(True),fromfile='preserved_submission/'+name,tofile='new_candidate_QA/'+name)),encoding='utf-8')
(NEW/'preparation.json').write_text(json.dumps({'status':'PREPARED_NOT_EXECUTED_WAIT_IMPLEMENTATION_AND_ROOT_GATE','files':rows,'required_obligations':150,'trusted_canonical_anchor_SHA256':'e67249dec1d4165bdd1decd58a48540d07321b71de1ef91b2a154fe0017fbb01','QA_native_view_setter_calls':0,'unsupported_MP4_retry_calls':0,'candidate_count_requirements':['initial_view_attempt_count=1','initial_view_count=1','calibration_count=1','output_confirmed=True'],'next_launch_command':['C:/Users/Dhru/AppData/Local/Programs/Python/Python312/python.exe','-B',str(NEW/'run_meta_visible.py'),'<fresh Root readiness path from dispatch>'],'not_authorized_yet':['Tier1 candidate execution','native launch','Meta or head input']},indent=2),encoding='utf-8')
print(json.dumps({'status':'PREPARED_NOT_EXECUTED','files':rows},indent=2))
