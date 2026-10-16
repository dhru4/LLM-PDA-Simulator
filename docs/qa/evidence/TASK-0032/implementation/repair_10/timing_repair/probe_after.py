"""Measure only fixed test connection/HTTP/shutdown durations; no payload capture."""
import json
from pathlib import Path
import socket
import sys
import time
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[7]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tests'));sys.path.insert(0,str(ROOT))
import test_xr_interface_web_host as host
receipts=[]
original=socket.create_connection
def measured(address,*args,**kwargs):
    before=time.monotonic()
    try:return original(address,*args,**kwargs)
    finally:receipts.append(dict(operation='tcp_connect',host=address[0],seconds=round(time.monotonic()-before,6)))
suite=unittest.TestSuite([host.WebHostTests('test_static_map_traversal_and_proxy_upstream_are_fixed')])
with patch.object(socket,'create_connection',measured):result=unittest.TextTestRunner(verbosity=2).run(suite)
receipt=dict(localhost_candidates=[dict(family=entry[0].name,address=entry[4][0]) for entry in socket.getaddrinfo('localhost',0,type=socket.SOCK_STREAM)],
             connections=receipts,successful=result.wasSuccessful())
(OUT/'probe-after-results.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt));sys.exit(0 if result.wasSuccessful() else 1)
