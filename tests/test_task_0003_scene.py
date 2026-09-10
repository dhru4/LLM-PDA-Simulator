import ast
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "scenes" / "highway_v4_physics.usda"
AUTHORING = ROOT / "development" / "scene_setup_v6.py"
TRAFFIC_NAMES = (
    "CenterFrontVehicle", "CenterRearVehicle", "LeftFrontVehicle",
    "LeftRearVehicle", "RightFrontVehicle", "RightRearVehicle",
)


def _balanced_block(text, declaration):
    start = text.index(declaration)
    brace = text.index("{", start)
    depth = 0
    for index in range(brace, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    raise AssertionError(f"Unclosed block for {declaration}")


class Task0003SceneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = SCENE.read_text(encoding="utf-8")
        cls.authoring = AUTHORING.read_text(encoding="utf-8")

    def test_scene_has_exactly_six_unique_traffic_controller_roots(self):
        for name in TRAFFIC_NAMES:
            self.assertEqual(self.scene.count(f'def Xform "{name}"'), 1, name)
        controller_roots = re.findall(
            r'def Xform "([A-Za-z]+Vehicle)"\s*\(\s*prepend apiSchemas = '
            r'\["PhysicsRigidBodyAPI", "PhysicsCollisionAPI"\]',
            self.scene,
        )
        self.assertEqual(set(controller_roots), set(TRAFFIC_NAMES))
        self.assertEqual(len(controller_roots), 6)

    def test_new_scene_root_matches_existing_traffic_representation(self):
        block = _balanced_block(self.scene, 'def Xform "CenterRearVehicle"')
        self.assertIn('prepend apiSchemas = ["PhysicsRigidBodyAPI", "PhysicsCollisionAPI"]', block)
        self.assertIn("bool physics:collisionEnabled = 1", block)
        self.assertIn("bool physics:kinematicEnabled = 1", block)
        self.assertIn("bool physics:rigidBodyEnabled = 1", block)
        self.assertIn("double3 xformOp:translate = (0, 0, -2400)", block)
        collision = _balanced_block(block, 'def Cube "CollisionEnvelope"')
        self.assertIn("bool physics:collisionEnabled = 1", collision)
        self.assertIn("float3 xformOp:scale = (180, 120, 420)", collision)
        self.assertIn("double3 xformOp:translate = (0, 60, 0)", collision)
        silver_binding = (
            "rel material:binding = "
            "</World/DrivingDemo/Materials/TrafficSilver>"
        )
        self.assertEqual(block.count(silver_binding), 4)
        self.assertNotIn(
            "rel material:binding = </World/DrivingDemo/Materials/TrafficRed>",
            block,
        )

    def test_authoring_source_has_one_synchronized_spec(self):
        module = ast.parse(self.authoring)
        specs = None
        for node in module.body:
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == "traffic_specs"
                for target in node.targets
            ):
                specs = node.value
                break
        self.assertIsInstance(specs, ast.Tuple)
        observed = []
        for item in specs.elts:
            self.assertIsInstance(item, ast.Tuple)
            observed.append(tuple(ast.literal_eval(value) if index < 3 else value.id
                                  for index, value in enumerate(item.elts)))
        self.assertEqual(len(observed), 6)
        self.assertEqual(sum(spec[0] == "CenterRearVehicle" for spec in observed), 1)
        self.assertIn(("CenterRearVehicle", 0, -2400, "MAT_TRAFFIC_SILVER"), observed)


if __name__ == "__main__":
    unittest.main()
