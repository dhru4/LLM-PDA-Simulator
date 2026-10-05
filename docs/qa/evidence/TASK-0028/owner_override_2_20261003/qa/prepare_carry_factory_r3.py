"""File-only exact normal public-factory attribution, Root-approved QA fix."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil
BASE=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa')
OLD=BASE/'carry_reconnect_2';NEW=BASE/'carry_reconnect_4'
NEW.mkdir(exist_ok=False)
for p in OLD.iterdir():
    if p.is_file() and (p.suffix=='.py' or p.name=='public_binding_receipt.json'):
        shutil.copyfile(p,NEW/p.name)
p=NEW/'meta_visible_probe.py';old=p.read_text(encoding='utf-8')
text=old.replace("        write('source_failure.json',{'before':before,'current':current,'before_texts':before_texts,'current_texts':current_texts})", "        write('source_failure_'+current['label']+'.json',{'before':before,'current':current,'before_texts':before_texts,'current_texts':current_texts})")
text=text.replace("(OUT/'source_failure.diff').write_text", "(OUT/('source_failure_'+current['label']+'.diff')).write_text")
needle="        binding.admit()\n        factory_facts,factory_texts=source(stage,'after_public_factory')\n        same_source(before,factory_facts,before_texts,factory_texts)"
replacement=r'''        opened_facts,opened_texts=before,before_texts
        write('raw_opened_source_before_factory.json',{'facts':opened_facts,'texts':opened_texts})
        binding.admit()
        factory_facts,factory_texts=source(stage,'after_public_factory')
        expected_texts=dict(opened_texts)
        root_path=str(Path(stage.GetRootLayer().realPath).resolve())
        expected=expected_texts[root_path]
        additions=(('            float physxVehicleController:accelerator = 0\n',
                    '            float physxVehicleController:accelerator = 0\n            float physxVehicleController:brake = 0\n'),
                   ('            float physxVehicleController:brake1 = 0\n',
                    '            float physxVehicleController:brake1 = 0\n            float physxVehicleController:handbrake = 0\n'),
                   ('            float physxVehicleController:steer = 0\n',
                    '            float physxVehicleController:steer = 0\n            float physxVehicleController:steerLeft = 0\n            float physxVehicleController:steerRight = 0\n'))
        for prior,added in additions:
            check('factory_expected_exact_anchor_unique',expected.count(prior)==1,prior)
            expected=expected.replace(prior,added,1)
        expected_texts[root_path]=expected
        other_keys=('edit_target','root','authored_transforms','timeline_playing','iso')
        factory_ok=all(opened_facts[k]==factory_facts[k] for k in other_keys) and factory_facts['timeline_playing'] is False and factory_texts==expected_texts
        changes=[]
        for path in sorted(set(opened_texts)|set(factory_texts)):
            changes.extend(difflib.unified_diff(opened_texts.get(path,'').splitlines(True),factory_texts.get(path,'').splitlines(True),fromfile='raw_opened/'+path,tofile='normal_public_factory/'+path))
        (OUT/'exact_public_factory_source_delta.diff').write_text(''.join(changes))
        write('factory_source_attribution.json',{'raw_before':opened_facts,'raw_after':factory_facts,'only_exact_four_zero_defaults':factory_ok,'expected_comparison_texts':expected_texts,'writer':'Pinned protected StudyService→PlatformRuntime→ScenarioManager→EgoController.__init__83/_zero_controls102–118','actual_USD_mutation_by_QA':'NONE; expected detached strings only, actual source never normalized or rewritten'})
        check('only_exact_public_factory_four_zero_defaults',factory_ok,factory_facts)
        check('disk_exact_after_public_factory',fingerprint.compare(closure)['ok'],fingerprint.compare(closure))
        # Freeze the entire real post-factory canonical source, including all four
        # authored aliases, for strict subsequent paused/XR comparisons.
        before,before_texts=factory_facts,factory_texts
        write('canonical_source_post_factory.json',{'facts':before,'texts':before_texts})'''
if needle not in text:raise RuntimeError('Exact reviewed factory block missing')
text=text.replace(needle,replacement)
text=text.replace('\\\\n','\\n')
p.write_text(text,encoding='utf-8')
(NEW/'meta_visible_probe.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile='used_r2',tofile='successor_r4_exact_factory_attribution')),encoding='utf-8')
rows=[]
for p in NEW.glob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    rows.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(NEW/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARED_NO_NATIVE_EXECUTION','syntax_only':True,'files':rows,'prior_used_files':'carry_reconnect_1 and2 preserved untouched','scope':'Exact four normal factory additions and post-factory full canonical baseline; phase-specific errors'},indent=2))
print(json.dumps({'status':'PREPARED_NO_EXECUTION','probe_sha256':hashlib.sha256((NEW/'meta_visible_probe.py').read_bytes()).hexdigest()}))
