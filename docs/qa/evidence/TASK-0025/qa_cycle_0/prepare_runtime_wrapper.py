from pathlib import Path
import hashlib,json,tomllib
root=Path.cwd();out=root/'docs/qa/evidence/TASK-0025/qa_cycle_0'
original=(root/'tools/qa/run_runtime_probe.ps1').read_text(encoding='utf-8')
modified=original.replace("$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\\..')).Path", "$repositoryRoot = 'D:\\ov\\LLM-PDA-Simulator'")
modified=modified.replace("$probePath = Join-Path $PSScriptRoot 'kit_runtime_probe.py'", "$probePath = Join-Path $PSScriptRoot 'desktop_graph_probe.py'")
modified=modified.replace('    $Experience,\n    "--/app/exts/devPaths=$devPathsJson",','    $Experience,\n    \'--ext-folder\', \'D:/ov/kit-app-template/_build/windows-x86_64/release/exts\',\n    \'--ext-folder\', \'D:/ov/kit-app-template/_build/windows-x86_64/release/extscache\',\n    \'--ext-folder\', \'D:/ov/LLM-PDA-Simulator/apps\',\n    \'--/app/extensions/registryEnabled=false\',\n    "--/app/exts/devPaths=$devPathsJson",')
modified=modified.replace('    $startInfo.UseShellExecute = $false','    $startInfo.UseShellExecute = $false\n    $startInfo.WindowStyle = [System.Diagnostics.ProcessWindowStyle]::Hidden')
assert original!=modified and '--ext-folder' in modified and "$repositoryRoot = 'D:" in modified
(out/'run_desktop_smoke.ps1').write_text(modified,encoding='utf-8')
probe='''"""QA-only read-only startup graph observer, then unchanged accepted Kit smoke probe."""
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
'''
(out/'desktop_graph_probe.py').write_text(probe,encoding='utf-8')
import difflib
(out/'runtime_wrapper_delta.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),modified.splitlines(True),fromfile='tools/qa/run_runtime_probe.ps1',tofile='qa_cycle_0/run_desktop_smoke.ps1')),encoding='utf-8')
print('QA wrapper prepared; accepted production harness unchanged')
