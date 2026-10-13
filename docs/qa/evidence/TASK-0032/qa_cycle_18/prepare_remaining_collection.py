"""QA-only one-trial collection preparation. Never launches runtime or credentials."""
from pathlib import Path
import sys,json,hashlib,shutil,difflib,subprocess,time
sys.dont_write_bytecode=True
E=Path('docs/qa/evidence/TASK-0032').resolve();ROOT=E.parents[3]
OLD=E/'qa_cycle_18/deleted_program_reentry_resume1_v1';OUT=E/'qa_cycle_18/remaining_error_collection_v1'
RUN=E/'qa_cycle_18_deleted_program_reentry_v1_resume1';NEWOUT='qa_cycle_18_remaining_error_collection_v1'
sys.path.insert(0,str(OLD));sys.path.insert(0,str(ROOT))
import source_expectations_restore as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not OUT.exists()
assert sha(OLD/'freeze.json')=='dacc4fc2712d2cc89633c2147d1faced69407276eaa42df8e7eabf7fec6dc7c1'
assert all(sha(OLD/n)==h for n,h in read(OLD/'freeze.json')['files'].items())
assert sha(RUN/'sealed_hashes.json')=='15c2308a407ff9b1af1d8b4e7dd99de66d3c605ec99247fcb51a9f3843355de6'
assert all(sha(RUN/n)==h for n,h in read(RUN/'sealed_hashes.json').items())
source=o.snapshot();assert not source['mismatches']
runtime=o.facts();assert runtime==read(OLD/'verification.json')['runtime']
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_30_deleted_program_ready.json')=='aca5717cb613cd867038531d9cb2bda4672d36fe9e4984f886aaf30717462569'
profile=profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'))
assert profile['raw_sha256']=='8946ee47d7f5758bc45a9d88009c0fe4af182a8a676c15fe6f29789bebe02aac'
assert profile==read(RUN/'dependency_after.json')['profile']
recipe=read(OLD/'recipe.json');assert all(sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h for p,h in recipe['static_pins'].items())
package=read(OLD/'package_manifest.json');assert all(sha(Path(package['path'])/p)==h for p,h in package['files'].items())
OUT.mkdir()
names=recipe['runtime_files']+['cleanup_steps.py','source_expectations_restore.py','supervisor.py','console_capture.mjs','diagnostic_schema.mjs']
for name in names:shutil.copyfile(OLD/name,OUT/name)
(OUT/'console_capture.mjs').write_text((OLD/'console_capture.mjs').read_text().replace('qa_cycle_18_deleted_program_reentry_v1_resume1',NEWOUT),encoding='utf-8')
(OUT/'supervisor.py').write_text((OLD/'supervisor.py').read_text().replace("'max_trials':2","'max_trials':1"),encoding='utf-8')
guard='''"""One genuine COMPLETE prerequisite; independent zero-trial loss is never re-entry proof."""
import copy

class PhaseGuard:
    def __init__(self):
        self.phase='completion';self.baseline=None;self.journal_sha=None;self.loss_used=False

    def check_trial(self,count):
        if type(count) is not int or count<0 or count>1 or self.phase!='completion':
            raise AssertionError('trial_phase_limit')

    def _bind(self,state,journal_sha):
        if type(journal_sha) is not str or len(journal_sha)!=64 or any(c not in '0123456789abcdef' for c in journal_sha):
            raise AssertionError('journal_digest_required')
        self.baseline=copy.deepcopy(state);self.journal_sha=journal_sha

    def seal(self,state,journal_sha,trials,complete,stopped,starts,aborts):
        if self.phase!='completion' or self.baseline is not None or type(trials) is not int or trials!=1 or complete is not True or stopped is not True or type(starts) is not int or starts!=1 or type(aborts) is not int or aborts!=0:
            raise AssertionError('completed_boundary_required')
        self._bind(state,journal_sha);self.phase='complete_reentry'

    def compare(self,state,journal_sha,trials,stopped):
        expected=0 if self.phase=='fallback_loss' else 1
        if self.baseline is None or state!=self.baseline or journal_sha!=self.journal_sha or type(trials) is not int or trials!=expected or stopped is not True:
            raise AssertionError('boundary_mutated')

    def unlock(self,state,journal_sha,trials,stopped):
        if self.phase!='complete_reentry':raise AssertionError('complete_reentry_required')
        self.compare(state,journal_sha,trials,stopped);self.phase='loss'

    def fallback(self,state,journal_sha,trials,stopped,starts,trial_idle,healthy):
        if self.phase!='completion' or self.baseline is not None or type(trials) is not int or trials!=0 or type(starts) is not int or starts!=0 or stopped is not True or trial_idle is not True or healthy is not True:
            raise AssertionError('independent_zero_trial_loss_required')
        self._bind(state,journal_sha);self.phase='fallback_loss'

    def take_loss(self,state,journal_sha,trials,stopped,healthy):
        if self.phase not in ('loss','fallback_loss') or self.loss_used or healthy is not True:
            raise AssertionError('one_healthy_stopped_loss_required')
        self.compare(state,journal_sha,trials,stopped);self.loss_used=True
'''
(OUT/'phase_guard.py').write_text(guard,encoding='utf-8')
native=(OLD/'native_observer.py').read_text()
native=native.replace("('snapshot','second_trial','seal_reentry','acceptance','media_loss')","('snapshot','fallback_loss','seal_reentry','acceptance','media_loss')")
native=native.replace("('connected','ready','completed','complete_exit','reconnected','acceptance','running_exit','aborted_reconnected','media_loss','final_connected')","('connected','ready','completed','complete_exit','reconnected','acceptance','fallback_loss','media_loss','final_connected')")
native=native.replace("(name=='second_trial' and label=='aborted_reconnected')","(name=='fallback_loss' and label=='fallback_loss')")
native=native.replace("('aborted_reconnected','completed','acceptance','media_loss')","('fallback_loss','completed','acceptance','media_loss')")
start=native.index("                if name=='second_trial':")
end=native.index("                    write('completed_reentry_baseline.json'",start)
native=native[:start]+'''                journal_rows=[json.loads(line) for line in (OUT/('journal_'+label+'_before.ndjson')).read_text().splitlines()]
                starts=sum(row.get('phase')=='outcome' and row.get('command')=='START' and row.get('accepted') is True for row in journal_rows)
                aborts=sum(row.get('phase')=='outcome' and row.get('command')=='ABORT' and row.get('accepted') is True for row in journal_rows)
                status=before['media']['status'];diag=before['media']['diagnostics']
                healthy=status is not None and status['profile_owned'] and status['anchor_owned'] and not status['failed'] and not status['stopping'] and diag is not None and diag['scene_admitted'] and diag['failure_phase'] is None and not diag['cleanup_failed'] and XRCore.get_singleton().is_xr_enabled() and XRCore.get_singleton().is_xr_display_enabled()
                if name=='fallback_loss':
                    idle=service.trial_status()['state']=='IDLE' and before['time_s']==0 and not before['events_fired'] and before['runtime_state'] in ('empty','armed')
                    phase.fallback(guard_state(before),journal_hash(label),trial_count,stopped,starts,idle,bool(healthy))
                    write('fallback_loss_unlocked.json',{'phase':phase.phase,'utc':time.time(),'complete_reentry_proved':False,'browser_live_view_is_separate_QA_evidence':True})
                elif name=='seal_reentry':
                    phase.seal(guard_state(before),journal_hash(label),trial_count,service.trial_status()['state']=='COMPLETE',stopped,starts,aborts)
'''+native[end:]
native=native.replace("check('loss_only_acceptance_stopped',phase.phase=='loss' and stopped)","phase.take_loss(guard_state(before),journal_hash(label),trial_count,stopped,bool(healthy))\n                    check('loss_only_stopped_healthy_once',True,{'branch':phase.phase})")
native=native.replace("check('loss_no_service_mutation',guard_state(before)==guard_state(after))","check('loss_no_service_or_journal_mutation',guard_state(before)==guard_state(after) and hashlib.sha256((OUT/('journal_'+label+'_after.ndjson')).read_bytes()).hexdigest()==journal_hash(label))")
native=native.replace("if phase.phase=='complete_reentry' and phase.baseline is not None:\n            final=", "if phase.phase in ('complete_reentry','loss','fallback_loss') and phase.baseline is not None:\n            final=")
native=native.replace("'diagnostic_baseline_exists':phase.baseline is not None}","'diagnostic_baseline_exists':phase.baseline is not None,'loss_used':phase.loss_used,'complete_reentry_proved':phase.phase=='loss'}")
(OUT/'native_observer.py').write_text(native,encoding='utf-8')
tests='''import unittest
from phase_guard import PhaseGuard
class GuardTests(unittest.TestCase):
 def test_one_trial_strict(self):
  g=PhaseGuard();g.check_trial(0);g.check_trial(1)
  for n in [True,-1,2,1.0]:
   with self.assertRaises(AssertionError):g.check_trial(n)
 def test_complete_requires_exact_truth(self):
  for trials,complete,stopped,starts,aborts in [(0,True,True,1,0),(1,False,True,1,0),(1,True,False,1,0),(1,True,True,0,0),(1,True,True,2,0),(1,True,True,1,1),(True,True,True,1,0)]:
   with self.assertRaises(AssertionError):PhaseGuard().seal({},'a'*64,trials,complete,stopped,starts,aborts)
 def test_complete_snapshot_deepcopy_and_journal(self):
  g=PhaseGuard();s={'events':[]};g.seal(s,'a'*64,1,True,True,1,0);s['events'].append(1)
  for state,digest in [(s,'a'*64),({'events':[]},'b'*64)]:
   with self.assertRaises(AssertionError):g.unlock(state,digest,1,True)
  g.unlock({'events':[]},'a'*64,1,True);self.assertEqual(g.phase,'loss')
  with self.assertRaises(AssertionError):g.check_trial(1)
 def test_fallback_only_zero_idle_stopped_healthy_no_start(self):
  for trials,stopped,starts,idle,healthy in [(1,True,0,True,True),(0,False,0,True,True),(0,True,1,True,True),(0,True,0,False,True),(0,True,0,True,False),(False,True,0,True,True)]:
   with self.assertRaises(AssertionError):PhaseGuard().fallback({},'a'*64,trials,stopped,starts,idle,healthy)
  g=PhaseGuard();g.fallback({},'a'*64,0,True,0,True,True);self.assertEqual(g.phase,'fallback_loss')
  with self.assertRaises(AssertionError):g.unlock({},'a'*64,0,True)
  with self.assertRaises(AssertionError):g.check_trial(1)
 def test_loss_once_healthy_and_immutable(self):
  for fallback in (False,True):
   g=PhaseGuard();n=0 if fallback else 1
   if fallback:g.fallback({},'a'*64,0,True,0,True,True)
   else:g.seal({},'a'*64,1,True,True,1,0);g.unlock({},'a'*64,1,True)
   for state,digest,stopped,healthy in [({'changed':1},'a'*64,True,True),({},'b'*64,True,True),({},'a'*64,False,True),({},'a'*64,True,False)]:
    with self.assertRaises(AssertionError):g.take_loss(state,digest,n,stopped,healthy)
   g.take_loss({},'a'*64,n,True,True)
   with self.assertRaises(AssertionError):g.take_loss({},'a'*64,n,True,True)
 def test_fallback_cannot_replace_sealed_complete(self):
  g=PhaseGuard();g.seal({},'a'*64,1,True,True,1,0)
  with self.assertRaises(AssertionError):g.fallback({},'a'*64,0,True,0,True,True)
 def test_bad_digest_and_unarmed_loss(self):
  for h in ['', 'z'*64, None]:
   with self.assertRaises(AssertionError):PhaseGuard().seal({},h,1,True,True,1,0)
  with self.assertRaises(AssertionError):PhaseGuard().take_loss({},'a'*64,0,True,True)
if __name__=='__main__':unittest.main()
'''
(OUT/'test_phase_guard.py').write_text(tests,encoding='utf-8')
recipe.update(schema='task32_remaining_error_collection_v1',profile_facts=profile,proposed_output=str((E/NEWOUT).relative_to(ROOT)).replace('\\','/'),status='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION',runtime_authorized=False)
recipe.pop('resume',None);recipe['bounds']['max_trials']=1;recipe['bounds']['snapshots']=9
recipe['diagnostic_bounds'].update(connects=2,xr_entry_attempts=2,local_exit=1)
recipe['exact_input']='ONE unchanged early_tor/end11s no_warning_control trial, solely prerequisite to outstanding COMPLETE-state re-entry. No ABORT/running EXIT replay.'
recipe['helper_tests']='Fresh affected one-trial/phase/fallback guard tests only; unchanged console9/cleanup3 and original offline results reused with exact fingerprints.'
recipe['phases']={'A':'First view; one ordinary trial to actual settled COMPLETE; exact count1/state/journal seal before local completed EXIT.', 'B':'Second explicit COMPLETE re-entry actual Connected/stream_started/BOTH decoded; exact unchanged state/journal unlocks final healthy stopped loss once.', 'fallback':'If START prerequisite unavailable, zero accepted START/zero trial/IDLE stopped healthy existing view only; separate fallback_loss never claims COMPLETE re-entry.'}
recipe['input_provenance']='Simulated controls if acquired; owner-approved visible DOM select/Prepare/START Confirm/completed EXIT Confirm can establish prerequisites only. GEN2_CONFIRM_FOCUS stays OPEN/UNKNOWN, no XR pinch PASS from DOM.'
recipe['error_policy']='Collect independent already-scoped errors without repair/research; do not retry uncertain START, re-entry or lease. No safe live view means loss dependency-blocked. Ownership/native crash ends runtime.'
save('recipe.json',recipe);save('current_profile.json',profile)
(OUT/'browser_steps.md').write_text('''# Remaining collection: one trial, two entries, no repaired-input claim

Root runtime admission required. Preserve GEN2_CONFIRM_FOCUS OPEN/UNKNOWN. Source54/Gate30/anchors/static93/package42 unchanged; verify installed inventory before credentials. Native readiness and default TLS precede Root fresh manual enrollment. No proof import/auth automation.

1. Qualify documented read-only tab.dev.logs; exact fixed prefixes/finite schema, max12 calls,512 bytes per record. Unique explicit current output qa_cycle_18_remaining_error_collection_v1. Existing diagnostic collector only. After current Done/actual redirect, navigate dev=iwer before ordinary Connect1/Enter1. Require current actual BOTH decoded and record source/input provenance; no extra quality/warning/audio/Meta checks.
2. Snapshot connected, ordinary select/Prepare to actual Ready/PREPARED; snapshot ready. Simulated focus/pinch only if acquired. If it cannot acquire, preserve input failure; approved ordinary visible DOM select/Prepare/START and modal Confirm may establish trial prerequisite, never pinch proof. At most one accepted START, no duplicate submission when state uncertain. No hidden JS/control/service commands.
3. Let sole unchanged no_warning trial naturally COMPLETE. Wait bounded fresh timeline false/logger false/trialcount1; no immediate same-update assumption. Publish seal_reentry/completed. Native requires exact COMPLETE/one accepted START/zero ABORT and seals state+exact journal. No second trial.
4. Ordinary completed EXIT/Confirm (simulated if acquired, otherwise approved DOM prerequisite with explicit provenance). Require actual disposal and no ABORT/journal/state mutation; snapshot complete_exit. Connect2/Enter2 explicit, no autoSTART. Capture finite console on outcome, actual new Connected/stream_started and BOTH decoded separately. If successful, acceptance/acceptance must compare sealed native state+journal count1 before loss. Known input failure stays OPEN; do not spend a trial retesting it.
5. Final healthy stopped view only: media_loss/media_loss invokes public XRCore.request_disable_profile once. Native requires active owned nonfailed profile/view, stopped state and immutable state/journal; actual native inactivity within30s. Observe real browser loss/truthful feedback/input disposal without world commands, no profile enable/recovery or third entry. Native request/inactivity alone cannot PASS browser loss.
6. Independent fallback only if START prerequisite unavailable: require actual current decoded healthy first view, no accepted START/no observed trial/IDLE stopped. Publish fallback_loss/fallback_loss then media_loss/media_loss once. This freezes independent state/journal and explicitly leaves COMPLETE re-entry NOT_EXECUTED. Never fallback after a trial or unknown accepted START; no second lease to obtain a missing view.
7. If re-entry fails, preserve existing finite diagnostic; without restored view loss is dependency-blocked. Collect only safely reachable independent facts; no further input search/repair/research/new attempt. Native crash/unsafe ownership ends runtime. Normal pagehide/stop, exact owned cleanup, current source/history/profile and final proof-union reconciliation. No fullPASS while mandatory input issue remains unresolved.

Atomic IPC unique labels/actions: snapshot/connected, snapshot/ready, seal_reentry/completed, snapshot/complete_exit, snapshot/reconnected (optional), acceptance/acceptance, fallback_loss/fallback_loss (exclusive zero-trial branch), media_loss/media_loss, snapshot/final_connected. Nine maximum unique labels, no direct service mutations. Browser successful view is separately observed, not inferred from IPC.
''',encoding='utf-8')
for name in ('native_observer.py','phase_guard.py','supervisor.py'):compile((OUT/name).read_text(),name,'exec')
start=time.monotonic()
proc=subprocess.run([str(o.PYTHON),'-B','-m','unittest','discover','-s',str(OUT),'-p','test_phase_guard.py','-v'],cwd=ROOT,capture_output=True,text=True,timeout=30)
(OUT/'helper_guard.log').write_text(proc.stdout+proc.stderr,encoding='utf-8');save('helper_guard.json',{'exit':proc.returncode,'seconds':time.monotonic()-start,'runtime':runtime,'only_affected_QA_fixture':True});assert proc.returncode==0
cp=q.load_checkpoint(OLD/'phase_checkpoint_offline_resume.json')
for row in cp['checks']:
 for n,h in row['evidence'].items():
  p=ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n
  assert sha(p)==h
 fp=row['fingerprint_facts'];assert q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata'])['digest']==fp['digest']
