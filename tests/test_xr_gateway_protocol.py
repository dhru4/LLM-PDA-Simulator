"""Frozen v1 wire obligations and shared deterministic fixtures."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app_exts/llmpda.xr.gateway"))
from llmpda_xr_gateway import protocol as p

GRANT = "G" * 43  # Synthetic test input, not a deployable enrollment secret.


def wire(kind="status", payload=None, *, sequence=2, session="a" * 32, request=None):
    if payload is None:
        payload = {}
    return p.compact(dict(version=1, type=kind, client_id="xr-client", session_id=session,
                          request_id=request or format(sequence, "032x"), sequence=sequence, payload=payload))


def hello(nonce="b" * 32, **kwargs):
    return wire("hello", dict(grant=GRANT, client_nonce=nonce), sequence=1, session=None, **kwargs)


class Clock:
    def __init__(self): self.now = 0.
    def __call__(self): return self.now
    def advance(self, amount): self.now += amount


class ProtocolTests(unittest.TestCase):
    def test_exact_envelope_and_payload_shapes(self):
        cases = [("status", {}), ("catalog", {"cursor": 0}),
                 ("select", {"selection_id": "Demo.one", "host_revision": 0})]
        cases += [(x, {"host_revision": 0}) for x in ("START", "RESET", "ABORT")]
        self.assertEqual(p.decode(hello()).type, "hello")
        for kind, payload in cases:
            self.assertEqual(p.decode(wire(kind, payload)).type, kind)
            for key in payload:
                invalid = dict(payload); del invalid[key]
                with self.assertRaises(p.ProtocolError): p.decode(wire(kind, invalid))
            with self.assertRaises(p.ProtocolError): p.decode(wire(kind, dict(payload, unknown=1)))
        decoded = p.decode(wire())
        with self.assertRaises(TypeError): decoded.payload["x"] = 1

    def test_utf8_duplicate_keys_unknown_fields_nonfinite_and_bool_int_rejected(self):
        invalid = [b"\xff", "\ufeff" + wire(), wire() + "{}", wire().replace('"version":1', '"version":1,"version":1'),
                   wire().replace('"version":1', '"version":true'), wire().replace('"sequence":2', '"sequence":true'),
                   wire().replace('"payload":{}', '"payload":{"__proto__":{}}'),
                   wire().replace('"payload":{}', '"payload":{"x":NaN}')]
        for raw in invalid:
            with self.subTest(raw=raw), self.assertRaises(p.ProtocolError): p.decode(raw)
        for key in ("client_id", "request_id", "session_id"):
            value = json.loads(wire()); value[key] += "\n"
            with self.assertRaises(p.ProtocolError): p.decode(json.dumps(value))
        value = json.loads(wire()); value["timestamp"] = {"clock_domain":"browser_monotonic_ms", "value":True}
        with self.assertRaises(p.ProtocolError): p.decode(json.dumps(value))
        with self.assertRaises(p.ProtocolError): p.decode(wire().replace('"xr-client"','"\\ud800"'))

    def test_wire_payload_depth_and_catalog_boundaries(self):
        with self.assertRaises(p.ProtocolError): p.decode(b" " * 2049)
        p.decode(wire("catalog", {"cursor":63}))
        for cursor in (-1,64,True,1.1):
            with self.assertRaises(p.ProtocolError): p.decode(wire("catalog", {"cursor":cursor}))
        value = dict(entries=[dict(id="a",label="A"),dict(id="b",label="B")], next_cursor=2, host_revision=0)
        p.encode("result","xr-client","a"*32,"c"*32,1,value)
        value["entries"].append(dict(id="c",label="C"))
        with self.assertRaises(p.ProtocolError): p.encode("result","xr-client","a"*32,"c"*32,1,value)
        with self.assertRaises(p.ProtocolError): p.decode(wire("status", {"a":{"b":{"c":{}}}}))
        with self.assertRaises(p.ProtocolError): p.decode(wire("status", {"a":"x"*1024}))

    def test_versions_types_commands_and_path_code_gaze_injection_rejected(self):
        for kind in ("exec", "gaze", "result", "error", "start", "omni.kit.quit"):
            with self.assertRaises(p.ProtocolError): p.decode(wire(kind))
        for selection in ("/World/Vehicle", "C:/secret", "__import__('os')", "a\n", "a;quit()"):
            with self.assertRaises(p.ProtocolError): p.decode(wire("select", dict(selection_id=selection, host_revision=0)))
        for version in (0,2,1.0,True,"1"):
            value = json.loads(wire()); value["version"] = version
            with self.assertRaises(p.ProtocolError): p.decode(json.dumps(value))
