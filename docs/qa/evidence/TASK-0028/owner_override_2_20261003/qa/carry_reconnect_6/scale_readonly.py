"""Public read-only scale observations; no native import/call at module load.

MPU field: NVIDIA core-concepts coordinate-system example, meters_per_unit.
Installed core109.1 wrappers: get_coordinate_system151, get_stage_coordinate_system162,
get_physical_to_virtual_world_transform413; input wrapper pose-desc147 and virtual-desc182.
Only detached observations; gain residuals are not a fabricated accuracy threshold.
"""
import math

def finite_matrix(value,plain):
    rows=plain(value)
    if rows is None or len(rows)!=4 or any(len(r)!=4 for r in rows):raise ValueError('Missing/non-4x4 public matrix')
    if not all(type(x) in (int,float) and math.isfinite(x) for r in rows for x in r):raise ValueError('Nonfinite public matrix')
    return rows

def observe(core,xrs,stage,plain,utc):
    result={'utc':utc(),'errors':[],'source_contract':'https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/core-concepts.html',
            'interpretation':'Ordinary potentially filtered physical descriptors versus virtual-world descriptors. Neither is gaze; no setter, transpose or silent unit conversion.'}
    def read(name,action):
        try:result[name]=action()
        except Exception as exc:
            row={'field':name,'status':'NOT_CAPTURED','type':type(exc).__name__,'message':str(exc)[:512]}
            result['errors'].append(row);result[name]=row
    def number(value):
        if type(value) not in (int,float) or not math.isfinite(value) or value<=0:raise ValueError('MPU missing/nonpositive/nonfinite')
        return {'value':value,'type':type(value).__name__}
    read('source_mpu',lambda:number(stage.GetMetadata('metersPerUnit')))
    read('stage_coordinate_mpu',lambda:number(core.get_stage_coordinate_system().meters_per_unit))
    read('xr_coordinate_mpu',lambda:number(core.get_coordinate_system().meters_per_unit))
    for key in ('scale/relative','scale/factor'):
        def setting(key=key):
            token=('profile/persistent/'+key,'vr');value=xrs.get_setting(token)
            return {'token':list(token),'value':plain(value),'type':type(value).__name__,'location':plain(xrs.get_setting_location(token))}
        read(key,setting)
    read('physical_to_virtual',lambda:finite_matrix(core.get_physical_to_virtual_world_transform(),plain))
    def device_pose(path):
        device=core.get_input_device(path)
        if device is None:raise ValueError('Public input device unavailable: '+path)
        def desc(value):
            flags=value.validity_flags
            if isinstance(flags,bool):raise TypeError('Boolean validity flags unsupported')
            flags=int(flags)
            matrix=finite_matrix(value.pose_matrix,plain)
            return {'validity_flags':flags,'position_orientation_valid':flags&3==3,'matrix':matrix,
                    'translation':plain(value.pose_matrix.ExtractTranslation())}
        return {'physical':desc(device.get_pose_desc()),'virtual_world':desc(device.get_virtual_world_pose_desc())}
    for label,path in (('head','/user/head'),('left_eye','/user/eye/left'),('right_eye','/user/eye/right')):
        read(label,lambda path=path:device_pose(path))
    if isinstance(result.get('physical_to_virtual'),list) and 'value' in result.get('source_mpu',{}):
        m=result['physical_to_virtual'];expected=1/result['source_mpu']['value']
        gains=[math.sqrt(sum(m[i][j]**2 for j in range(3))) for i in range(3)]
        result['linear_gain']={'row_norms':gains,'expected_stage_units_per_physical_metre':expected,
                               'raw_residuals':[g-expected for g in gains],
                               'acceptance':'Raw representation retained; no invented epsilon/accuracy PASS from these numbers or metadata alone.'}
    return result