save('reuse.json',{'source_unchanged':True,'original_checkpoint':str((OLD/'phase_checkpoint_offline_resume.json').relative_to(ROOT)),'checkpoint_sha256':sha(OLD/'phase_checkpoint_offline_resume.json'),'eligible_rows':[row['check_id'] if 'check_id' in row else row.get('id',row.get('name')) for row in cp['checks']],'all_dependency_projections_exact':True,'phase_guard':'INVALIDATED_QA_ONLY_THEN_FRESH_PASS','unchanged_console_schema_cleanup_native_provenance':'REUSE_EXACT','runtime_acceptance':'NOT_EXECUTED','GEN2_CONFIRM_FOCUS':'OPEN_UNKNOWN'})
history=[];count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 entries=read(seal)
 for p,h in entries.items():assert sha(ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p)==h
 count+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'count':len(entries)})
assert count==4262
pres=o.preservation();assert not pres['failures']
save('verification.json',{'source':source,'runtime':runtime,'profile':profile,'static_count':len(recipe['static_pins']),'renderer_count':len(package['files']),'history_files':count,'history':history,'preservation':pres,'anchors':{'original':o.EXPECTED,'warning':o.WARNING_EXPECTED},'runtime_authorized':False})
diff=[];unchanged={}
for p in sorted(OUT.iterdir()):
 if p.suffix not in ('.py','.mjs','.md') or p.name=='test_phase_guard.py':continue
 old=OLD/p.name
 if old.exists():
  if sha(old)==sha(p):unchanged[p.name]=sha(p)
  else:diff.extend(difflib.unified_diff(old.read_text().splitlines(True),p.read_text().splitlines(True),fromfile='prior/'+p.name,tofile='remaining/'+p.name))
