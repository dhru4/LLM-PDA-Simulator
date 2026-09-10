import random

import omni.usd
import omni.timeline

from pxr import (
    Gf,
    Sdf,
    UsdGeom,
    UsdLux,
    UsdPhysics,
    UsdShade,
)


# =========================================================
# LLM-PDA SCENE SETUP V6
# MINI-SIM STYLE RURAL HIGHWAY + MATERIAL / VEGETATION / TRAFFIC PASS
#
# Keeps the experimental geometry/traffic paths from V3/V4,
# but improves the participant-facing scene:
#   - darker asphalt + paved shoulders
#   - dirt + wider grass terrain
#   - guardrails + delineators
#   - less regular trees + bushes
#   - distant tree line + low hills
#   - simple procedural clouds
#   - visual road/terrain continuation beyond the 600 m trial area
#   - lightweight car-shaped traffic visuals
#   - daylight lighting
#   - NO buildings / city assets
#
# IMPORTANT:
#   The working PhysX ego is preserved at:
#       /World/WizardVehicle1/Vehicle
#
#   The stable traffic prim paths remain unchanged so
#   traffic_simulation_v3.py and perception_v3.py can still use them.
# =========================================================


# =========================================================
# STAGE
# =========================================================

stage = omni.usd.get_context().get_stage()

if stage is None:
    raise RuntimeError("No USD stage is currently open.")

# RERUN SAFETY: scene geometry must never be rebuilt while PhysX is running.
timeline = omni.timeline.get_timeline_interface()
if timeline.is_playing():
    timeline.stop()
    print("Timeline was playing and has been stopped for a clean scene rebuild.")

# If these subscriptions happen to live in the same Script Editor namespace,
# release them before deleting the prims they observe/control.
for _subscription_name in (
    "_traffic_control_subscription",
    "_traffic_subscription",
    "_perception_subscription",
    "_perception_v2_subscription",
    "_perception_v3_subscription",
):
    if _subscription_name in globals():
        globals()[_subscription_name] = None

UsdGeom.SetStageMetersPerUnit(stage, 0.01)  # centimeters
UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)


# =========================================================
# ROOTS
# =========================================================

ROOT_PATH = "/World/DrivingDemo"
ENV_PATH = f"{ROOT_PATH}/Environment"
ROAD_PATH = f"{ROOT_PATH}/RoadSystem"
MAT_PATH = f"{ROOT_PATH}/Materials"
LIGHT_PATH = f"{ROOT_PATH}/Lighting"

old = stage.GetPrimAtPath(ROOT_PATH)
if old.IsValid():
    stage.RemovePrim(ROOT_PATH)

# Clean up known misplaced V4/V5 helper roots only when they carry
# signatures from our generated highway scene.  This prevents old visual
# content from surviving beside /World/DrivingDemo after a failed run.
def remove_legacy_generated_root(path, signature_children):
    prim = stage.GetPrimAtPath(path)
    if not prim.IsValid():
        return

    if any(stage.GetPrimAtPath(f"{path}/{child}").IsValid() for child in signature_children):
        stage.RemovePrim(path)
        print(f"Removed legacy generated root: {path}")

remove_legacy_generated_root(
    "/World/Environment",
    ("Trees", "Bushes", "Clouds", "HorizonHills", "LeftGuardrailBeam"),
)
remove_legacy_generated_root(
    "/World/Lighting",
    ("Sun", "SkyFill"),
)
remove_legacy_generated_root(
    "/World/RoadSystem",
    ("Road", "LeftShoulder", "RightShoulder"),
)
remove_legacy_generated_root(
    "/World/Materials",
    ("Asphalt", "Grass", "GuardrailMetal"),
)

UsdGeom.Xform.Define(stage, ROOT_PATH)
UsdGeom.Xform.Define(stage, ENV_PATH)
UsdGeom.Xform.Define(stage, ROAD_PATH)
UsdGeom.Xform.Define(stage, MAT_PATH)
UsdGeom.Xform.Define(stage, LIGHT_PATH)


# =========================================================
# MATERIALS
# =========================================================

