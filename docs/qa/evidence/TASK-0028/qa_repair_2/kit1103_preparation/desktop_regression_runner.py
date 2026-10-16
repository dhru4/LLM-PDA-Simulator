"""Unexecuted preparation: build a launch only from independently pinned phaseB receipt.

No default runtime path, legacy exceptions or automatic launch. Exact public
owner binding/entry and supplemental gate are unresolved at preparation time.
"""
import hashlib,json
from pathlib import Path

def prepare_launch(receipt_path,expected_receipt_sha256,gate_path,expected_gate_sha256,out):
    def read_pinned(path,digest):
        path=Path(path)
        if not isinstance(digest,str) or len(digest)!=64 or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Independent Root receipt/gate digest missing or mismatched')
        return json.loads(path.read_text(encoding='utf-8'))
    receipt=read_pinned(receipt_path,expected_receipt_sha256)
    gate=read_pinned(gate_path,expected_gate_sha256)
    if gate.get('result')!='PRE_QA_READY' or gate.get('failed_required_ids'):
        raise RuntimeError('Fresh migration supplemental readiness is not proved')
    if not receipt.get('reviewed_phaseB') or not receipt.get('owner_binding_approved'):
        raise RuntimeError('PhaseB exact runtime or sole-owner binding still pending')
    if receipt.get('native_execution_dispatched') is not True:
        raise RuntimeError('Preparation cannot authorize execution')
    argv=receipt['exact_desktop_base_argv']
    if not isinstance(argv,list) or not argv or any(not isinstance(x,str) for x in argv):
        raise RuntimeError('Missing exact reviewed desktop argv')
    for path,expected in receipt['runtime_artifact_hashes'].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=expected:
            raise RuntimeError('Changed runtime artifact: '+path)
    entry=Path(receipt['approved_qa_entry'])
    if not entry.is_file():raise RuntimeError('Approved live-owner entry does not exist')
    # Caller must preserve exact base flags/environment and add QA-only evidence
    # args from an explicit reviewed receipt. No --no-window/render/Eco overrides.
    return {'argv':argv+receipt['exact_qa_evidence_args'],'env_overrides':receipt['approved_child_environment'],
            'out':str(out),'natural_exit_seconds':30,'force_kill_allowed_as_pass':False,
            'exception_policy':'strict; old110.2 exceptions do not apply automatically',
            'owner_meta':'preserve exact current approved birth/executable identity'}

if __name__=='__main__':
    raise SystemExit('PREPARATION ONLY: no execution before reviewed phaseB + fresh supplemental gate + Root dispatch')
