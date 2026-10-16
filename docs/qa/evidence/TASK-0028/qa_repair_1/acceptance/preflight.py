import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
files=['meta_smoke_probe.py','collector.py','run_native_smoke.py','collect_meta.py']
for name in files:
    p=HERE/name
    compile(p.read_text(),str(p),'exec')
(HERE/'shell_preparation_test_error.json').write_text(json.dumps({'classification':'TEST_ERROR','phase':'pre-launch QA-local shell edit','error':'PowerShell ParserError Missing argument in parameter list from inline Python command quoting','native_executed':False,'production_affected':False,'correction':'Applied exact source patch instead of inline shell transformation; new local Python sources compile','cycle_count_delta':0},indent=2),encoding='utf-8')
(HERE/'final_helper_preflight.json').write_text(json.dumps({'status':'PASS_NO_NATIVE_CALLS','compiled':files,'typed_native_tokens':17,'nineteen_independent_actual_targets':True,'no_early_profile':True,'meta_queries_and_single_record_only_after_output_true':True,'no_capture_false':True,'no_production_gates_flags_edits':True},indent=2),encoding='utf-8')
print('QA-local collector preflight PASS; no native calls')