def make_preview_material(
    name,
    color,
    roughness=0.7,
    metallic=0.0,
    opacity=1.0,
    emissive=None,
):
    material_path = f"{MAT_PATH}/{name}"
    shader_path = f"{material_path}/Shader"

    material = UsdShade.Material.Define(stage, material_path)
    shader = UsdShade.Shader.Define(stage, shader_path)
    shader.CreateIdAttr("UsdPreviewSurface")

    shader.CreateInput(
        "diffuseColor",
        Sdf.ValueTypeNames.Color3f,
    ).Set(Gf.Vec3f(*[float(v) for v in color]))

    shader.CreateInput(
        "roughness",
        Sdf.ValueTypeNames.Float,
    ).Set(float(roughness))

    shader.CreateInput(
        "metallic",
        Sdf.ValueTypeNames.Float,
    ).Set(float(metallic))

    shader.CreateInput(
        "opacity",
        Sdf.ValueTypeNames.Float,
    ).Set(float(opacity))

    if emissive is not None:
        shader.CreateInput(
            "emissiveColor",
            Sdf.ValueTypeNames.Color3f,
        ).Set(Gf.Vec3f(*[float(v) for v in emissive]))

    shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
    material.CreateSurfaceOutput().ConnectToSource(
        shader.ConnectableAPI(),
        "surface",
    )

    return material


def bind_material(prim, material):
    UsdShade.MaterialBindingAPI.Apply(prim).Bind(material)


MAT_ASPHALT = make_preview_material(
    "Asphalt",
    (0.045, 0.048, 0.052),
    roughness=0.96,
)
MAT_ASPHALT_DARK = make_preview_material(
    "AsphaltDarkVariation",
    (0.036, 0.039, 0.043),
    roughness=0.98,
)
MAT_ASPHALT_LIGHT = make_preview_material(
    "AsphaltLightVariation",
    (0.055, 0.057, 0.060),
    roughness=0.97,
)
MAT_RUMBLE = make_preview_material(
    "RumbleStrip",
    (0.115, 0.115, 0.110),
    roughness=0.96,
)
MAT_SHOULDER = make_preview_material(
    "ShoulderAsphalt",
    (0.072, 0.074, 0.076),
    roughness=0.98,
)
MAT_DIRT = make_preview_material(
    "RoadsideDirt",
    (0.29, 0.21, 0.12),
    roughness=1.0,
)
MAT_DIRT_LIGHT = make_preview_material(
    "RoadsideDirtLight",
    (0.36, 0.28, 0.17),
    roughness=1.0,
)
MAT_GRASS = make_preview_material(
    "Grass",
    (0.10, 0.28, 0.075),
    roughness=1.0,
)
MAT_GRASS_DARK = make_preview_material(
    "GrassDark",
    (0.065, 0.20, 0.050),
    roughness=1.0,
)
MAT_GRASS_FAR = make_preview_material(
    "GrassFar",
    (0.12, 0.25, 0.10),
    roughness=1.0,
)
MAT_WHITE = make_preview_material(
    "RoadPaintWhite",
    (0.90, 0.90, 0.86),
    roughness=0.76,
)
MAT_GUARDRAIL = make_preview_material(
    "GuardrailMetal",
    (0.34, 0.36, 0.39),
    roughness=0.46,
    metallic=0.70,
)
MAT_POST = make_preview_material(
    "DelineatorPost",
    (0.82, 0.82, 0.79),
    roughness=0.70,
)
MAT_POST_DARK = make_preview_material(
    "DelineatorDark",
    (0.045, 0.045, 0.04),
    roughness=0.85,
)
MAT_TREE_TRUNK = make_preview_material(
    "TreeTrunk",
    (0.21, 0.12, 0.05),
    roughness=1.0,
)
MAT_TREE_LEAF_1 = make_preview_material(
    "TreeLeaf1",
    (0.055, 0.22, 0.045),
    roughness=1.0,
)
MAT_TREE_LEAF_2 = make_preview_material(
    "TreeLeaf2",
    (0.09, 0.30, 0.065),
    roughness=1.0,
)
MAT_TREE_LEAF_3 = make_preview_material(
    "TreeLeaf3",
    (0.12, 0.34, 0.08),
    roughness=1.0,
)
MAT_CONIFER = make_preview_material(
    "ConiferNeedles",
    (0.035, 0.15, 0.045),
    roughness=1.0,
)
MAT_BUSH = make_preview_material(
    "Bush",
    (0.065, 0.22, 0.05),
    roughness=1.0,
)
MAT_HILL_1 = make_preview_material(
    "DistantHill1",
    (0.14, 0.27, 0.13),
    roughness=1.0,
)
MAT_HILL_2 = make_preview_material(
    "DistantHill2",
    (0.18, 0.31, 0.16),
    roughness=1.0,
)
MAT_CLOUD = make_preview_material(
    "Cloud",
    (0.90, 0.92, 0.94),
    roughness=1.0,
    emissive=(0.08, 0.08, 0.08),
)
MAT_TIRE = make_preview_material(
    "TireRubber",
    (0.018, 0.018, 0.018),
    roughness=0.98,
)
MAT_GLASS = make_preview_material(
    "WindowGlass",
    (0.045, 0.075, 0.095),
    roughness=0.22,
    metallic=0.08,
)
MAT_TRAFFIC_RED = make_preview_material(
    "TrafficRed",
    (0.52, 0.035, 0.020),
    roughness=0.40,
    metallic=0.25,
)
MAT_TRAFFIC_SILVER = make_preview_material(
    "TrafficSilver",
    (0.43, 0.45, 0.46),
    roughness=0.38,
    metallic=0.40,
)
MAT_TRAFFIC_DARK = make_preview_material(
    "TrafficDark",
    (0.07, 0.08, 0.09),
    roughness=0.46,
    metallic=0.28,
)
MAT_TRAFFIC_GOLD = make_preview_material(
    "TrafficGold",
    (0.47, 0.27, 0.045),
    roughness=0.43,
    metallic=0.28,
)
MAT_TRAFFIC_GREEN = make_preview_material(
    "TrafficGreen",
    (0.035, 0.28, 0.105),
    roughness=0.43,
    metallic=0.22,
)
MAT_TAILLIGHT = make_preview_material(
    "TailLight",
    (0.48, 0.01, 0.008),
    roughness=0.28,
    emissive=(0.22, 0.005, 0.002),
)
MAT_HEADLIGHT = make_preview_material(
    "HeadLight",
    (0.82, 0.82, 0.76),
    roughness=0.20,
    emissive=(0.18, 0.18, 0.14),
)
MAT_BUMPER = make_preview_material(
    "BumperDark",
    (0.025, 0.027, 0.030),
    roughness=0.82,
)
MAT_COLLISION_INVISIBLE = make_preview_material(
    "InvisibleTrafficCollision",
    (0.0, 0.0, 0.0),
    roughness=1.0,
    opacity=0.0,
)


