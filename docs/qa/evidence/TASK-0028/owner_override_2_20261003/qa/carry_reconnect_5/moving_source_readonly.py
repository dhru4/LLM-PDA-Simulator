"""Detached public Sdf opinions, bounded boundary-only collection.

Matching changed fields is partial attribution, NEVER an acceptance waiver for
different authored values. Actual layers/values/control/time remain for review.
"""
import hashlib

def opinions(stage, plain):
    result = {'root':stage.GetRootLayer().identifier,
              'edit_target':stage.GetEditTarget().GetLayer().identifier,
              'layers':{}, 'texts':{}}
    for layer in stage.GetLayerStack():
        if layer.anonymous or not layer.realPath:
            continue
        text=layer.ExportToString()
        rows={}
        def visit(path):
            spec=layer.GetObjectAtPath(path)
            if spec is None:
                # Public Traverse also reports target nodes which have no Python
                # SdfSpec handle. Retain the node and complete parent list opinion.
                if not path.IsTargetPath():
                    raise ValueError('Unknown missing public spec: '+str(path))
                parent=layer.GetObjectAtPath(path.GetParentPath())
                if parent is None:
                    raise ValueError('Target node lacks parent property spec: '+str(path))
                target_fields={key:parent.GetInfo(key) for key in parent.ListInfoKeys() if key in ('connectionPaths','targetPaths')}
                if not target_fields or not any(op.HasItem(path.targetPath) for op in target_fields.values()):
                    raise ValueError('Target node lacks exact authored parent membership: '+str(path))
                rows[str(path)+'|traversedTargetNode']={'type':'PublicTargetNodeWithoutPythonSpec',
                    'value':{'parent':str(path.GetParentPath()),'target':str(path.targetPath),
                             'authored_parent_fields':{key:plain(op) for key,op in target_fields.items()}}}
                return
            for key in spec.ListInfoKeys():
                value=spec.GetInfo(key)
                rows[str(path)+'|'+str(key)]={'type':type(value).__name__, 'value':plain(value)}
        layer.Traverse('/',visit)
        result['layers'][layer.identifier]={'real_path':layer.realPath,
            'sha256':hashlib.sha256(text.encode()).hexdigest(), 'opinions':rows}
        result['texts'][layer.identifier]=text
    return result

def changes(before, after):
    if (before['root']!=after['root'] or before['edit_target']!=after['edit_target']
            or set(before['layers'])!=set(after['layers'])):
        raise AssertionError('Loaded source identity/edit-target changed')
    rows=[]
    for layer in before['layers']:
        a=before['layers'][layer]['opinions'];b=after['layers'][layer]['opinions']
        for key in sorted(set(a)|set(b)):
            if a.get(key)!=b.get(key):
                rows.append({'layer':layer,'key':key,'before':a.get(key),'after':b.get(key)})
    return rows

def attribute(reference_before, reference_after, xr_before, xr_after):
    reference=changes(reference_before,reference_after)
    current=changes(xr_before,xr_after)
    reference_keys={(r['layer'],r['key']) for r in reference}
    unexplained=[r for r in current if (r['layer'],r['key']) not in reference_keys]
    return {'reference':reference,'xr':current,'new_xr_only_fields':unexplained,
            'no_new_xr_only_fields':not unexplained,
            'value_equivalence':'NOT_ESTABLISHED_BY_KEY_MATCH',
            'interpretation':'Same saved public controls and actual sim-time/PhysX values accompany these rows. Matching keys alone cannot authorize changed values or prove scientific invariance.'}

if __name__=='__main__':
    raise SystemExit('Read-only preparation; no standalone execution')
