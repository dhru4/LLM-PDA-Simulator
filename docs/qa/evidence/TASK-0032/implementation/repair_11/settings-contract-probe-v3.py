"""PROPOSED ONLY. Execute through installed Kit only after Root freezes/approves.

No scene/service/profile/session/transport creation. Writes one checked-absent,
fixed non-XR operational settings prefix, then deletes that owned prefix only.
"""
import asyncio,ast,hashlib,json,time
from pathlib import Path
import carb.settings,carb.dictionary
import omni.kit.app
from omni.kit.xr.core import XRCore

ROOT=Path('D:/ov/LLM-PDA-Simulator')
OUT=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_11/probe_v3/native'
PREFIX='/exts/llmpda.xr.participant/repair11SettingsContractProbe'
APP=omni.kit.app.get_app()

def kind(value):
    return {type(None):'none',bool:'bool',int:'int',float:'float',str:'str',list:'list',tuple:'tuple',dict:'dict'}.get(type(value),'other')
def length(value):
    return min(65,len(value)) if type(value) in (str,list,tuple,dict) else None
def shape(value):
    if type(value) is list:return 'array_empty' if not value else 'array_nonempty'
    if type(value) is dict:return 'object_empty' if not value else 'object_nonempty'
    return 'none' if value is None else 'scalar'

async def probe():
    # A second invocation must never replace the first sealed receipt.
    if (OUT/'result.json').exists():
        APP.post_quit(1)
        return
    settings=carb.settings.get_settings();dictionary=carb.dictionary.get_dictionary()
    receipt={'executed':True,'settings_prefix_owned':False,'rows':[],
        'no_scene_service_session_browser_or_transport_requested':True,'cleanup_absent':False,'error_phase':None,'error_name':None}
    owns=False;phase='preconditions';code=1;began=time.monotonic()
    try:
        OUT.mkdir(parents=True,exist_ok=True)
        em=APP.get_extension_manager()
        if em.is_extension_enabled('llmpda.xr.participant') or em.is_extension_enabled('llm_pda.simulator'):
            raise ValueError('service_extension_enabled')
        if XRCore.get_singleton().is_xr_enabled():raise ValueError('xr_active')
        for profile in ('vr','ar'):
            if settings.get('/xr/profile/'+profile+'/enabled') is True:raise ValueError('profile_requested')
        if settings.get(PREFIX) is not None or settings.get_settings_dictionary(PREFIX) is not None:
            raise ValueError('prefix_preexists')
        source=ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py'
        receipt['source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
        tree=ast.parse(source.read_text(encoding='utf-8'))
        values=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
            and any(isinstance(t,ast.Name) and t.id=='VALUES' for t in n.targets))
        cases=[('plan_'+str(i),value,False) for i,value in enumerate(['cloudxr-webrtc',*values.values()],1)]
        cases += [('generic_empty_dict',{},False),('generic_empty_array',[],False),
            ('generic_nonempty_array',['probe-a','probe-b'],False),
            ('typed_empty_array',[],True),('typed_nonempty_array',['probe-a','probe-b'],True)]
        if len(cases)!=22:raise ValueError('case_count_changed')
        serializer=carb.dictionary.get_json_serializer()
        for label,value,typed in cases:
            if time.monotonic()-began>10:raise TimeoutError('bounded_work')
            path=PREFIX+'/'+label
            row={'case':label,'requested_type':kind(value),'requested_length':length(value),
                'observed_type':None,'observed_length':None,'python_equal':None,
                'item_type':None,'array_length':None,'child_count':None,
                'accessible_as_string_array':None,'json_shape':'unavailable',
                'subphase':'write','complete':False}
            receipt['rows'].append(row)
            item=None
            try:
                phase=row['subphase']='write'
                owns=True;receipt['settings_prefix_owned']=True
                if typed:settings.set_string_array(path,value)
                else:settings.set(path,value)
                phase=row['subphase']='get'
                observed=settings.get(path)
                row.update(observed_type=kind(observed),observed_length=length(observed),python_equal=observed==value)
                phase=row['subphase']='get_item'
                item=settings.get_settings_dictionary(path)
                if item is None:
                    row['item_type']='MISSING'
                    row['complete']=True
                    continue
                phase=row['subphase']='item_type'
                item_type=dictionary.get_item_type(item)
                phase=row['subphase']='enum'
                enums={getattr(carb.dictionary.ItemType,n):n for n in ('BOOL','INT','FLOAT','STRING','DICTIONARY','COUNT')}
                row['item_type']=enums.get(item_type,'OTHER')
                if item_type==carb.dictionary.ItemType.DICTIONARY:
                    phase=row['subphase']='array_length'
                    row['array_length']=min(65,dictionary.get_array_length(item))
                    phase=row['subphase']='child_count'
                    row['child_count']=min(65,dictionary.get_item_child_count(item))
                    phase=row['subphase']='array_access'
                    row['accessible_as_string_array']=dictionary.is_accessible_as_array_of(carb.dictionary.ItemType.STRING,item)
                if serializer is not None and item_type==carb.dictionary.ItemType.DICTIONARY:
                    phase=row['subphase']='serialize'
                    encoded=serializer.create_string_buffer_from_dictionary(item)
                    if type(encoded) is not str or len(encoded.encode('utf-8'))>4096:raise ValueError('serializer_bound')
                    phase=row['subphase']='parse_shape'
                    decoded=json.loads(encoded);row['json_shape']=shape(decoded)
                    del decoded,encoded
                elif item_type!=carb.dictionary.ItemType.DICTIONARY:
                    row['json_shape']='not_applicable'
                row['complete']=True
            finally:
                item=None
        phase='postconditions'
        if XRCore.get_singleton().is_xr_enabled():raise ValueError('xr_became_active')
        receipt['bounded_work_complete']=True;code=0
    except BaseException as error:
        receipt['error_phase']=phase
        name=type(error).__name__
        receipt['error_name']=name if name in ('ValueError','RuntimeError','TypeError','AttributeError','TimeoutError','CancelledError') else 'Other'
        # No exception object/text/stack or setting content is written.
    finally:
        if owns:
            try:
                settings.destroy_item(PREFIX)
                receipt['cleanup_absent']=settings.get(PREFIX) is None and settings.get_settings_dictionary(PREFIX) is None
            except BaseException:receipt['cleanup_absent']=False
            if not receipt['cleanup_absent']:code=1
        else:receipt['cleanup_absent']=settings.get(PREFIX) is None
        receipt['work_elapsed_s']=round(min(60,time.monotonic()-began),6)
        # Actual fresh public render receipt before app quit; no stage mutation.
        try:
            import omni.usd
            from omni.kit.viewport.utility import get_active_viewport
            context=omni.usd.get_context();viewport=get_active_viewport(usd_context_name='')
            if viewport is None or viewport.usd_context is not context:raise ValueError('viewport_missing')
            stage_id=context.get_stage_id()
            await asyncio.wait_for(context.next_frame_async(viewport,n_frames=2),30)
            if context.get_stage_id()!=stage_id:raise ValueError('stage_replaced')
            receipt['fresh_render_before_quit']=True
        except BaseException:receipt['fresh_render_before_quit']=False;code=1
        encoded=json.dumps(receipt,indent=2)
        if len(encoded.encode('utf-8'))>32768:raise ValueError('receipt_bound')
        (OUT/'result.json').write_text(encoded+'\n',encoding='utf-8')
        APP.post_quit(code)

asyncio.ensure_future(probe())