# =========================================================
# GEOMETRY HELPERS
# =========================================================

def make_box(
    path,
    position,
    dimensions,
    material=None,
    collision=False,
    visible=True,
):
    cube = UsdGeom.Cube.Define(stage, path)
    cube.CreateSizeAttr(1.0)

    xform = UsdGeom.Xformable(cube.GetPrim())
    xform.AddTranslateOp().Set(
        Gf.Vec3d(
            float(position[0]),
            float(position[1]),
            float(position[2]),
        )
    )
    xform.AddScaleOp().Set(
        Gf.Vec3f(
            float(dimensions[0]),
            float(dimensions[1]),
            float(dimensions[2]),
        )
    )

    if material is not None:
        bind_material(cube.GetPrim(), material)

    if collision:
        api = UsdPhysics.CollisionAPI.Apply(cube.GetPrim())
        api.CreateCollisionEnabledAttr().Set(True)

    if not visible:
        # Visibility does not disable PhysX collision.  This is more reliable
        # than relying on PreviewSurface opacity in RTX Real-Time.
        UsdGeom.Imageable(cube.GetPrim()).CreateVisibilityAttr().Set(
            UsdGeom.Tokens.invisible
        )

    return cube


def make_sphere(
    path,
    position,
    radius_cm,
    scale,
    material,
):
    sphere = UsdGeom.Sphere.Define(stage, path)
    sphere.CreateRadiusAttr(float(radius_cm))

    xform = UsdGeom.Xformable(sphere.GetPrim())
    xform.AddTranslateOp().Set(Gf.Vec3d(*[float(v) for v in position]))
    xform.AddScaleOp().Set(Gf.Vec3f(*[float(v) for v in scale]))
    bind_material(sphere.GetPrim(), material)
    return sphere


def make_cylinder(
    path,
    position,
    radius_cm,
    height_cm,
    material,
    axis=UsdGeom.Tokens.y,
):
    cyl = UsdGeom.Cylinder.Define(stage, path)
    cyl.CreateAxisAttr(axis)
    cyl.CreateRadiusAttr(float(radius_cm))
    cyl.CreateHeightAttr(float(height_cm))

    xform = UsdGeom.Xformable(cyl.GetPrim())
    xform.AddTranslateOp().Set(Gf.Vec3d(*[float(v) for v in position]))
    bind_material(cyl.GetPrim(), material)
    return cyl


def make_cone(
    path,
    position,
    radius_cm,
    height_cm,
    material,
):
    cone = UsdGeom.Cone.Define(stage, path)
    cone.CreateAxisAttr(UsdGeom.Tokens.y)
    cone.CreateRadiusAttr(float(radius_cm))
    cone.CreateHeightAttr(float(height_cm))
    xform = UsdGeom.Xformable(cone.GetPrim())
    xform.AddTranslateOp().Set(Gf.Vec3d(*[float(v) for v in position]))
    bind_material(cone.GetPrim(), material)
    return cone


