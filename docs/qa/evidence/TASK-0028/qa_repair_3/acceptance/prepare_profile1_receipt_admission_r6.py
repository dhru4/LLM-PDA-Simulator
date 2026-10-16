"""Successor141 preparation only, independently supplied trust literal."""
from pathlib import Path
import ast,json,difflib,hashlib
HERE=Path(__file__).resolve().parent
OLD_DIGEST='85bf0b54455ef68012c7957690b506f731a1c181e0a26f99672f0168d9498124'
EXPECTED='2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0'
old=(HERE/'run_desktop_smoke_qa1_r5.py').read_text(encoding='utf-8')
assert old.count(OLD_DIGEST)==1 and old.count("tier1['gate_required_count']==136")==1
new=old.replace(OLD_DIGEST,EXPECTED).replace("tier1['gate_required_count']==136","tier1['gate_required_count']==141").replace('tier1_qa1_summary.json','tier1_profile1_summary.json')
ast.parse(new)
(HERE/'run_desktop_smoke_profile1_r6.py').write_text(new,encoding='utf-8')
(HERE/'run_desktop_smoke_profile1_r6.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved/run_desktop_smoke_qa1_r5.py',tofile='run_desktop_smoke_profile1_r6.py')),encoding='utf-8')
(HERE/'profile1_receipt_admission_ready.json').write_text(json.dumps({'status':'PREPARED_NOT_EXECUTED','wrapper':'run_desktop_smoke_profile1_r6.py','wrapper_sha256':hashlib.sha256(new.encode()).hexdigest(),'probe':'desktop_smoke_probe_qa1_r3.py','fresh_required_receipt':'tier1_profile1_summary.json','required_obligations':141,'external_anchor':'C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-kit1103-profile1-preqa-anchor.json','independent_expected_canonical_digest':EXPECTED,'root_profile_admission_authority_sha256':'c565b3048f06b9a355129b53d4f14ca7fdbed72dbc20078971a0f255dff5bd57','proposed_provenance_sha256':'2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151','authority_scope':'ONLYtwo expected directory mountpoint junctions; no ordinary copies, generic reparse waiver or app/adapter/science change','preserved_prior_receipts':'all old receipt/helper/history files unchanged','native_errors_and_cleanup':'unwaived, fresh baseline-first execution awaits Root PRE_QA_READY and dispatch','project_cycle':'same3/3 PreQA return; no candidate verdict'},indent=2),encoding='utf-8')
