"""Fresh official Task7 dependency acquisition, static inspection only."""
import hashlib,json,tarfile,urllib.request
from pathlib import Path
OUT=Path(__file__).resolve().parent
items={
    "cloudxr-6.1.0.tgz":"https://api.ngc.nvidia.com/v2/resources/nvidia/cloudxr-js/versions/6.1.0/files/nvidia-cloudxr-6.1.0.tgz?download=true",
    "iwer-2.2.1.tgz":"https://registry.npmjs.org/iwer/-/iwer-2.2.1.tgz",
}
receipts={}
for name,url in items.items():
    with urllib.request.urlopen(url,timeout=30) as response:
        data=response.read(8*1024*1024+1)
        if len(data)>8*1024*1024: raise ValueError("archive bound")
    digest=hashlib.sha256(data).hexdigest()
    if name.startswith("iwer"):
        assert digest=="a72c6359226cabfb0fcbfdd9c5e83d253807e0e8e0453dd75d427b13a4d0a053"
    (OUT/name).write_bytes(data)
    with tarfile.open(OUT/name,"r:gz") as archive:
        members={m.name:{"bytes":m.size,"sha256":hashlib.sha256(archive.extractfile(m).read()).hexdigest()}
                 for m in archive.getmembers() if m.isfile()}
    receipts[name]={"url":url,"sha256":digest,"bytes":len(data),"members":members}
    print(name,digest,flush=True)
(OUT/"fresh-dependencies.json").write_text(json.dumps(receipts,indent=2)+"\n")
