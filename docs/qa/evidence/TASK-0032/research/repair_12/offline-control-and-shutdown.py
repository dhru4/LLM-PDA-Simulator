"""Synthetic offline source reproduction only; no Kit/network/native imports."""
import ast,asyncio,json,sys
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'tests'))
from test_xr_interface_preparation import host_fixture,wire,Clock,Sessions,Dispatcher,GRANT,p

class Journal:
    schema='llmpda_xr_command_audit_v2'
    def status(self):return dict(failed=False,ready=True,capacity=True)

fixtures=[];facts=[]
for name,delays in [('normal',[.27,.27]),('status_expired',[2.876960,.27]),('catalog_expired',[.27,2.876960])]:
    host,service,_,_,permissions=host_fixture();clock=Clock()
    dispatch=Dispatcher(host,Sessions(GRANT,'xr-client',permissions,clock=clock,protocol_version=4),clock=clock,journal=Journal())
    dispatch.update()
    generation=dispatch.receive(wire('hello',dict(grant=GRANT,client_nonce='b'*32),sequence=1,session=None),upgraded_at=clock())
    hello_wire=dispatch.take_reply(generation).wire
    hello=p.decode(hello_wire,server=True,version=4)
    sid=dispatch.sessions.current.session_id
    responses=[dict(request='hello',type=hello.type,payload=json.loads(hello_wire)['payload'])]
    for seq,(command,delay) in enumerate(zip(('status','catalog'),delays),2):
        dispatch.receive(wire(command,{'cursor':0} if command=='catalog' else {},sequence=seq,session=sid),generation)
        clock.advance(delay);dispatch.update()
        response_wire=dispatch.take_reply(generation).wire
        response=p.decode(response_wire,server=True,version=4)
        responses.append(dict(request=command,type=response.type,payload=json.loads(response_wire)['payload']))
        if response.type=='error':break
    facts.append(dict(case=name,response_types=[r['type'] for r in responses],
        terminal_request=responses[-1]['request'],terminal_code=responses[-1]['payload'].get('code'),
        session_retained=dispatch.sessions.valid(generation),mutations=list(service.mutations)))
    fixtures.append(dict(name=name,responses=responses))
(OUT/'synthetic-control-fixtures.json').write_text(json.dumps(fixtures,indent=2)+'\n',encoding='utf-8')

async def shutdown_reproduction():
    tree=ast.parse((ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py').read_text(encoding='utf-8'))
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ParticipantExtension')
    fn=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='on_shutdown')
    scope={'_active':None};exec(compile(ast.Module(body=[fn],type_ignores=[]),'actual_source_shutdown','exec'),scope)
    loop=asyncio.get_running_loop();caught=[];old=loop.get_exception_handler()
    loop.set_exception_handler(lambda _,context:caught.append(type(context.get('exception')).__name__))
    try:
        task=loop.create_future();gateway=SimpleNamespace(shutdown=lambda:None)
        owner=SimpleNamespace(gateway=gateway,media=SimpleNamespace(stop=lambda:task),failure_code=None)
        scope['_active']=owner;scope['on_shutdown'](owner)
        owner.__dict__.clear() # Faithful documented installed Kit teardown boundary.
        task.set_result(True);await asyncio.sleep(0)
        return dict(instance_cleared=True,task_result=True,exception_names=caught,
                    guard_retained=scope['_active'] is owner)
    finally:loop.set_exception_handler(old)

receipt=dict(synthetic_only=True,native_or_browser_launched=False,control=facts,shutdown=asyncio.run(shutdown_reproduction()))
assert receipt['shutdown']['exception_names']==['AttributeError']
assert all(not row['mutations'] for row in facts)
(OUT/'offline-python-result.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
