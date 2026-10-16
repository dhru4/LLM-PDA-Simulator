"""Native boundary raw source evidence; detached value attribution follows exit.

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
