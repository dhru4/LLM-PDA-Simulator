import json,hashlib,shutil,zipfile,stat
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent;RUN=OUT/'browser_run';RUN.mkdir(exist_ok=True)
assert not (RUN/'launch.py').exists() and not (RUN/'launch.json').exists()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
BASE=ROOT/'logs/xr-task7-warning-runtime-qa15';BASE.mkdir(exist_ok=False);PACKAGE='omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312';DEST=BASE/PACKAGE;DEST.mkdir()
archive=ROOT/'logs/xr-task7-warning-dependency-static/omni.kit.scene_view.xr.zip';assert sha(archive)=='c9e8e498e50e230a7de00ecdc724f30085ebdbaefaf18a67e59cbe956d5d8445'
metadata=ROOT/'logs/xr-task7-warning-dependency-static/v3-1-omni.kit.scene_view.xr.json';assert sha(metadata)=='6a7c843bb5a3a3d6d29c94b320cd6fa1609569d10e72ce49dff8942aced5f05f'
with zipfile.ZipFile(archive) as z:
 entries=z.infolist();assert len(entries)<=1500 and sum(i.file_size for i in entries)<=48*1024*1024
 for i in entries:
  p=PurePosixPath(i.filename);assert not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and ':' not in i.filename
  assert stat.S_IFMT(i.external_attr>>16)!=stat.S_IFLNK
  dest=DEST/Path(*p.parts);assert dest.resolve().is_relative_to(DEST.resolve())
  if i.is_dir():dest.mkdir(parents=True,exist_ok=True);continue
  dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open('xb') as stream:stream.write(z.read(i))
receipt={'id':PACKAGE,'path':str(DEST),'folder':str(BASE),'archive_sha256':sha(archive),'metadata_sha256':sha(metadata),'files':{str(p.relative_to(DEST)).replace('\\','/'):sha(p) for p in sorted(DEST.rglob('*')) if p.is_file()},'isolated':True,'pinned_release_changed':False}
(RUN/'package_manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
OLD=OUT.parent/'qa_cycle_15/browser_run';H=OUT.parent/'implementation/repair_15/native_warning_helper_r2'
for n in ('cleanup_credentials.py','cleanup_owned.ps1'):shutil.copyfile(OLD/n,RUN/n)
for n in ('native_observer.py','observation.py'):shutil.copyfile(H/n,RUN/n)
launch=(OLD/'launch.py').read_text();launch=launch.replace("command=launcher.build_command(KIT)+['--/log/file='+str(OUT/'kit.log'),'--exec',str(OUT/'native_observer.py')]","command=launcher.build_command(KIT)+['--ext-folder',json.loads((OUT/'package_manifest.json').read_text())['folder'],'--/log/file='+str(OUT/'kit.log'),'--exec',str(OUT/'bootstrap.py')]")
assert "str(OUT/'bootstrap.py')" in launch;(RUN/'launch.py').write_text(launch)
print('Isolated exact official package extracted; frozen native helpers copied. No native execution or credentials.')
