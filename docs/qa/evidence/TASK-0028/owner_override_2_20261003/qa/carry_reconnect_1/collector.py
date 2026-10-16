"""Preparation-only independent public location/readback collector for r2.

No imports/native calls at module load. Run only in a later approved QA observer.
No setters, private/cache access, profile construction, path fallback or coercion.
"""
VR_KEYS=(
    'system/display','alphaBlend/mode','enableNavigationControls',
    'adjustForUserHeight','controllers/visible','tooltips/visible',
    'gui/layers','tools/layout','scale/factor','scale/relative',
    'device/requestQuadviewMode','device/requestARBlendMode',
    'device/requestTabletMode','matteObject/overrideStage',
    'alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')
PERSISTENCE='/xr/persistence/enabled'
SCALE_VALUE='/xr/profile/vr/scale/value'
OVERRIDES=('matteObject/overrideStage','alphaBlend/overrideStage',
           'alphaBlend/translucencyAsOpacityOverride')

def detach(value):
    if value is None or type(value) in (str,bool,int,float): return value
    if type(value) in (list,tuple): return [detach(x) for x in value]
    if type(value) is dict: return {str(k):detach(v) for k,v in value.items()}
    raise TypeError('Unsupported public settings value type: '+type(value).__name__)

def typed_call(method,arg):
    try:
        value=method(arg)
        return {'status':'EXECUTED','value':detach(value),'type':type(value).__name__}
    except Exception as exc:
        return {'status':'NOT_EXECUTED','error_type':type(exc).__name__,'error':str(exc)[:512]}

def entries():
    result=[('runtime','persistent/system/openxr/runtime',{'/xr/system/openxr/runtime'})]
    for key in VR_KEYS:
        token=('profile/gui/layers','vr') if key=='gui/layers' else ('profile/persistent/'+key,'vr')
        result.append((key,token,{'/xr/'+key,'/xr/profile/vr/'+key}))
    return result

def snapshot(xr_settings,carb_settings,phase):
    """Invoke on main thread before start or synchronously in return/catch.

    Return independent mapping/type errors; observer must treat them as blocking.
    The allowed sets are exact strings. Returned defaults are never write paths.
    """
    result={'phase':phase,'profile_construction':'NOT_EXECUTED',
            'persistence':typed_call(carb_settings.get,PERSISTENCE),
            'fixed_scale_value':typed_call(carb_settings.get,SCALE_VALUE),
            'tokens':[],'mapping_errors':[]}
    resolved=[PERSISTENCE,SCALE_VALUE]
    for key,token,allowed in entries():
        row={'key':key,'token':list(token) if isinstance(token,tuple) else token,
             'allowed_locations':sorted(allowed)}
        for name,method in [('actual',xr_settings.get_setting),
                            ('default',xr_settings.get_default_setting),
                            ('location',xr_settings.get_setting_location),
                            ('default_location',xr_settings.get_default_setting_location)]:
            row[name]=typed_call(method,token)
        location=row['location'].get('value')
        valid=row['location'].get('type')=='str' and location in allowed
        row['location_allowed_exactly']=valid
        if valid: resolved.append(location)
        else: result['mapping_errors'].append({'key':key,'location':row['location']})
        paths=set()
        for name in ('location','default_location'):
            path=row[name].get('value')
            if type(path) is str and path.startswith('/') and len(path)<=256:
                paths.add(path)
            else: row[name+'_raw_status']='NOT_EXECUTED invalid/missing bounded absolute path'
        row['raw_carb']={path:typed_call(carb_settings.get,path) for path in sorted(paths)}
        result['tokens'].append(row)
    result['resolved_targets']=sorted(resolved)
    result['unique_nineteen_targets']=len(resolved)==19 and len(set(resolved))==19
    if not result['unique_nineteen_targets']:
        result['mapping_errors'].append({'reason':'Missing or colliding nineteen actual targets'})
    result['raw_prior_or_current']={path:typed_call(carb_settings.get,path) for path in sorted(set(resolved))}
    return result

def native_safety_readbacks(snapshot_result):
    """Summarize actual types; no replacement for production or enable call."""
    rows={row['key']:row for row in snapshot_result['tokens']}
    failures=[]
    if snapshot_result['persistence'].get('value') is not False or snapshot_result['persistence'].get('type')!='bool':
        failures.append('startup persistence must be actual False/bool')
    if snapshot_result['mapping_errors']: failures.append('actual transient location mapping unavailable/unsafe')
    for key in OVERRIDES:
        value=rows[key]['actual']
        if value.get('value') is not False or value.get('type')!='bool': failures.append(key+' native readback must be False/bool')
    for key,expected in [('runtime','system'),('system/display','OpenXR')]:
        value=rows[key]['actual']
        if value.get('value')!=expected or value.get('type')!='str': failures.append(key+' native value mismatch')
    return failures
