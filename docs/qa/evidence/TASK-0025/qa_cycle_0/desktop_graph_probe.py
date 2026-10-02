"""QA-only read-only startup graph observer, then unchanged accepted Kit smoke probe."""
from pathlib import Path
import json, runpy, traceback
import carb.settings, omni.kit.app
settings=carb.settings.get_settings()
app=omni.kit.app.get_app()
manager=app.get_extension_manager()
out=Path(settings.get_as_string('/llmPdaQa/evidencePath')).parent
try:
    exts=list(manager.get_extensions())
    graph={'app_filename':app.get_app_filename(),'app_name':app.get_app_name(),'kit_version':app.get_kit_version(),'registry_enabled':settings.get('/app/extensions/registryEnabled'),'folders':list(manager.get_folders()),'folders_core':settings.get('/app/exts/foldersCore'),'folders_setting':settings.get('/app/exts/folders'),'dev_paths':settings.get('/app/exts/devPaths'),'installed_extensions':exts}
    (out/'desktop_extension_graph.json').write_text(json.dumps(graph,indent=2,default=str),encoding='utf-8')
except Exception:
    (out/'graph_observer_failure.log').write_text(traceback.format_exc(),encoding='utf-8')
runpy.run_path('D:/ov/LLM-PDA-Simulator/tools/qa/kit_runtime_probe.py',run_name='__main__')
