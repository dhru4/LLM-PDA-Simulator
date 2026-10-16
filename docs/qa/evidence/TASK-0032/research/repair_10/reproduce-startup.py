"""Offline source reproduction only: public-shaped USD doubles, no Kit/DLL/run."""
import asyncio,hashlib,importlib.util,json,sys
from pathlib import Path
from types import ModuleType,SimpleNamespace

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
SOURCE=ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py'
spec=importlib.util.spec_from_file_location('task32_research_media',SOURCE)
media=importlib.util.module_from_spec(spec);spec.loader.exec_module(media)

async def run():
    effects=[];current=[None]
    settings=SimpleNamespace(get=lambda key:False if key=='/xr/persistence/enabled' else None,
        set=lambda *x:effects.append(('set',)),destroy_item=lambda *x:effects.append(('destroy',)))
    core=SimpleNamespace(is_xr_enabled=lambda:False)
    contract=SimpleNamespace(root_layer='highway_v4_physics.usda',meters_per_unit=.01)
    async def barrier():pass
    # Full current resolve_view evaluates the root/units guard against a public-
    # shaped anonymous root. UsdGeom is a double; no actual OpenUSD binding loaded.
    pxr=ModuleType('pxr');pxr.UsdGeom=SimpleNamespace(GetStageMetersPerUnit=lambda stage:.01)
    previous=sys.modules.get('pxr');sys.modules['pxr']=pxr
    try:
        owner=media.MediaOwner(core,object(),settings,None,lambda:current[0],contract,render_barrier=barrier)
        owner.update();none_status=owner.status();assert not owner.failed and not effects
        current[0]=SimpleNamespace(GetRootLayer=lambda:SimpleNamespace(realPath='',anonymous=True))
        owner.update();assert owner.failed and owner.closed and not effects
        await owner.stop_task
        anon_status=owner.status()
        assert anon_status=={'profile_owned':False,'anchor_owned':False,'stopping':False,
            'failed':True,'setting_count':0,'calibrations':0}
        current[0]=SimpleNamespace(GetRootLayer=lambda:SimpleNamespace(realPath=str(ROOT/'scenes/highway_v4_physics.usda')))
        owner.update();assert owner.closed and owner.failed and not effects
    finally:
        if previous is None:sys.modules.pop('pxr',None)
        else:sys.modules['pxr']=previous
    data={'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'no_stage_status':none_status,'anonymous_status_after_mock_cleanup':anon_status,
        'no_setting_profile_anchor_mutation':not effects,'later_stage_does_not_reopen_closed_owner':True,
        'classification':'OFFLINE_REPRODUCTION_OF_SOURCE_PATH_NOT_NATIVE_CAUSE_PROOF',
        'limitations':'Mock public USD/UsdGeom; cleanup barrier double. No native OpenUSD/Kit, rendering, session, device, service or simulator launched.'}
    (OUT/'startup-reproduction.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data,indent=2))
asyncio.run(run())
