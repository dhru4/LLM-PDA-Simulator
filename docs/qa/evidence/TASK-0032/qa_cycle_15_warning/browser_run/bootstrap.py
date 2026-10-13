"""Single admitted Kit entrypoint: public dependency check, then frozen observer."""
import sys,os,json,hashlib,runpy,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(os.environ['TASK32_QA_OUT']);ROOT=OUT.parents[5];sys.path.insert(0,str(ROOT))
import omni.kit.app,carb.settings
from tools import launch_kit1103 as base
app=omni.kit.app.get_app()
try:
 provenance=base.load_provenance();runtime=base.validate_live_runtime(app,carb.settings.get_settings(),provenance,verify_configs=True)
 recipe=json.loads((OUT/'package_manifest.json').read_text());manager=app.get_extension_manager();name='omni.kit.scene_view.xr'
 eid=manager.get_enabled_extension_id(name);info=manager.get_extension_dict(eid);path=Path(manager.get_extension_path(eid))
 assert info['package/packageId']==recipe['id'] and path.resolve()==Path(recipe['path']).resolve()
 sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
 assert all(sha(path/p)==h for p,h in recipe['files'].items())
 packages={p['id'].split('-',1)[0]:p for p in provenance['resolved_packages']};deps={}
 for name in ('omni.hydra.usdrt_delegate','omni.kit.viewport.registry','omni.kit.viewport.utility','omni.ui','omni.ui.scene','omni.usd','usdrt.scenegraph'):
  expected=packages[name];eid=manager.get_enabled_extension_id(name);info=manager.get_extension_dict(eid);p=Path(manager.get_extension_path(eid))
  assert info['package/packageId']==expected['id'] and p.resolve()==Path(expected['target']).resolve() and sha(p/'config/extension.toml')==expected['config_sha256']
  deps[name]={'id':expected['id'],'path':str(p),'config_sha256':expected['config_sha256']}
 (OUT/'native_package_admission.json').write_text(json.dumps({'passed':True,'utc':time.time(),'renderer':recipe,'unchanged_dependencies':deps,'runtime':runtime},indent=2))
except Exception as error:
 (OUT/'native_package_admission.json').write_text(json.dumps({'passed':False,'utc':time.time(),'error_name':type(error).__name__,'phase':'public_package_preflight'}))
 app.post_quit(1)
else:
 runpy.run_path(str(OUT/'native_observer.py'),run_name='__main__')
