from pathlib import Path
import json

private=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task8').resolve()
keys={'repo_root','kit_root','interface_template','run_root','websockets_path','ca_certificate','certificate','private_key','control_config'}
for name in ['local-control.template.json','local-interface.template.json','lan-control.template.json','lan-interface.template.json','qa-local.profile.json','launcher.profile.json']:
    path=private/name
    value=json.loads(path.read_text())
    for key in set(value)&keys:
        value[key]=str(Path(value[key]).resolve())
    path.write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps({'canonical_private_root':str(private),'canonical_profile':str(private/'launcher.profile.json'),'only_new_task8_setup_updated':True}))
