"""Only two named public package metadata indexes; no Kit imports/install/launch."""
import urllib.request,urllib.error,gzip,hashlib,json
from pathlib import Path
out=Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-warning-dependency-static')
out.mkdir(parents=True,exist_ok=True)
rows=[]
registries=['https://ovextensionsprod.blob.core.windows.net/exts/kit/prod/110.3/shared',
            'https://ovextensionsprod.blob.core.windows.net/exts/kit/prod/sdk/110.3/00c488ae']
names=['omni.kit.scene_view.xr','omni.kit.scene_view.xr_utils']
for ordinal,base in enumerate(registries):
    for name in names:
        url=base+'/v2/packages/'+name+'.gz'
        row={'url':url,'package':name,'registry_ordinal':ordinal}
        try:
            with urllib.request.urlopen(url,timeout=15) as response:
                data=response.read(8*1024*1024+1)
            if len(data)>8*1024*1024:raise ValueError('compressed_bound')
            plain=gzip.decompress(data)
            if len(plain)>16*1024*1024:raise ValueError('plain_bound')
            path=out/('v3-'+str(ordinal)+'-'+name+'.json')
            path.write_bytes(plain)
            row.update(status='downloaded',compressed_bytes=len(data),bytes=len(plain),sha256=hashlib.sha256(plain).hexdigest(),path=str(path))
        except urllib.error.HTTPError as error:
            row.update(status='HTTP_ERROR',http_status=error.code)
        except Exception as error:
            row.update(status='ERROR',error_name=type(error).__name__)
        rows.append(row)
(out/'metadata-fetch-v3-receipt.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows))
