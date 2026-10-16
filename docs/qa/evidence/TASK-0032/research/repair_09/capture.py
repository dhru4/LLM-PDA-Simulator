"""Read-only static receipts; no vendor execution, native launch, or QA claim."""
from pathlib import Path
import hashlib,json,urllib.request

ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def info(path):
    data=path.read_bytes();return {'bytes':len(data),'sha256':sha(data)}
cp=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_08/checkpoint-after.json'
expected=json.loads(cp.read_text())['files']
verification={k:info(ROOT/k) for k in expected}
assert len(verification)==51
assert all(v['sha256']==expected[k]['sha256'] for k,v in verification.items())
sdk=ROOT/'clients/xr_participant/vendor/cloudxr.js';s=sdk.read_text(encoding='utf-8')
spans=[('option consumption',1115120,1115960),('address/secure normalization',1016700,1017350),
       ('authority/resource prefix',904570,905270),('internal sign_in path',907985,908525),
       ('generic error-code mapping',545500,546330)]
log=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_8/browser_run/kit.log'
lines=log.read_text(encoding='utf-8',errors='replace').splitlines()
factory=[{'line':i+1,'text':x} for i,x in enumerate(lines) if 'Registered runtime service factory: cloudxr' in x or 'Successfully registered CloudXR' in x]
urls=[
 'https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/SessionOptions.html',
 'https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/quickstart.html',
 'https://docs.nvidia.com/cloudxr-sdk/release/6/usr_guide/cloudxr_runtime/runtime_mgmt_api.html']
docs=[]
for url in urls:
    try:
        with urllib.request.urlopen(url,timeout=20) as r:data=r.read(2*1024*1024+1)
        assert len(data)<=2*1024*1024
        docs.append({'url':url,'bytes':len(data),'sha256':sha(data),'hash_domain':'raw HTTPS response HTML, not normalized text'})
    except Exception as error:docs.append({'url':url,'retrieval_error_name':type(error).__name__})
selected=['clients/xr_participant/media.js','tools/serve_xr_participant.py',
 'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py',
 'app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py',
 'tests/test_xr_interface_composition.py','docs/XR_PARTICIPANT_INTERFACE.md',
 'docs/qa/evidence/TASK-0032/qa_cycle_8/browser_run/browser/media_failure.json',
 'docs/qa/evidence/TASK-0032/qa_cycle_8/browser_run/native_observer.py',
 'docs/qa/evidence/TASK-0032/qa_cycle_8/browser_run/native_current.json']
receipt={'task':'TASK-0032','cycle':9,'research_only':True,
 'checkpoint':{'path':str(cp.relative_to(ROOT)),**info(cp)},
 'source_count':len(verification),'source_51_unchanged':True,
 'sdk':{'path':str(sdk.relative_to(ROOT)),**info(sdk),'serverIP_count':s.count('serverIP'),
        'serverAddress_count':s.count('serverAddress'),
        'spans':[{'label':label,'start_character':a,'end_character':b,'text':s[a:b]} for label,a,b in spans]},
 'kit_log':{'path':str(log.relative_to(ROOT)),**info(log),'factory_lines':factory,
 'no_claim':'Registration is not proof that either runtime instance/listener was started.'},
 'inputs':{k:info(ROOT/k) for k in selected},'official_documents':docs,
 'scope_search':{'installed':'CloudXR6.0.8 public config/tests only, not DLL loading/reverse engineering',
                 'retained_media_owner_status':'Not recorded by QA8 native_observer.py; XR false alone is insufficient.'}}
vendor=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.xr.cloudxr-6.0.8+109.0.2.wx64.r.cp312')
receipt['installed_public_sources']={str(vendor/p):info(vendor/p) for p in [
    'config/extension.toml','omni/kit/xr/cloudxr/tests/cloudxr_test.py',
    'omni/kit/xr/cloudxr/tests/registration_test.py']}
(OUT/'observations.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'observations':info(OUT/'observations.json'),'source_51_unchanged':True,'docs':docs},indent=2))
