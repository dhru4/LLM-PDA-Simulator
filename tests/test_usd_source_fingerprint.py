import json
from pathlib import Path
import tempfile
import unittest
from tools.usd_source_fingerprint import freeze,compare,discover

class TestUSDSourceFingerprint(unittest.TestCase):
    def test_closure_and_comparison(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); scene=root/'world.usda'; manifest=root/'interface.json'; asset=root/'texture.png'; child=root/'child.usda'
            scene.write_text('#usda 1.0\n( subLayers = [@child.usda@] )\n',encoding='utf-8'); child.write_text('#usda 1.0\n asset inputs:file = @texture.png@\n',encoding='utf-8');asset.write_bytes(b'texture');manifest.write_text('{}',encoding='utf-8')
            before=freeze(scene,manifest,root=root);self.assertEqual(len(before['files']),4);self.assertTrue(compare(before)['ok'])
            asset.write_bytes(b'changed');self.assertEqual(compare(before)['changed'],['texture.png']);asset.write_bytes(b'texture')
            child.unlink();self.assertEqual(compare(before)['deleted'],['child.usda']);self.assertIsNotNone(compare(before)['closure_error'])
            child.write_text('#usda 1.0\n asset inputs:file = @texture.png@\n',encoding='utf-8')
            new=root/'new.usda';new.write_text('#usda 1.0\n',encoding='utf-8');scene.write_text('#usda 1.0\n( subLayers = [@child.usda@, @new.usda@] )\n',encoding='utf-8')
            self.assertEqual(compare(before)['added'],['new.usda']);self.assertFalse(compare(before)['ok'])
            for token in ['https://example/x.usd','../outside.usda','missing.usda','pack.usdz[scene.usd]']:
                scene.write_text(f'#usda 1.0\n asset ref = @{token}@\n',encoding='utf-8')
                with self.assertRaises(ValueError):discover(scene,root=root)
            scene.write_bytes(b'PXR-USDC')
            with self.assertRaisesRegex(ValueError,'Binary USD'):discover(scene,root=root)

    def test_authoritative_scene_closure(self):
        root=Path(__file__).resolve().parents[1]
        snapshot=freeze(root/'scenes/highway_v4_physics.usda',root/'scenes/highway_v4_interface.json')
        self.assertEqual(set(snapshot['files']),{'scenes/highway_v4_physics.usda','scenes/highway_v4_interface.json'})
        self.assertTrue(compare(snapshot)['ok'])

if __name__=='__main__':unittest.main()