# =========================================================
# ROAD GEOMETRY
#
# Trial/scenario region remains -100 m ... +500 m.
# The participant-facing road and terrain continue farther so
# the horizon does not visibly terminate at +500 m.
# =========================================================

SCENARIO_START_Z_CM = -10000
SCENARIO_END_Z_CM = 50000

VISUAL_START_Z_CM = -20000
VISUAL_END_Z_CM = 100000
VISUAL_LENGTH_CM = VISUAL_END_Z_CM - VISUAL_START_Z_CM
VISUAL_CENTER_Z_CM = (VISUAL_START_Z_CM + VISUAL_END_Z_CM) / 2.0

ROAD_HALF_WIDTH_CM = 525
SHOULDER_WIDTH_CM = 150
SHOULDER_OUTER_X_CM = ROAD_HALF_WIDTH_CM + SHOULDER_WIDTH_CM
DIRT_OUTER_X_CM = 1050
GRASS_OUTER_X_CM = 12000

GUARDRAIL_X_CM = 710
GUARDRAIL_VISUAL_END_Z_CM = 90000
GUARDRAIL_LENGTH_CM = GUARDRAIL_VISUAL_END_Z_CM - VISUAL_START_Z_CM
GUARDRAIL_CENTER_Z_CM = (VISUAL_START_Z_CM + GUARDRAIL_VISUAL_END_Z_CM) / 2.0


# =========================================================
# ROAD + SHOULDERS
# =========================================================

make_box(
    f"{ROAD_PATH}/Road",
    (0, 0.0, VISUAL_CENTER_Z_CM),
    (1050, 2.0, VISUAL_LENGTH_CM),
    MAT_ASPHALT,
)

shoulder_center_x = ROAD_HALF_WIDTH_CM + SHOULDER_WIDTH_CM / 2.0

for side_name, sign in (("Left", -1), ("Right", 1)):
    make_box(
        f"{ROAD_PATH}/{side_name}Shoulder",
        (sign * shoulder_center_x, 0.0, VISUAL_CENTER_Z_CM),
        (SHOULDER_WIDTH_CM, 2.0, VISUAL_LENGTH_CM),
        MAT_SHOULDER,
    )


# =========================================================
# DIRT + GRASS
# =========================================================

dirt_width = DIRT_OUTER_X_CM - SHOULDER_OUTER_X_CM
dirt_center = SHOULDER_OUTER_X_CM + dirt_width / 2.0

grass_width = GRASS_OUTER_X_CM - DIRT_OUTER_X_CM
grass_center = DIRT_OUTER_X_CM + grass_width / 2.0

for side_name, sign in (("Left", -1), ("Right", 1)):
    make_box(
        f"{ENV_PATH}/{side_name}Dirt",
        (sign * dirt_center, 0.0, VISUAL_CENTER_Z_CM),
        (dirt_width, 2.0, VISUAL_LENGTH_CM),
        MAT_DIRT,
    )

    # A narrow lighter dirt band keeps the shoulder edge from
    # looking like a single perfectly uniform strip.
    make_box(
        f"{ENV_PATH}/{side_name}DirtOuterBand",
        (sign * (DIRT_OUTER_X_CM - 45), 0.05, VISUAL_CENTER_Z_CM),
        (90, 1.9, VISUAL_LENGTH_CM),
        MAT_DIRT_LIGHT,
    )

    make_box(
        f"{ENV_PATH}/{side_name}Grass",
        (sign * grass_center, 0.0, VISUAL_CENTER_Z_CM),
        (grass_width, 2.0, VISUAL_LENGTH_CM),
        MAT_GRASS,
    )

    # Extra far terrain beyond the main tree zone.
    make_box(
        f"{ENV_PATH}/{side_name}FarTerrain",
        (sign * 18000, -0.25, VISUAL_CENTER_Z_CM),
        (12000, 1.5, VISUAL_LENGTH_CM),
        MAT_GRASS_FAR,
    )


# =========================================================
# SUBTLE ROAD SURFACE VARIATION + RUMBLE STRIPS
#
# Broad, low-contrast longitudinal patches keep the asphalt from
# reading as one perfectly flat gray slab without requiring external
# texture assets. They are visual-only and slightly above the road.
# =========================================================

road_variation_specs = (
    (-430, -12000, 115, 37000, MAT_ASPHALT_DARK),
    (-80, 9000, 145, 52000, MAT_ASPHALT_LIGHT),
    (285, 25000, 105, 42000, MAT_ASPHALT_DARK),
    (-275, 60000, 135, 34000, MAT_ASPHALT_LIGHT),
    (95, 76000, 120, 28000, MAT_ASPHALT_DARK),
)

