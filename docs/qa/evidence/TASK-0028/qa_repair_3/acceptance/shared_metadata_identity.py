"""Targeted read-only identity of the one changed shared profile artifact."""
from pathlib import Path
import json,hashlib,os
HERE=Path(__file__).resolve().parent;ROOT=Path('D:/ov/LLM-PDA-Simulator')
run=next((HERE/'desktop_smoke').iterdir())
row=next(r for r in json.loads((run/'shared_profiles_after_independent.json').read_text()) if not r['matches'])
p=Path(row['path']);identity=[]
for part in [p,*p.parents][:12]:
    stat=part.lstat();identity.append({'logical':str(part),'canonical':str(part.resolve()),'attributes':getattr(stat,'st_file_attributes',None),'is_symlink':part.is_symlink(),'device':stat.st_dev,'inode':stat.st_ino,'mtime_ns':stat.st_mtime_ns})
provenance=json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text());pkg=next(x for x in provenance['resolved_packages'] if x['id'].startswith('omni.kit.uiapp-'))
target=Path(pkg['target'])/'config/extension.gen.toml';expected=next((x for x in pkg['files'] if x['path']=='config/extension.gen.toml'),None)
result={'path':str(p),'canonical':str(p.resolve()),'lineage':identity,'package_target':pkg['target'],'package_gen_expected':expected,'package_gen_actual':hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None,'samefile_as_resolved_package':target.is_file() and os.path.samefile(p,target),'claim_global_cache':'UNDETERMINED pending exact identity and approved boundary review'}
(run/'shared_generated_identity.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
