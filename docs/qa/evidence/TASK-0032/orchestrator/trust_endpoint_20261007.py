"""Bounded owned HTTPS-only trust probe; no simulator launch or authentication."""
import json, sys, time
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');PRIVATE=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
sys.path.insert(0,str(ROOT))
from tools.serve_xr_participant import load_config, ParticipantServer
config,control=load_config(PRIVATE/'interface.json')
server=ParticipantServer(config,control)
try:
    server.start()
    print(json.dumps({'https_probe_ready':True,'origin':config['origin']}),flush=True)
    deadline=time.monotonic()+300
    while time.monotonic()<deadline and not (PRIVATE/'stop-trust-probe').exists():
        server.stop.wait(.25)
finally:
    server.shutdown()
    print(json.dumps({'https_probe_clean_shutdown':True}),flush=True)
