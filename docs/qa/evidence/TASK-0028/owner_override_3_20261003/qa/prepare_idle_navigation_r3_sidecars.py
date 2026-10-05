"""File-only packaging correction; unchanged diagnostic2 native code."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

BASE=Path(__file__).resolve().parent
OLD=BASE/'idle_navigation_diagnostic_2'
ORIGINAL=BASE/'idle_navigation_diagnostic_1'
NEW=BASE/'idle_navigation_diagnostic_3'
RUN=OLD/'runs/20261004T045319235399Z-af4004de7b3a45bc8171c1dd2118ab48'
native=json.loads((RUN/'native_evidence.json').read_text(encoding='utf-8'))
wrapper=json.loads((RUN/'wrapper.json').read_text(encoding='utf-8'))
samples=wrapper['owned_shutdown_samples']
first=next((r for r in samples if not r['remaining_owned'] and not r['owned_endpoints'] and not r['ambiguous_endpoints']),None)
signed={'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),
    'collection_result':'FAIL_QA_TEST_ERROR','classification':'QA_PACKAGING_TEST_ERROR',
    'first_error':native['exceptions'][0],
    'phase_test':'NOT_EXECUTED_BEFORE_FACTORY_OR_XR','project_defect_established':False,
    'natural_exit':wrapper['process_exit_code'],'forced':wrapper['forced_termination'],
    'first_actual_owned_absence':{k:first[k] for k in ('quit_elapsed_seconds','actual_poll','post_endpoint_query_monotonic')} if first else None,
    'raw_exit0_combined_flag':wrapper['all_owned_absent_within_30s'],
    'owner_meta_preserved':wrapper['owner_meta_preserved'],
    'full_task_acceptance':'NOT_ISSUED','repair_cycle_cost':0}
(RUN/'signed_diagnostic_result.json').write_text(json.dumps(signed,indent=2),encoding='utf-8')
(RUN/'qa_diagnostic_report.md').write_text(
    'Diagnostic2 collection FAIL / QA_PACKAGING_TEST_ERROR.\n\n'
    'FileNotFoundError for public_binding_receipt.json occurred before factory/XR activation. '
    'No event binding, navigation mechanism or carry criterion was exercised; no project defect or repair-cycle cost. '
    'Used files and original runtime/cleanup records remain unchanged. '
    f'Natural assertion exit {wrapper["process_exit_code"]}; forced termination {wrapper["forced_termination"]}; '
    f'first independently observed exact owned process/endpoint absence {first["quit_elapsed_seconds"]:.3f}s. '
    'The raw failed combined exit0/shutdown flag remains, separately from actual disappearance. '
    f'Owner Meta preserved {wrapper["owner_meta_preserved"]}.\n\n'
    f'Signed Independent Omniverse QA Agent /root/qa, {signed["utc"]}.\n',encoding='utf-8')

NEW.mkdir(exist_ok=False)
prior=json.loads((OLD/'preparation_checkpoint.json').read_text(encoding='utf-8'))
for row in prior['files']:
    path=Path(row['path']);assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    shutil.copyfile(path,NEW/path.name)
required_sidecars=('public_binding_receipt.json','reference_reuse_receipt.json')
receipt=[]
for name in required_sidecars:
    source=ORIGINAL/name
    assert source.is_file()
    shutil.copyfile(source,NEW/name)
    receipt.append({'name':name,'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'destination_sha256':hashlib.sha256((NEW/name).read_bytes()).hexdigest(),
        'omitted_from_diagnostic2':not (OLD/name).exists()})
binding=json.loads((NEW/'public_binding_receipt.json').read_text(encoding='utf-8'))
reference=json.loads((NEW/'reference_reuse_receipt.json').read_text(encoding='utf-8'))
external=[]
for name,row in binding['sources'].items():
    path=Path(row['path']);actual=hashlib.sha256(path.read_bytes()).hexdigest()
    assert actual==row['sha256']
    external.append({'name':name,'path':str(path),'sha256':actual,'exists':True})
for key in ('reference_prepared','reference_running','reference_samples'):
    row=reference[key];path=Path(row['path']);actual=hashlib.sha256(path.read_bytes()).hexdigest()
    assert actual==row['sha256']
    external.append({'name':key,'path':str(path),'sha256':actual,'exists':True})
for path in NEW.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'),filename=str(path))
files=[{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(NEW.iterdir()) if path.suffix in ('.py','.json')]
cp={**prior,'files':files,'source_reuse_receipt':str(NEW/'reference_reuse_receipt.json'),
    'launch_command':[prior['launch_command'][0],'-B',str(NEW/'run_meta_visible.py'),prior['launch_command'][3]],
    'predecessor_signed_result':str(RUN/'signed_diagnostic_result.json'),
    'packaging_correction':receipt,'external_dependencies_preflight':external,
    'native_code_change':'NONE: probe/helper/wrapper byte-identical to diagnostic2 approved hashes',
    'native_launch':'HOLD_ROOT_EXACT_RETRY_REVIEW'}
(NEW/'preparation_checkpoint.json').write_text(json.dumps(cp,indent=2),encoding='utf-8')
print(json.dumps({'status':'PREPARATION_ONLY_CODE_IDENTICAL_AST_AND_SIDECARS_PASS','sidecars':receipt,
    'first_actual_owned_absence_seconds':first['quit_elapsed_seconds'],'owner_preserved':wrapper['owner_meta_preserved']}))