for i, (x, z, width, length, material) in enumerate(road_variation_specs):
    make_box(
        f"{ROAD_PATH}/AsphaltVariation_{i}",
        (x, 1.15, z),
        (width, 0.35, length),
        material,
    )

for side_name, x in (("Left", -545), ("Right", 545)):
    make_box(
        f"{ROAD_PATH}/{side_name}RumbleStrip",
        (x, 1.25, VISUAL_CENTER_Z_CM),
        (32, 0.40, VISUAL_LENGTH_CM),
        MAT_RUMBLE,
    )


# =========================================================
# LANE MARKINGS + EDGE LINES
# =========================================================

marker_number = 0

for x in (-175, 175):
    for z in range(VISUAL_START_Z_CM + 1000, VISUAL_END_Z_CM + 1, 600):
        make_box(
            f"{ROAD_PATH}/LaneMarker_{marker_number}",
            (x, 1.65, z),
            (12, 1.0, 300),
            MAT_WHITE,
        )
        marker_number += 1

for side_name, x in (("Left", -515), ("Right", 515)):
    make_box(
        f"{ROAD_PATH}/{side_name}Boundary",
        (x, 1.65, VISUAL_CENTER_Z_CM),
        (14, 1.0, VISUAL_LENGTH_CM),
        MAT_WHITE,
    )


# =========================================================
# GUARDRAILS
# =========================================================

for side_name, sign in (("Left", -1), ("Right", 1)):
    x = sign * GUARDRAIL_X_CM

    # Reliable invisible collision wall.
    collision_cube = make_box(
        f"{ENV_PATH}/{side_name}GuardrailCollision",
        (x, 50, GUARDRAIL_CENTER_Z_CM),
        (28, 100, GUARDRAIL_LENGTH_CM),
        MAT_COLLISION_INVISIBLE,
        collision=True,
        visible=False,
    )

    # Visual beam.
    make_box(
        f"{ENV_PATH}/{side_name}GuardrailBeam",
        (x, 64, GUARDRAIL_CENTER_Z_CM),
        (18, 34, GUARDRAIL_LENGTH_CM),
        MAT_GUARDRAIL,
    )

    post_index = 0
    for z in range(VISUAL_START_Z_CM, GUARDRAIL_VISUAL_END_Z_CM + 1, 600):
        make_box(
            f"{ENV_PATH}/{side_name}GuardrailPost_{post_index}",
            (x, 38, z),
            (14, 76, 14),
            MAT_GUARDRAIL,
        )
        post_index += 1


# =========================================================
# DELINEATORS
# =========================================================

DELINEATOR_X_CM = 790

delineator_index = 0

for side_name, sign in (("Left", -1), ("Right", 1)):
    x = sign * DELINEATOR_X_CM

    for z in range(SCENARIO_START_Z_CM + 500, GUARDRAIL_VISUAL_END_Z_CM, 2500):
        base = f"{ENV_PATH}/{side_name}Delineator_{delineator_index}"

        make_box(
            f"{base}_Post",
            (x, 45, z),
            (12, 90, 12),
            MAT_POST,
        )

        make_box(
            f"{base}_Band",
            (x - sign * 7, 70, z),
            (5, 18, 14),
            MAT_POST_DARK,
        )

        delineator_index += 1


# =========================================================
# TREES + BUSHES
# =========================================================

random.seed(42)
UsdGeom.Xform.Define(stage, f"{ENV_PATH}/Trees")
UsdGeom.Xform.Define(stage, f"{ENV_PATH}/Bushes")

leaf_materials = (
    MAT_TREE_LEAF_1,
    MAT_TREE_LEAF_2,
    MAT_TREE_LEAF_3,
)


def make_tree(index, x_cm, z_cm, scale=1.0):
    tree_path = f"{ENV_PATH}/Trees/Tree_{index}"
    UsdGeom.Xform.Define(stage, tree_path)

    trunk_h = 270.0 * scale
    trunk_r = 18.0 * scale

    make_cylinder(
        f"{tree_path}/Trunk",
        (x_cm, trunk_h / 2.0, z_cm),
        trunk_r,
        trunk_h,
        MAT_TREE_TRUNK,
    )

    leaf_mat = leaf_materials[index % len(leaf_materials)]
    crown_y = trunk_h + 95.0 * scale

    # Three overlapping crowns look less like a perfect ball than V4.
    make_sphere(
        f"{tree_path}/CrownA",
        (x_cm, crown_y, z_cm),
        125.0 * scale,
        (1.00, 1.12, 0.88),
        leaf_mat,
    )
    make_sphere(
        f"{tree_path}/CrownB",
        (
            x_cm + random.uniform(-55, 55) * scale,
            crown_y + random.uniform(65, 100) * scale,
            z_cm + random.uniform(-40, 40) * scale,
        ),
        95.0 * scale,
        (1.05, 0.92, 1.00),
        leaf_mat,
    )
    make_sphere(
        f"{tree_path}/CrownC",
        (
            x_cm + random.uniform(-55, 55) * scale,
            crown_y + random.uniform(-30, 35) * scale,
            z_cm + random.uniform(-55, 55) * scale,
        ),
        82.0 * scale,
        (0.90, 1.00, 1.08),
        leaf_mat,
    )


