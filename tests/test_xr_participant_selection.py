import dataclasses
import unittest
from test_xr_participant_projection import fixture, ready, select, execute, bundle, p, RuntimeState, participant


class SelectionTests(unittest.TestCase):
    def test_valid_selection_calls_existing_prepare_once(self):
        host,service,*_=fixture(); result=select(host)
        self.assertEqual(service.mutations,["select"])
        self.assertEqual(result["outcome"],"selected")
        self.assertEqual(result["status"]["selected_id"],"demo")
        self.assertTrue(result["status"]["scenarioLoaded"])
        self.assertFalse(result["status"]["ready"])
        self.assertEqual(service.sources["scenario"],{"scenario_name":"internal"})

    def test_unknown_id_and_invalid_state_preserve_binding_without_mutation(self):
        host,service,*_=ready(); selected=host.selected; revision=host.revision
        with self.assertRaises(p.ProtocolError) as caught: select(host,"unknown")
        self.assertEqual(caught.exception.code,"unknown_selection")
        self.assertIs(host.selected,selected); self.assertEqual(host.revision,revision)
        execute(host,"START"); count=len(service.mutations); selected=host.selected
        with self.assertRaises(p.ProtocolError) as caught: select(host)
        self.assertEqual(caught.exception.code,"invalid_state")
        self.assertIs(host.selected,selected); self.assertEqual(len(service.mutations),count)

    def test_partial_load_failure_clears_binding_and_false_readiness(self):
        for failure in ("false","exception"):
            host,service,*_=ready(); old=service.prepare_trial
            def partial(*args,**kwargs):
                old(*args,**kwargs)
                if failure=="exception": raise RuntimeError("C:/private/secret")
                return False,[],[],None
            service.prepare_trial=partial
            with self.assertRaises(p.ProtocolError) as caught: select(host)
            self.assertEqual(str(caught.exception),"load_failed")
            self.assertEqual(service.mutations,["select","select"])
            view=host.participant_status(True,p.COMMANDS)
            self.assertTrue(view["scenarioLoaded"]); self.assertIsNone(view["selected_id"])
            self.assertFalse(view["ready"]); self.assertFalse(view["startAllowed"])
            self.assertIsNone(host.selection_context); self.assertIsNone(host.selection_sources)

    def test_repeated_selection_reprepares_and_invalidates_warning(self):
        host,service,*_=ready(); artifact=service.artifact; revision=host.revision
        result=select(host)
        self.assertEqual(service.mutations,["select","select"])
        self.assertIsNone(service.artifact); self.assertIsNotNone(artifact)
        self.assertGreater(host.revision,revision); self.assertFalse(result["status"]["ready"])
        service.prepare_locally(); host.observe(); self.assertTrue(host.snapshot["ready"])

    def test_catalog_unique_ids_optional_description_and_utf8_budget(self):
        host,*_=fixture(); page=execute(host,"catalog",{"cursor":0})
        self.assertEqual(page["entries"],[{"id":"demo","label":"Approved demo","description":"Approved description"}])
        participant.validate_catalog([bundle(label="é"*80,description="é"*80),bundle(id="second",label="界"*53,description="界"*53)])
        participant.validate_catalog([bundle(label="Notice: demo",description="Demo:example"),bundle(id="other",label="Profile: approved",description="At 9:30 — démonstration")])
        with self.assertRaises(p.ProtocolError): participant.validate_catalog([bundle(),bundle()])
        for text in ("é"*81,"界"*54,"C:/secret","C:secret","https:secret","FILE:secret","use mailto:user","urn:private","data:text","custom://secret","bad\\path","bad\nlabel","bad\u202elabel","\ud800","<b>"):
            with self.subTest(text=repr(text)),self.assertRaises(p.ProtocolError):
                participant.validate_catalog([dataclasses.replace(bundle(),label=text)])
        for description in (None,"",123,"x"*161):
            with self.assertRaises(p.ProtocolError):
                participant.validate_catalog([bundle(description=description)])
        participant.validate_catalog([dataclasses.replace(bundle(),description=None)])
