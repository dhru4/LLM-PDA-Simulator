"""Task-local owner exception assessment. Never modifies the strict wrapper verdict."""
import copy,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
APPROVAL=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0025/environment_resumption/owner_approved_baseline_exception/owner_approval.json')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def norm(line):
 return re.sub(r'0x[0-9A-Fa-f]+','<object-address>',re.sub(r'^\d{4}-\d{2}-\d{2}T\S+ \[[\d,]+ms\] ','',line)).replace('\\','/')
def evaluate(log,wrapper,observer,facts,approval=None):
 approval=approval or read(APPROVAL); failures=[]; matches=[]
 def require(name,v):
  if not v:failures.append(name)
 require('exact_runtime',facts.get('kit_version')==approval['scope']['kit_version'])
 require('source_runtime_fingerprints_equal',facts.get('fingerprints_equal') is True)
 require('natural_zero_exit',wrapper.get('process_exit_code')==0 and wrapper.get('termination_kind')=='NATURAL' and wrapper.get('has_exited') is True and wrapper.get('timed_out') is False and wrapper.get('forced_termination_attempted') is False and wrapper.get('forced_termination') is False)
 require('functional_observer_PASS',observer.get('status')=='PASS' and observer.get('checks') and all(c.get('passed') is True for c in observer['checks']))
 require('strict_other_gates_PASS',wrapper.get('pass_gates') and all(v is True for k,v in wrapper['pass_gates'].items() if k!='no_unexpected_python_or_kit_errors'))
 require('zero_remaining_owned_processes',facts.get('delayed_cleanup_verified') is True and facts.get('remaining_owned_processes')==0)
 lines=log.splitlines();error_indices=[i for i,x in enumerate(lines) if '[Error]' in x and not ('LLM_PDA_QA_EXPECTED_ERROR run_id='+wrapper.get('run_id','NO_RUN') in x)]
 boundary=[i for i,x in enumerate(lines) if 'LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id='+wrapper.get('run_id','NO_RUN') in x]
 functional=[i for i,x in enumerate(lines) if 'LLM_PDA_QA RUN_END run_id='+wrapper.get('run_id','NO_RUN')+' status=PASS' in x]
 require('functional_and_shutdown_boundaries',len(boundary)==1 and len(functional)==1 and functional[0]<boundary[0])
 consumed=[]
 for approved in approval['approved_signatures']:
  target=approved['complete_normalized_block'];starts=[i for i in error_indices if norm(lines[i])==target[0]]
  require('at_most_one_'+approved['vendor_package'],len(starts)<=1)
  for start in starts:
   block=lines[start:start+len(target)]
   require('complete_exact_block_'+approved['vendor_package'],[norm(x) for x in block]==target)
   require('only_after_functional_shutdown_'+approved['vendor_package'],len(boundary)==1 and len(functional)==1 and start>boundary[0] and start>functional[0])
   if [norm(x) for x in block]==target:
    consumed.extend([start,start+len(target)-1]);matches.append({'package':approved['vendor_package'],'start_line_1based':start+1,'end_line_1based':start+len(target),'normalized_block':target})
 require('no_other_unapproved_errors',sorted(error_indices)==sorted(consumed))
 require('wrapper_raw_error_scan_agrees',len(error_indices)==wrapper.get('unexpected_error_count') and [lines[i] for i in error_indices]==wrapper.get('unexpected_error_lines'))
 return {'schema':'task_0025_exact_owner_exception_assessment_v1','verdict':'FAIL' if failures else 'PASS','raw_strict_wrapper_verdict':wrapper.get('status'),'approved_exception_reference':approval['approval_reference'],'matched_signatures':matches,'failure_assertions':failures,'facts':facts,'no_general_gate_change':True}
def self_test():
 a=read(APPROVAL);folder=APPROVAL.parent
 for e in a['baseline_evidence_copies']:assert hashlib.sha256((folder/e['path']).read_bytes()).hexdigest()==e['sha256']
 comparison=read(folder/'error_signature_comparison.json');assert [b['normalized'] for b in comparison['main_blocks']]==[s['complete_normalized_block'] for s in a['approved_signatures']]
 root=Path(a['raw_baseline_evidence_root']);run=root/'main_diagnostic/runs'/a['scope']['baseline_run'];w=read(run/'wrapper_evidence.json');o=read(run/'foundation_observer_evidence.json');log=(run/'kit_run.log').read_text(encoding='utf-8-sig');f={'kit_version':a['scope']['kit_version'],'fingerprints_equal':True,'delayed_cleanup_verified':True,'remaining_owned_processes':0}
 cases=[]
 def test(name,l=log,ww=w,oo=o,ff=f,expected='FAIL'):
  r=evaluate(l,ww,oo,ff,a);assert r['verdict']==expected,(name,r);cases.append({'name':name,'expected':expected,'observed':r['verdict'],'failure_assertions':r['failure_assertions']})
 test('exact_baseline_positive_control',expected='PASS')
 test('changed_trace',l=log.replace('extension.py(88): on_shutdown','extension.py(89): on_shutdown'))
 test('extra_stack_frame',l=log.replace('extension.py(88): on_shutdown','extension.py(88): on_shutdown\n  unexpected.py(1): extra'))
 block='\n'.join(comparison['main_blocks'][0]['raw']);test('startup_occurrence',l=block+'\n'+log.replace(block,''))
 new='2026-10-02T20:06:36Z [14,900ms] [Error] [QA] unapproved new error';nw=copy.deepcopy(w);nw['unexpected_error_count']+=1;nw['unexpected_error_lines'].append(new);test('new_error',l=log+'\n'+new,ww=nw)
 nf=copy.deepcopy(f);nf['kit_version']='WRONG';test('wrong_runtime',ff=nf)
 nw=copy.deepcopy(w);nw['process_exit_code']=1;test('nonzero_exit',ww=nw)
 nw=copy.deepcopy(w);nw['forced_termination_attempted']=True;test('forced_termination',ww=nw)
 no=copy.deepcopy(o);no['status']='FAIL';test('functional_failure',oo=no)
 nw=copy.deepcopy(w);nw['pass_gates']['stage_close_pass']=False;test('other_strict_gate_failure',ww=nw)
 nf=copy.deepcopy(f);nf['remaining_owned_processes']=1;test('owned_process_leak',ff=nf)
 nf=copy.deepcopy(f);nf['fingerprints_equal']=False;test('unexpected_mutation',ff=nf)
 (HERE/'exception_evaluator_selftests.json').write_text(json.dumps({'verdict':'PASS','cases':cases,'approval_baseline_copies_hash_verified':True},indent=2)+'\n',encoding='utf-8');print('EXACT EXCEPTION SELFTESTS PASS',len(cases))
if __name__=='__main__':self_test()
