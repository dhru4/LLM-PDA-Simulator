"""Static official package inspection only, never imports or executes downloaded code."""
import urllib.request,hashlib,json,zipfile,io
from pathlib import Path,PurePosixPath
out=Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-warning-dependency-static')
specs=[('omni.kit.scene_view.xr','00c488ae.wx64.r.cp312'),('omni.kit.scene_view.xr_utils','00c488ae')]
receipts=[]
for name,target in specs:
    metadata=out/('v3-1-'+name+'.json')
    items=[json.loads(line.split(' ',1)[1]) for line in metadata.read_text().splitlines()]
    selected=[i for i in items if i['package']['metadata']==target]
    if len(selected)!=1:raise ValueError('exact_target')
    item=selected[0];url=item['package']['archivePath']
    if not url.startswith('https://d4i3qtqj3r0z5.cloudfront.net/'+name+'-'):raise ValueError('registry_origin')
    with urllib.request.urlopen(url,timeout=20) as response:data=response.read(12*1024*1024+1)
    if len(data)>12*1024*1024:raise ValueError('archive_bound')
    archive=out/(name+'.zip');archive.write_bytes(data)
    extracted=[];total=0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        infos=z.infolist()
        if len(infos)>1500 or sum(x.file_size for x in infos)>48*1024*1024:raise ValueError('expanded_bound')
        for info in infos:
            pure=PurePosixPath(info.filename)
            if pure.is_absolute() or '..' in pure.parts or '\\' in info.filename:raise ValueError('unsafe_member')
            if pure.suffix not in ('.py','.pyi','.toml','.md'):continue
            payload=z.read(info);total+=len(payload)
            path=out/'static-source'/name/Path(*pure.parts)
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
            extracted.append({'path':str(path.relative_to(out)),'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
    receipts.append({'package':item['package'],'dependencies':item['dependencies'],
                     'metadata_sha256':hashlib.sha256(metadata.read_bytes()).hexdigest(),
                     'archive_bytes':len(data),'archive_sha256':hashlib.sha256(data).hexdigest(),
                     'static_extracted_bytes':total,'static_files':extracted,'executed':False,'installed':False})
(out/'package-acquisition-receipt.json').write_text(json.dumps(receipts,indent=2)+'\n',encoding='utf-8')
print(json.dumps([{k:v for k,v in x.items() if k!='static_files'} for x in receipts]))
