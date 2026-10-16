"""Preparation only: no historical Tier1 PASS reuse for native admission."""
from pathlib import Path
import ast,json,difflib,hashlib
HERE=Path(__file__).resolve().parent
old=(HERE/'run_desktop_smoke_qa1_r4.py').read_text()
prior="    assert json.loads((HERE/'tier1_summary.json').read_text())['status']=='PASS'"
fresh="""    tier1_path=HERE/'tier1_qa1_summary.json'
    tier1=json.loads(tier1_path.read_text(encoding='utf-8'))
    assert tier1['status']=='PASS' and tier1['gate_result']=='PRE_QA_READY'
    assert tier1['gate_required_count']==136
    assert tier1['expected_anchor_digest']=='85bf0b54455ef68012c7957690b506f731a1c181e0a26f99672f0168d9498124'
    assert tier1['source_checkpoint_matches'] is True
    tier1_sha256=hashlib.sha256(tier1_path.read_bytes()).hexdigest()"""
assert old.count(prior)==1
new=old.replace(prior,fresh,1)
new=new.replace("write(out/'launch.json',{'run_id':run,'argv':command,", "write(out/'launch.json',{'run_id':run,'argv':command,'fresh_tier1_receipt':str(tier1_path),'fresh_tier1_sha256':tier1_sha256,")
ast.parse(new)
(HERE/'run_desktop_smoke_qa1_r5.py').write_text(new,encoding='utf-8')
(HERE/'run_desktop_smoke_qa1_r5.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved/run_desktop_smoke_qa1_r4.py',tofile='run_desktop_smoke_qa1_r5.py')),encoding='utf-8')
(HERE/'qa1_fresh_receipt_admission_ready.json').write_text(json.dumps({'status':'PREPARED_NOT_EXECUTED','wrapper':'run_desktop_smoke_qa1_r5.py','wrapper_sha256':hashlib.sha256(new.encode()).hexdigest(),'fresh_required_receipt':'tier1_qa1_summary.json (does not exist until fresh independent run)','historical_receipt':'tier1_summary.json preserved, cannot authorize launch','external_expected_digest':'85bf0b54455ef68012c7957690b506f731a1c181e0a26f99672f0168d9498124','obligations':136,'readiness_or_future_anchor_change':'Must receive fresh Root dispatch and independently rerun successor gate/checks; if anchor changes new explicit helper revision required, no candidate-derived default','syntax_ast':True},indent=2),encoding='utf-8')