def make_conifer(index, x_cm, z_cm, scale=1.0):
    tree_path = f"{ENV_PATH}/Trees/Conifer_{index}"
    UsdGeom.Xform.Define(stage, tree_path)

    trunk_h = 235.0 * scale
    make_cylinder(
        f"{tree_path}/Trunk",
        (x_cm, trunk_h / 2.0, z_cm),
        14.0 * scale,
        trunk_h,
        MAT_TREE_TRUNK,
    )

    make_cone(
        f"{tree_path}/Lower",
        (x_cm, trunk_h + 90.0 * scale, z_cm),
        120.0 * scale,
        245.0 * scale,
        MAT_CONIFER,
    )
    make_cone(
        f"{tree_path}/Upper",
        (x_cm, trunk_h + 205.0 * scale, z_cm),
        82.0 * scale,
        190.0 * scale,
        MAT_CONIFER,
    )


def make_bush(index, x_cm, z_cm, scale=1.0):
    make_sphere(
        f"{ENV_PATH}/Bushes/Bush_{index}",
        (x_cm, 48.0 * scale, z_cm),
        55.0 * scale,
        (1.35, 0.72, 1.00),
        MAT_BUSH,
    )


tree_index = 0
bush_index = 0

# Near/mid-distance trees: irregular spacing and offset.
for sign in (-1, 1):
    z = SCENARIO_START_Z_CM - 500

    while z < 85000:
        z += random.randint(1500, 2600)

        x_abs = random.uniform(1250, 2900)
        scale = random.uniform(0.72, 1.28)
        tree_z = z + random.uniform(-320, 320)
        if random.random() < 0.22:
            make_conifer(tree_index, sign * x_abs, tree_z, scale)
        else:
            make_tree(tree_index, sign * x_abs, tree_z, scale)
        tree_index += 1

        # Occasional second tree creates natural clusters instead of rows.
        if random.random() < 0.34:
            x2 = random.uniform(2200, 4800)
            z2 = z + random.uniform(-650, 650)
            s2 = random.uniform(0.72, 1.35)
            if random.random() < 0.20:
                make_conifer(tree_index, sign * x2, z2, s2)
            else:
                make_tree(tree_index, sign * x2, z2, s2)
            tree_index += 1

        if random.random() < 0.55:
            bx = random.uniform(1100, 2200)
            bz = z + random.uniform(-550, 550)
            make_bush(bush_index, sign * bx, bz, random.uniform(0.65, 1.25))
            bush_index += 1

# Distant, smaller tree line to break the flat horizon.
for sign in (-1, 1):
    for z in range(65000, VISUAL_END_Z_CM - 3000, 4200):
        x_abs = random.uniform(4500, 10000)
        make_tree(
            tree_index,
            sign * x_abs,
            z + random.uniform(-650, 650),
            random.uniform(0.48, 0.78),
        )
        tree_index += 1


# =========================================================
# DISTANT HILLS / RIDGELINE
#
# Low, non-colliding ellipsoids beyond the active experiment area.
# They are intentionally subtle; the road remains visually open.
# =========================================================

UsdGeom.Xform.Define(stage, f"{ENV_PATH}/HorizonHills")

hill_specs = (
    (-10500, -1800, 92000, 5200, (2.25, 0.58, 1.35), MAT_HILL_1),
    (-17500, -2600, 112000, 7600, (2.15, 0.60, 1.45), MAT_HILL_2),
    (10500, -1900, 98000, 5600, (2.35, 0.60, 1.30), MAT_HILL_2),
    (18000, -2700, 119000, 8000, (2.20, 0.62, 1.50), MAT_HILL_1),
    (-7000, -2600, 133000, 6000, (1.80, 0.52, 1.25), MAT_HILL_2),
    (7200, -2500, 136000, 6200, (1.85, 0.54, 1.30), MAT_HILL_2),
)

for i, (x, y, z, radius, scale, material) in enumerate(hill_specs):
    make_sphere(
        f"{ENV_PATH}/HorizonHills/Hill_{i}",
        (x, y, z),
        radius,
        scale,
        material,
    )


