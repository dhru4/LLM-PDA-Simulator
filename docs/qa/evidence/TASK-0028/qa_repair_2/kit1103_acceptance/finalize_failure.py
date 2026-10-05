"""Evidence-only finalizer; no tests, native launch, settings write or process stop."""
import json,hashlib,re,shutil
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(__file__).resolve().parent
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,value):Path(path).write_text(json.dumps(value,indent=2),encoding='utf-8')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
run=read(OUT/'current_native_run.json');directory=Path(run['out']);log=directory/'kit_run.log'
lines=log.read_text(encoding='utf-8',errors='replace').splitlines()
errors=[{'line':i+1,'text':line} for i,line in enumerate(lines) if '[Error]' in line]
index=next(i for i,line in enumerate(lines) if '[Error]' in line and 'Failed to resolve extension dependencies' in line)
native={'line':index+1,'error':lines[index],'context':lines[index:index+19],
        'classification':'ENVIRONMENT_ERROR','scope':'Shared inherited desktop profile/autoload dependency conflict, not proven scientific regression',
        'raw_log_sha256':sha(log),'no_error_exception_applied':True}
write(directory/'first_native_failure.json',native)
write(directory/'native_errors.json',{'errors':errors,'count':len(errors),'approved_1102_exception_transfer':False})
autoload=[{'line':i+1,'text':line} for i,line in enumerate(lines) if any(token in line for token in
          ('Applied configs:','[ext: omni.physx.vehicle-','Adding extensions set to autoload','Excluding extensions set to autoload','autoloadExts:'))]
old_config=Path('C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/exts/3/omni.physx.vehicle-110.1.1+110.1.0.wx64.r.cp312.u7f4/config/extension.toml')
old={'path':str(old_config),'status':'NOT_CAPTURED'}
if old_config.is_file():
    shutil.copyfile(old_config,directory/'inherited_vehicle_extension.toml')
    old.update(status='CAPTURED_READ_ONLY',sha256=sha(old_config),bytes=old_config.stat().st_size)
write(directory/'autoload_provenance.json',{'log_lines':autoload,'shared_config':read(directory/'shared_user_config_provenance.json'),
      'inherited_vehicle_metadata':old,'actual_native_vehicle_getter':'NOT_CAPTURED',
      'vehicle_startup_marker_in_log':[{'line':i+1,'text':line} for i,line in enumerate(lines) if '[ext: omni.physx.vehicle-' in line and 'startup' in line],
      'before_shared_config_snapshot':'NOT_CAPTURED','default_user_config_change_attribution':'Kit log says excluded autoload entries; before/after bytes unavailable, no exact change claim',
      'qa_did_not_reset_restore_or_modify_user_configuration':True})
correction=read(OUT/'fingerprint_collector_correction.json');count=(OUT/'desktop_smoke_probe.py').read_text().count('fingerprint.verify(SNAPSHOT)')
correction.update(initial_declared_replacement_count=3,actual_replacement_count=count,
                  delta=f'{count} nonexistent fingerprint.verify calls replaced by documented compare(snapshot)',
                  count_metadata_correction_only=True)
write(OUT/'fingerprint_collector_correction.json',correction)
evidence=read(directory/'native_evidence.json');wrapper=read(directory/'wrapper.json');cleanup=read(directory/'postfail_final_absence.json')
assert not cleanup['remaining_owned'] and not cleanup['owned_endpoints']
assert wrapper['has_exited'] and wrapper['termination_kind']=='NATURAL' and wrapper['process_exit_code']==1
assert wrapper['owner_meta_preserved'] and read(directory/'disk_after_shutdown.json')['ok']
assert not read(OUT/'scope_after_failed_smoke.json')['failed']
verdict={'signed_by':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),
         'task_id':'TASK-0028','repair_cycle':2,'maximum':3,'result':'FAIL','first_failing_tier':'Tier2 desktop smoke',
         'first_failing_assertion':'clean_native_dependency_resolution','classification':'ENVIRONMENT_ERROR',
         'native_failure':native,'run_id':run['run_id'],'kit_pid':wrapper['kit_pid'],
         'additional_failures':['Owned Hub persisted beyond30s; forced post-FAIL housekeeping is not naturalPASS'],
         'qa_test_error':read(directory/'qa_collector_test_error.json'),
         'tier1':'PASS independently executed127 gate,374 units,validators,deterministic builds,eight dryruns',
         'source_loaded_serialization_iso':'NOT_CAPTURED due QA collector gap; no inferred sourcePASS',
         'source_disk_closure':'PASS independently compared same frozen files',
         'scientific_regression':'NOT_EXECUTED; no inference of110.3 scientific behavior change',
         'remaining_acceptance':'NOT_EXECUTED full desktop cases/edges,Meta stereo/head/driver/desktopafter',
         'cleanup':{'natural_kit_exit_code':1,'qa_observers':'2->0','stage_closed':True,'timeline_inactive':True,
                    'forced_hub_housekeeping':True,'owned_identities_examined':cleanup['examined_count'],
                    'remaining_owned':0,'owned_endpoints':0,'owner_meta_preserved':True},
         'preservation':{'protected':1273,'prior_evidence':230,'candidate':9,'all_match':True},
         'routing_suggestion':'Research/Root review inherited shared0.1 user-profile isolation and Hub lifetime under currentrepair2; do not infer scientific regression or reset user settings',
         'no_native_rerun_after_actual_failure':True}