diff.extend(difflib.unified_diff((OLD/'test_phase_guard.py').read_text().splitlines(True),tests.splitlines(True),fromfile='prior/test_phase_guard.py',tofile='remaining/test_phase_guard.py'))
(OUT/'scoped.diff').write_text(''.join(diff),encoding='utf-8')
save('impact.json',{'classification':'DETERMINATE_QA_HELPER_ONLY','production_delta':[],'modified':['phase_guard.py','native_observer.py','supervisor.py max_trials only','console_capture.mjs output only','browser_steps.md','test_phase_guard.py'],'unchanged':unchanged,'omitted_unused':['running_exit.mjs','test_running_exit.mjs'],'counts':{'max_trials':1,'connect':2,'enter':2,'exit':1,'profile_disable':1},'guards':'count1 COMPLETE plus exact accepted START1/ABORT0; separate strict zero-trial no-START idle fallback, healthy stopped native view, immutable journal/state, one loss only','prior_fail_preserved':sha(RUN/'sealed_hashes.json')})
(OUT/'report.md').write_text('''# Preparation only — remaining error collection

One necessary no_warning natural COMPLETE trial, completed EXIT/state-journal invariance, second COMPLETE-state decoded entry, final healthy stopped public profile loss. Prior runningEXIT/ABORT/ABORTED re-entry and other eligible passes reused. GEN2_CONFIRM_FOCUS remains OPEN/UNKNOWN; ordinary DOM prerequisites never count as XR pinch proof. Zero-trial loss fallback is separately guarded and cannot claim COMPLETE re-entry. No second START, re-entry retry or extra lease.

Only affected QA phase-guard fixtures run. Source54/Gate30/anchors/static93/renderer42/offline dependency projections/protected data/4262 sealed entries exact. Current profile8946ee47... equals last sealed after; same three safe values, other drift UNKNOWN. No production, scientific input, timeout, strict cleanup or source expectation changes. Runtime/admission/credentials pending Root exact review; no execution or overall Task7 PASS.
''',encoding='utf-8')
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({'files':len(read(OUT/'freeze.json')['files']),**{n:sha(OUT/n) for n in ['freeze.json','recipe.json','impact.json','reuse.json','verification.json','current_profile.json']}}))