# =========================================================
# PROCEDURAL CLOUDS
#
# These are lightweight visual references in the otherwise uniform
# DomeLight background. Later, if desired, this can be replaced by
# an HDRI sky without changing the rest of the scene.
# =========================================================

UsdGeom.Xform.Define(stage, f"{ENV_PATH}/Clouds")

cloud_centers = (
    (-9200, 14500, 42000, 0.86),
    (-4200, 13200, 57000, 0.72),
    (7200, 15500, 69000, 1.02),
    (1500, 18000, 85000, 0.90),
    (-7800, 16500, 98000, 0.78),
)

for i, (cx, cy, cz, s) in enumerate(cloud_centers):
    cloud_path = f"{ENV_PATH}/Clouds/Cloud_{i}"
    UsdGeom.Xform.Define(stage, cloud_path)

    # Puffy overlapping ellipsoids instead of the very flat V5 blobs
    # that could read visually as flying saucers.
    blobs = (
        (0, 0, 0, 620, (1.55, 0.82, 1.00)),
        (-720, -60, 80, 520, (1.35, 0.74, 0.95)),
        (690, -40, -60, 540, (1.40, 0.76, 0.96)),
        (-260, 330, 20, 470, (1.08, 0.98, 0.92)),
        (280, 300, 10, 500, (1.12, 1.00, 0.95)),
    )

    for j, (ox, oy, oz, radius, blob_scale) in enumerate(blobs):
        make_sphere(
            f"{cloud_path}/Blob_{j}",
            (cx + ox * s, cy + oy * s, cz + oz * s),
            radius * s,
            blob_scale,
            MAT_CLOUD,
        )


# =========================================================
# DAYLIGHT
# =========================================================

sun = UsdLux.DistantLight.Define(stage, f"{LIGHT_PATH}/Sun")
sun.CreateIntensityAttr(2700.0)
sun.CreateAngleAttr(0.65)
sun.CreateColorAttr(Gf.Vec3f(1.0, 0.955, 0.89))

sun_xform = UsdGeom.Xformable(sun.GetPrim())
sun_xform.AddRotateXYZOp().Set(Gf.Vec3f(-42.0, 30.0, -16.0))

sky = UsdLux.DomeLight.Define(stage, f"{LIGHT_PATH}/SkyFill")
sky.CreateIntensityAttr(360.0)
sky.CreateColorAttr(Gf.Vec3f(0.48, 0.64, 0.82))


# =========================================================
# TRAFFIC VISUALS
#
# The root prim at each existing traffic path remains a Cube with
# the same collision envelope and translate op expected by
# traffic_simulation_v3.py. Its material is transparent.
# A child visual root cancels the parent collision scale, allowing
# normal centimeter-sized car geometry to move with the root.
# =========================================================

TRAFFIC_BOX_DIMS = (180.0, 120.0, 420.0)


