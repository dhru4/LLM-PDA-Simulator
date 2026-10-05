"""QA-only successor preparation. No native imports, tests or launch."""
from pathlib import Path
import ast, difflib, hashlib, json, shutil

BASE=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa')
OLD=BASE/'carry_reconnect_5'; NEW=BASE/'carry_reconnect_6'
NEW.mkdir(exist_ok=False)
for p in OLD.iterdir():
    if p.is_file() and (p.suffix=='.py' or p.name=='public_binding_receipt.json') and not p.name.startswith('check_'):
        shutil.copyfile(p, NEW/p.name)

def revise(name, transform):
    p=NEW/name; old=p.read_text(encoding='utf-8'); current=transform(old)
    if current==old: raise AssertionError('No exact correction: '+name)
    ast.parse(current, filename=str(p))
    p.write_text(current, encoding='utf-8')
    (NEW/(name+'.diff')).write_text(''.join(difflib.unified_diff(old.splitlines(True),current.splitlines(True),fromfile='used_r5/'+name,tofile='r6/'+name)),encoding='utf-8')

RAW_READER='''"""Native boundary raw source evidence; detached value attribution follows exit.

No main-thread mesh-array expansion. Whole authored texts, identity, edit target,
hashes and timings remain exact. PENDING_REVIEW is blocking, never source PASS.
"""
import hashlib
import time

def opinions(stage, plain):
    started=time.monotonic()
    result={'root':stage.GetRootLayer().identifier,
            'edit_target':stage.GetEditTarget().GetLayer().identifier,
            'layers':{}, 'texts':{}}
    for layer in stage.GetLayerStack():
        if layer.anonymous or not layer.realPath:
            continue
        text=layer.ExportToString()
        result['layers'][layer.identifier]={'real_path':layer.realPath,
            'sha256':hashlib.sha256(text.encode('utf-8')).hexdigest()}
        result['texts'][layer.identifier]=text
    result['collection_seconds']=time.monotonic()-started
    result['field_value_attribution']='PENDING_REVIEW_AFTER_NATIVE_EXIT'
    return result

def attribute(reference_before, reference_after, xr_before, xr_after):
    captures=(reference_before,reference_after,xr_before,xr_after)
    first=captures[0]
    for current in captures[1:]:
        if (current['root']!=first['root'] or current['edit_target']!=first['edit_target']
                or set(current['layers'])!=set(first['layers'])
                or any(current['layers'][k]['real_path']!=first['layers'][k]['real_path'] for k in first['layers'])):
            raise AssertionError('Loaded source identity/edit-target changed')
    return {'status':'PENDING_REVIEW_AFTER_NATIVE_EXIT',
            'source_gate_passed':False,
            'boundaries':{label:value['layers'] for label,value in zip(
                ('reference_prepared','reference_running_end','xr_prepared','xr_running_end'),captures)},
            'required_review':'Exact whole-text diffs, actual values and source-backed writer/control/simulation-time attribution. No key-match or file-existence acceptance.'}

if __name__=='__main__':
    raise SystemExit('Read-only preparation; no standalone native execution')
'''
revise('moving_source_readonly.py',lambda old:RAW_READER)

def controls(old):
    before="    binding.control('run', context)\n    check('public_running'"
    after="""    # All expensive paused source/evidence collection is complete in the outer.
    # Drain ordinary long-frame dt while the actual manager remains paused.
    drain=[]
    for update in range(2):
        await app.next_update_async()
        binding.update_guard()
        status=binding.read('trial_status')
        paused=timeline.is_playing() is False
        check('ordinary_pre_run_paused_time_zero',paused and status['time_s']==0.0,
              {'update':update,'paused':paused,'actual_time_s':status['time_s']})
        drain.append({'update':update,'monotonic':time.monotonic(),'actual_time_s':status['time_s'],'paused':paused})
    # Preserve complete pre-control inventory and original public run semantics.
    binding.control('run', context)
    emit('ordinary_pre_run_paused_updates',drain)
    check('public_running'"""
    assert old.count(before)==1
    result=old.replace(before,after,1)
    before="        previous_sim = sim\n        now = time.monotonic()"
    after="""        previous_sim = sim
        check('first_actual_sample_below_absolute5',first is not None or sim < 5,
              {'actual_time_s':sim,'bound':5,'relative_interval_substitution':False})
        now = time.monotonic()"""
    assert result.count(before)==1
    return result.replace(before,after,1)
revise('carry_controls_readonly.py',controls)

def outer(old):
    before="""        def emit(label,value):
            STATE.setdefault('public_control_records',[]).append({'label':label,'value':plain(value),'utc':utc()})
            write(label+'.json',value)"""
    after="""        def emit(label,value):
            # Detached complete records stay in their own artifacts; avoid copying
            # large source trees into every subsequent growing STATE save.
            started=time.monotonic()
            name='public_'+str(len(STATE.get('public_control_records',[]))+1).zfill(3)+'_'+label+'.json'
            if (OUT/name).exists(): raise AssertionError('Evidence record path already exists: '+name)
            write(name,value)
            path=OUT/name
            STATE.setdefault('public_control_records',[]).append({'label':label,
                'artifact':name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'bytes':path.stat().st_size,'write_seconds':time.monotonic()-started,'utc':utc()})"""
    assert old.count(before)==1
    result=old.replace(before,after,1)
    before="        check('no_new_xr_only_source_opinions',attribution['no_new_xr_only_fields'],attribution)"
    after="""        # Raw identity checks above are live; exact authored-value/writer review
        # is mandatory after exit. This collection cannot issue scoped source PASS.
        STATE['moving_source_review']='PENDING_REVIEW_AFTER_NATIVE_EXIT'"""
    assert result.count(before)==1
    return result.replace(before,after,1)
revise('meta_visible_probe.py',outer)
rows=[]
for p in NEW.glob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    rows.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(NEW/'preparation_checkpoint.json').write_text(json.dumps({
    'status':'PREPARED_NO_NATIVE_EXECUTION','files':rows,'prior':'r5 artifacts immutable',
    'scope':'Root approved QA IO/timing correction only. All original control/ownership/source/cleanup limits retained. Exact moving value attribution remains blocking after exit.',
    'original_simulation_bound':5,'original_wall_bound':60,
    'time_mutations':'NONE: two ordinary paused next_update_async calls only',
    'r5_result':'QA assertion exit1; first owned/endpoint absence3.672s; raw combined30s flag FALSE retained (requires exit0), no process-linger inference.'},indent=2),encoding='utf-8')
print(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in NEW.glob('*.py.diff')},indent=2))
