import json
import unittest
from test_xr_participant_projection import p, wire, ready, execute
from test_xr_gateway_protocol import wire as v1wire


def encode(payload,kind="result"):
    return p.encode(kind,"xr-client","a"*32,"b"*32,1,payload,version=2)


class ParticipantProtocolTests(unittest.TestCase):
    def test_v1_shapes_remain_exact_and_v2_profile_is_pinned(self):
        legacy=dict(host_revision=1,state="ARMED",epoch=0,selected_id="demo",ready=True)
        p.encode("result","xr-client","a"*32,"b"*32,1,legacy)
        with self.assertRaises(p.ProtocolError): encode(legacy)
        for version,raw in ((1,wire()),(2,v1wire()),(True,v1wire()),(3,wire())):
            with self.assertRaises(p.ProtocolError): p.decode(raw,version=version)
        host,*_=ready(); safe=execute(host,"status",{})
        encode(safe)
        with self.assertRaises(p.ProtocolError): p.encode("result","xr-client","a"*32,"b"*32,1,safe)

    def test_every_v2_response_rejects_researcher_fields_paths_and_exceptions(self):
        host,*_=ready(); status=execute(host,"status",{})
        families=[("result",status),("result",dict(version=2,commands=["status"],host_revision=1)),
                  ("result",dict(entries=[dict(id="demo",label="Approved")],next_cursor=None,host_revision=1)),
                  ("error",dict(code="load_failed",host_revision=1,status=status["status"]))]
        for kind,payload in families:
            encode(payload,kind)
            for key in ("state","epoch","participant_id","path","exception","hmi","condition"):
                with self.subTest(kind=kind,key=key),self.assertRaises(p.ProtocolError):
                    encode(dict(payload,**{key:"C:/private/secret"}),kind)
        for key in ("logger","time","scenario","condition","exception"):
            with self.assertRaises(p.ProtocolError): encode(dict(status,status=dict(status["status"],**{key:"secret"})))
        self.assertNotIn("private",encode(status).lower())

    def test_v2_structured_outcomes_match_correlated_requests(self):
        host,*_=ready()
        self.assertEqual(execute(host,"status",{})["outcome"],p.OUTCOMES["status"])
        for command in ("START","RESET","ABORT"):
            result=execute(host,command); self.assertEqual(result["outcome"],p.OUTCOMES[command]); encode(result)
        with self.assertRaises(p.ProtocolError): encode(dict(result,outcome="success"))
        # Browser request-specific outcome correlation is exercised by participant.test.mjs.

    def test_v2_text_duplicate_keys_types_and_size_boundaries(self):
        raw=wire()
        for bad in (raw.replace('"version": 2','"version": 2,"version":2'),raw.replace('"version": 2','"version":true'),raw+"{}",b" "*2049):
            with self.assertRaises(p.ProtocolError): p.decode(bad,version=2)
        for key in ("client_id","session_id","request_id"):
            for suffix in ("\n","\ud800"):
                value=json.loads(raw); value[key]+=suffix
                with self.assertRaises(p.ProtocolError): p.decode(json.dumps(value),version=2)
        host,*_=ready(); result=execute(host,"status",{})
        for key in p.FLAGS:
            with self.assertRaises(p.ProtocolError): encode(dict(result,status=dict(result["status"],**{key:1})))
        for label in ("Notice: demo","Demo:example","Profile: approved","At 9:30 — démonstration"):
            encode(dict(entries=[dict(id="a",label=label)],next_cursor=None,host_revision=1))
        for label in ("é"*81,"\ud800","x\n","C:/secret","C:secret","FILE:secret","use mailto:user","urn:private","data:text","custom://secret"):
            with self.assertRaises(p.ProtocolError): encode(dict(entries=[dict(id="a",label=label)],next_cursor=None,host_revision=1))