def make_traffic_car(root_path, x_cm, z_cm, body_material):
    # Stable controller root.  traffic_simulation_v3.py only requires a
    # translate op at this exact path, so an Xform root is cleaner than
    # using a giant scaled Cube as both controller and visual parent.
    root = UsdGeom.Xform.Define(stage, root_path)
    root_xform = UsdGeom.Xformable(root.GetPrim())
    root_xform.AddTranslateOp().Set(
        Gf.Vec3d(float(x_cm), 0.0, float(z_cm))
    )

    # Hidden collision envelope.  The later traffic controller can apply
    # RigidBodyAPI to the root; this child remains the actual collider.
    make_box(
        f"{root_path}/CollisionEnvelope",
        (0, 60, 0),
        TRAFFIC_BOX_DIMS,
        material=None,
        collision=True,
        visible=False,
    )

    visual_path = f"{root_path}/Visual"
    UsdGeom.Xform.Define(stage, visual_path)

    # Lower body.
    make_box(
        f"{visual_path}/Body",
        (0, 58, 0),
        (178, 56, 408),
        body_material,
    )

    # Cabin/window volume.
    make_box(
        f"{visual_path}/CabinGlass",
        (0, 101, -18),
        (146, 48, 218),
        MAT_GLASS,
    )

    # Roof panel.
    make_box(
        f"{visual_path}/Roof",
        (0, 128, -18),
        (136, 9, 205),
        body_material,
    )

    # Hood and trunk.
    make_box(
        f"{visual_path}/Hood",
        (0, 78, 122),
        (168, 22, 135),
        body_material,
    )
    make_box(
        f"{visual_path}/Trunk",
        (0, 74, -155),
        (168, 20, 90),
        body_material,
    )

    # Front / rear bumpers and lamps add useful depth cues when following traffic.
    make_box(
        f"{visual_path}/RearBumper",
        (0, 42, -211),
        (166, 15, 12),
        MAT_BUMPER,
    )
    make_box(
        f"{visual_path}/FrontBumper",
        (0, 42, 211),
        (166, 15, 12),
        MAT_BUMPER,
    )

    for side_name, x in (("Left", -58), ("Right", 58)):
        make_box(
            f"{visual_path}/TailLight_{side_name}",
            (x, 69, -207),
            (42, 22, 8),
            MAT_TAILLIGHT,
        )
        make_box(
            f"{visual_path}/HeadLight_{side_name}",
            (x, 70, 207),
            (42, 20, 8),
            MAT_HEADLIGHT,
        )

    # Dark side window bands break up the boxy cabin silhouette.
    make_box(
        f"{visual_path}/RearWindow",
        (0, 104, -129),
        (138, 35, 6),
        MAT_GLASS,
    )
    make_box(
        f"{visual_path}/FrontWindow",
        (0, 104, 93),
        (138, 35, 6),
        MAT_GLASS,
    )

    # Valid USD identifiers only: no minus signs in prim names.
    wheel_specs = (
        ("LeftRear", -94, -132),
        ("LeftFront", -94, 132),
        ("RightRear", 94, -132),
        ("RightFront", 94, 132),
    )

    for wheel_name, wheel_x, wheel_z in wheel_specs:
        make_cylinder(
            f"{visual_path}/Wheel_{wheel_name}",
            (wheel_x, 33, wheel_z),
            33,
            24,
            MAT_TIRE,
            axis=UsdGeom.Tokens.x,
        )


traffic_specs = (
    ("CenterFrontVehicle", 0, 2400, MAT_TRAFFIC_RED),
    ("CenterRearVehicle", 0, -2400, MAT_TRAFFIC_SILVER),
    ("LeftFrontVehicle", -350, 3400, MAT_TRAFFIC_SILVER),
    ("LeftRearVehicle", -350, -3400, MAT_TRAFFIC_DARK),
    ("RightFrontVehicle", 350, 3800, MAT_TRAFFIC_GOLD),
    ("RightRearVehicle", 350, -4000, MAT_TRAFFIC_GREEN),
)

for name, x_cm, z_cm, material in traffic_specs:
    make_traffic_car(
        f"{ROOT_PATH}/{name}",
        x_cm,
        z_cm,
        material,
    )


# =========================================================
# VERIFY
# =========================================================

left_guardrail_collision = stage.GetPrimAtPath(
    f"{ENV_PATH}/LeftGuardrailCollision"
)
right_guardrail_collision = stage.GetPrimAtPath(
    f"{ENV_PATH}/RightGuardrailCollision"
)

left_has_collision = left_guardrail_collision.HasAPI(UsdPhysics.CollisionAPI)
right_has_collision = right_guardrail_collision.HasAPI(UsdPhysics.CollisionAPI)


# =========================================================
# FINISHED
# =========================================================

print("")
print("======================================")
print("LLM-PDA HIGHWAY V6 CREATED")
print("======================================")
print("")
print("SCENARIO REGION")
print("  Start Z: -100 m")
print("  End Z:   +500 m")
print("")
print("VISUAL CONTINUATION")
print("  Start Z: -200 m")
print("  End Z:   +1000 m")
print("  This is visual scenery, not a change to experiment logic.")
print("")
print("ENVIRONMENT")
print("  Rural highway only")
print("  Buildings: NONE")
print("  Trees:", tree_index)
print("  Bushes:", bush_index)
print("  Distant hills: YES")
print("  Procedural clouds: YES (layered cloud clusters)")
print("  Mixed deciduous/conifer vegetation: YES")
print("  Asphalt variation + rumble strips: YES")
print("")
print("TRAFFIC")
print("  Existing prim paths preserved")
print("  Lightweight sedan-like visuals added")
print("  Hidden child collision envelopes used")
print("")
print("GUARDRAIL")
print("  Position: +/- 7.10 m")
print("  Left collision:", left_has_collision)
print("  Right collision:", right_has_collision)
print("")
print("PHYSX EGO")
print("  /World/WizardVehicle1/Vehicle")
print("  Preserved")
print("")
print("NEXT")
print("  Run traffic_simulation_v3.py")
print("  Run perception_v3.py")
print("  Run cockpit_v1.py")
print("  Run driver_camera_v4.py")
print("")
print("TIP")
print("  Hide the Omniverse viewport grid for participant-facing screenshots.")
print("")
print("======================================")
