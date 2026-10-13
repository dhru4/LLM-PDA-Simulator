"""Version exact QA11 observer; do not execute its native entry point."""
import difflib,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6]
previous=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_11/browser_run/native_observer.py'
qa=previous.parent.parent
expected=json.loads((qa/'sealed_hashes.json').read_text(encoding='utf-8'))['browser_run/native_observer.py']
assert hashlib.sha256(previous.read_bytes()).hexdigest()==expected
old=previous.read_text(encoding='utf-8');source=old
source=source.replace('import asyncio,json,os,pathlib,time,traceback,hashlib,subprocess','import asyncio,json,os,pathlib,time,traceback,hashlib,subprocess,sys\nsys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))\nfrom observation import Observation,ProfileWindow')
start=source.index('def archive_logs(service):');end=source.index('def listener_rows():',start)
source=source[:start]+'''async def archive_logs(service,observer):
    logger=service.trial_status()['logger']
    observer.archive(tuple(logger.get(key) for key in ('last_saved_csv','last_saved_events')))

'''+source[end:]
source=source.replace('code=0;owner=None;service=None;trial_begin=None;frames=0;initial_media=None','code=0;owner=None;service=None;trial_begin=None;frames=0;initial_media=None;observer=Observation(OUT,{})')
source=source.replace('        deadline=time.monotonic()+780;last=0','''        from llmpda_xr_gateway.extension import GatewayOwner
        from llmpda_xr_gateway.dispatcher import Dispatcher
        from llmpda_xr_gateway.host import Host
        from llmpda_xr_gateway.lifecycle import LifecyclePipeline
        targets={(fn.__code__.co_filename,fn.__code__.co_qualname):label for label,fn in (
            ('gateway',GatewayOwner.update),('dispatcher',Dispatcher.update),('observe',Host.observe),('lifecycle',LifecyclePipeline.update))}
        observer.profile=ProfileWindow(targets)
        deadline=time.monotonic()+780;last=0''')
source=source.replace('            await updates(1);playing=', '            await updates(1);observer.tick();playing=')
source=source.replace("                last=time.monotonic();s=service.trial_status();window=", "                sample_began=time.perf_counter();last=time.monotonic();s=service.trial_status();window=")
source=source.replace("                samples.append(row);write('native_samples.json',samples);write('native_current.json',row)","                observer.sample(row,sample_began)")
source=source.replace('archive_logs(service)','await archive_logs(service,observer)')
source=source.replace("        try:\n            if service is not None and omni.timeline", "        if observer is not None:\n            try:cleanup_check('observer_evidence_quality',await observer.finish())\n            except Exception:cleanup_check('observer_evidence_quality',False)\n        try:\n            if service is not None and omni.timeline")
source=source.replace("});await archive_logs(service,observer)\n            write('media_before_disable.json'", "});await archive_logs(service,observer);await observer.finish()\n            write('media_before_disable.json'")
compile(source,'versioned_native_observer.py','exec')
with (HERE/'native_observer.py').open('x',encoding='utf-8',newline='\n') as stream:stream.write(source)
(HERE/'observer.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),source.splitlines(True),fromfile='QA11/native_observer.py',tofile='version2/native_observer.py')),encoding='utf-8')
(HERE/'provenance.json').write_text(json.dumps(dict(original=str(previous.relative_to(ROOT)),original_sha256=expected,versioned_sha256=hashlib.sha256((HERE/'native_observer.py').read_bytes()).hexdigest(),native_executed=False),indent=2),encoding='utf-8')
