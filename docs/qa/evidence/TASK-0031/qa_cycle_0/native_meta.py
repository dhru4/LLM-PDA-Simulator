"""Added owner-required actual Meta connection and selection inspection gate.

No synthetic selector, WSS selection, GUI-policy edit or world mutation.
Root alone inspects/controls the existing Meta frontend while this owned Kit runs.
"""
import asyncio,importlib,json,os,pathlib,time,traceback
import omni.kit.app,omni.usd,omni.timeline
from omni.kit.xr.core import XRCore
from omni.kit.xr.system import openxr
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK31_QA_OUT']);APP=omni.kit.app.get_app()
REVIEW=ROOT/'docs/qa/evidence/TASK-0031/orchestrator/meta_ui/inspection_complete.json'
checks=[]
def check(name,ok,value=None):
 checks.append(dict(name=name,passed=bool(ok),observed=value,time=time.time()))
 (OUT/'native.json').write_text(json.dumps(dict(checks=checks),indent=2,default=str))
 assert ok,(name,value)
async def updates(n):
 for _ in range(n):await APP.next_update_async()
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 ctx=omni.usd.get_context();stage=ctx.get_stage();viewport=get_active_viewport('')
 assert stage is not None and viewport is not None and viewport.usd_context_name==''
 start=time.monotonic();await asyncio.wait_for(ctx.next_frame_async(viewport=viewport,n_frames=2),timeout=30)
 check('render_barrier_'+label,ctx.get_stage() is stage,{'seconds':time.monotonic()-start,'frames':2})
async def run():
 code=0;meta=None;gateway=None
 try:
  await updates(10);context=omni.usd.get_context()
  opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',opened[0]);await barrier('after_open')
  gateway=importlib.import_module('llmpda_xr_gateway.extension')._active
  meta=importlib.import_module('llmpda_xr_meta_simulator.extension')._active_instance
  core=XRCore.get_singleton()
  check('existing_adapter_and_gateway',meta is not None and gateway is not None and gateway.host.protocol_version==3)
  check('public_start_viewing',meta.start_viewing() is True)
  begin=time.monotonic();observation={}
  while time.monotonic()-begin<30:
   await updates(1);device=core.get_input_device('/user/head');handle=openxr.get_session_handle()
   observation=dict(xr_enabled=core.is_xr_enabled(),viewport_enabled=core.is_xr_viewport_enabled(),display_enabled=core.is_xr_display_enabled(),session_handle=handle,head_present=device is not None)
   if device is not None:observation['head_validity_flags']=device.get_pose_desc().validity_flags
   if observation['xr_enabled'] and observation['viewport_enabled'] and observation['display_enabled'] and isinstance(handle,int) and handle>0 and observation.get('head_validity_flags',0)&3==3:break
  check('actual_meta_native_connection',observation.get('xr_enabled') is True and observation.get('display_enabled') is True and observation.get('viewport_enabled') is True and observation.get('session_handle',0)>0 and observation.get('head_validity_flags',0)&3==3,observation)
  signal={'run_id':OUT.name,'kit_pid':os.getpid(),'utc':time.time(),'actual_native_observation':observation,'requested_action':'Inspect existing Meta frontend and attempt actual scenario selection; never substitute Node selection or create a selector','review_path':str(REVIEW)}
  (OUT/'meta_view_ready.json').write_text(json.dumps(signal,indent=2));print('TASK31_META_VIEW_READY '+json.dumps(signal),flush=True)
  deadline=time.monotonic()+110
  while time.monotonic()<deadline:
   if REVIEW.exists():
    review=json.loads(REVIEW.read_text())
    if review.get('run_id')==OUT.name:break
   await updates(1)
  else:raise AssertionError('Required actual Meta UI inspection receipt not supplied within bounded viewing window')
  (OUT/'root_meta_ui_review_copy.json').write_bytes(REVIEW.read_bytes())
  check('actual_meta_scenario_selection',review.get('selection_executed') is True and review.get('meta_ui_has_scenario_selection') is True,review)
 except Exception:
  code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  try:
   if meta is not None:
    pending=meta.stop_viewing('Task31 bounded actual Meta selection check complete')
    if pending is not None:await asyncio.wait_for(asyncio.shield(pending),timeout=20)
    core=XRCore.get_singleton();check('native_xr_disabled',not core.is_xr_enabled() and not core.is_xr_display_enabled())
   if gateway is not None:
    gateway.shutdown();check('gateway_writer_workers_released',not gateway.journal.status()['writer_alive'] and not gateway.server.workers and gateway.subscription is None)
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if omni.usd.get_context().get_stage() is not None:
    await barrier('before_close');await omni.usd.get_context().close_stage_async()
   await updates(5);check('stage_closed_without_save',omni.usd.get_context().get_stage() is None)
  except Exception:
   code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  (OUT/'quit.json').write_text(json.dumps(dict(code=code,time=time.time())));APP.post_quit(code)
asyncio.ensure_future(run())