write(OUT/'qa_verdict.json',verdict)
report=f'''# Independent Kit110.3 baseline-first QA — FAIL

Signed: Independent Omniverse QA Agent /root/qa, {verdict['signed_utc']}. TASK-0028 existing repair2/3; no new cycle/counter decision by QA.

First failing tier: **Tier2 desktop smoke**, `clean_native_dependency_resolution`, **ENVIRONMENT_ERROR**. Run `{run['run_id']}`, Kit27392. At `kit_run.log:{index+1}` (19:57:26Z,1068ms), inherited autoload `omni.physx.vehicle110.1.1` requires PhysX110.1.1 while new app enables110.3.2. Kit retries after dropping autoload vehicle/simulator; the Error remains unwaived. No110.2 shutdown exceptions were transferred.

Log23 proves the new app applies shared `C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/user.config.json`; log136 registers the old vehicle package from that profile's extension cache, log357 adds it to autoload, log3977 says Kit excludes autoload entries from persistent settings after fallback. Current exact config is copied/hash-preserved (SHA144a58c4c56320e6068f4bbb51e570dddd96e355cd2b2300af223bc40b89a9fe). Before snapshot/hash NOT_CAPTURED; no exact persisted-byte delta inferred, no QA reset/delete/restore. Actual enabled native vehicle getter NOT_CAPTURED; log absence of vehicle startup is supporting evidence, not a replacement for that getter. See `autoload_provenance.json` and inherited package metadata.

Tier1 independentlyPASS: external anchor canonical digest `d60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d`, frozen127/127; app/project/USD validators,374 units, two deterministic builds (ZIP584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4), eight foundation/migration/Meta dry-runs. Before/after preservation matches1273 protected+230 prior evidence+9 candidate rows; refs unchanged. This does not establish runtime readiness.

Narrow runtime observations: native Kit110.3.0+feature.371399.00c488ae.gl/hash00c488ae/Python3.12.13; desktop app0.1.1, default EcoTrue/saveUsdAttributesTrue; public PhysX/stageupdate/Hydra/RTX schema/viewport package identities match frozen targets. Scene and ego/camera/cabin/chassis plus all six traffic roots loaded. XR peers not enabled; no Meta/profile/service factory was activated.

Separate **QA TEST_ERROR, cost0**: source collector invoked nonexistent `fingerprint.verify` instead of documented `compare(snapshot)`. Original entry/used_run/raw trace preserved. NEW `desktop_smoke_probe_compare_corrected.py` syntax/API checksPASS, exact correction diff/receipt saved; no native rerun because real native error already blocks. Loaded canonical/ISO/edit-target/reset/timeline-play fields remain NOT_CAPTURED, not retroactivePASS. Disk closure comparison after shutdownPASS. Scientific trials/physics behavior were never exercised; no scientific regression conclusion is justified.

Cleanup: actual timeline inactive, stage close/absence and QA observers2->0 observed. Kit exited naturally **1**, reflecting the probe failure; no natural0 claim. Thirty-one exact owned births were audited. Hub14520 (birth2026-10-03T12:57:25.81714-07:00,parent27392) remained beyond30s on14090/14092/14093: actual natural-owned-cleanupFAIL. Root-authorized post-FAIL exact-identity Stop-Process verified no other Kit/client/child, retained originalFAIL, then final31-identity audit shows remaining[]/endpoints[]. OwnerMeta3308 birth/path/parent and active runtime preserved. Other descendants exited naturally; no unrelated process stopped.

All full desktop11+legacy cases, provider/config/lifecycle edges, Meta both-eye color/compositor/head movement/ego isolation/driver carry/desktop-after are **NOT_EXECUTED** after failing smoke. Required source/render/scientific gates were not waived. Route to Root/Research for supported shared-profile isolation and Hub lifetime review under currentrepair2; no user settings or production repair by QA.

Evidence: `tier1_summary.json`, `independent_pre_qa.json`, `scope_after_failed_smoke.json`, `qa_verdict.json`; this run's `first_native_failure.json`, raw Kit/console logs, `native_evidence.json`, `wrapper.json`, `autoload_provenance.json`, `shared_user_config_provenance.json`, `qa_collector_test_error.json`, `disk_after_shutdown.json`, `delayed_cleanup.json`, `postfail_hub_cleanup.json`, `postfail_final_absence.json`. No later launch, commit, push or merge.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
print(json.dumps({'result':'FAIL','classification':'ENVIRONMENT_ERROR','tier':'Tier2 desktop smoke','report':str(OUT/'qa_report.md'),'remaining_owned':0,'owned_endpoints':0}))
