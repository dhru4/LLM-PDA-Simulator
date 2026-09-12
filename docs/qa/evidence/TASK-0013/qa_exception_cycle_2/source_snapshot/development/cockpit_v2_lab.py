import omni.usd
import omni.timeline

from pxr import UsdGeom, UsdShade, Gf, Sdf


# =========================================================
# COCKPIT V2 - LAB CONFIGURATION
#
# Goals:
#   - More road visibility
#   - No virtual steering wheel (physical lab wheel is used)
#   - Smaller / cleaner windshield framing
#   - Functional RTX reflective mirrors
#   - Rear-view mirror reflective face oriented toward driver
#   - Side mirrors moved slightly inward so they remain visible
#
# RERUN SAFETY:
#   This script stops the timeline, removes the entire
#   /SimulatorCabin tree, and rebuilds it from scratch.
# =========================================================


stage = omni.usd.get_context().get_stage()

if stage is None:
    raise RuntimeError("No USD stage is currently open.")


timeline = omni.timeline.get_timeline_interface()

if timeline.is_playing():
    timeline.stop()
    print("Timeline stopped before cockpit rebuild.")


# =========================================================
# PATHS
# =========================================================

EGO_PATH = "/World/WizardVehicle1/Vehicle"
CABIN_PATH = EGO_PATH + "/SimulatorCabin"
CHASSIS_RENDER_PATH = EGO_PATH + "/ChassisRender"


ego_prim = stage.GetPrimAtPath(EGO_PATH)

if not ego_prim.IsValid():
    raise RuntimeError(
        "PhysX ego vehicle was not found at:\n"
        f"{EGO_PATH}"
    )


# =========================================================
# REMOVE PREVIOUS CABIN VERSION
# =========================================================

old_cabin = stage.GetPrimAtPath(CABIN_PATH)

if old_cabin.IsValid():
    stage.RemovePrim(CABIN_PATH)
    print("Removed previous SimulatorCabin.")


UsdGeom.Xform.Define(stage, CABIN_PATH)


# =========================================================
# HIDE ORIGINAL LARGE CHASSIS VISUAL ONLY
#
# This DOES NOT alter collision or PhysX vehicle behavior.
# =========================================================

chassis_render = stage.GetPrimAtPath(CHASSIS_RENDER_PATH)

if chassis_render.IsValid():
    try:
        UsdGeom.Imageable(chassis_render).MakeInvisible()
        print("Original ChassisRender hidden.")
    except Exception as exc:
        print(f"WARNING: Could not hide ChassisRender: {exc}")


# =========================================================
# USER CONFIGURATION
# =========================================================

# Physical steering wheel is present in the laboratory.
SHOW_VIRTUAL_STEERING_WHEEL = False


# =========================================================
# MATERIAL HELPERS
# =========================================================

MATERIAL_ROOT = CABIN_PATH + "/Materials"
UsdGeom.Scope.Define(stage, MATERIAL_ROOT)


def make_material(name, color, metallic=0.0, roughness=0.5):
    path = f"{MATERIAL_ROOT}/{name}"

    material = UsdShade.Material.Define(stage, path)
    shader = UsdShade.Shader.Define(stage, path + "/Shader")

    shader.CreateIdAttr("UsdPreviewSurface")

    shader.CreateInput(
        "diffuseColor",
        Sdf.ValueTypeNames.Color3f
    ).Set(
        Gf.Vec3f(
            float(color[0]),
            float(color[1]),
            float(color[2])
        )
    )

    shader.CreateInput(
        "metallic",
        Sdf.ValueTypeNames.Float
    ).Set(float(metallic))

    shader.CreateInput(
        "roughness",
        Sdf.ValueTypeNames.Float
    ).Set(float(roughness))

    material.CreateSurfaceOutput().ConnectToSource(
        shader.ConnectableAPI(),
        "surface"
    )

    return material


MAT_INTERIOR = make_material(
    "InteriorBlack",
    (0.018, 0.020, 0.024),
    metallic=0.0,
    roughness=0.72
)

MAT_TRIM = make_material(
    "Trim",
    (0.075, 0.080, 0.090),
    metallic=0.05,
    roughness=0.48
)

MAT_SCREEN = make_material(
    "Screen",
    (0.025, 0.055, 0.075),
    metallic=0.0,
    roughness=0.24
)

MAT_HOUSING = make_material(
    "MirrorHousing",
    (0.025, 0.027, 0.030),
    metallic=0.0,
    roughness=0.40
)

# The same mirror material works on the side mirrors in RTX Real-Time.
MAT_MIRROR = make_material(
    "Mirror",
    (0.95, 0.95, 0.95),
    metallic=1.0,
    roughness=0.01
)

MAT_HOOD = make_material(
    "Hood",
    (0.060, 0.085, 0.105),
    metallic=0.45,
    roughness=0.28
)


# =========================================================
# GEOMETRY HELPERS
# Scene units are centimeters.
# =========================================================

def make_box(
    path,
    position,
    dimensions,
    material,
    rotation=(0.0, 0.0, 0.0)
):
    cube = UsdGeom.Cube.Define(stage, path)
    cube.CreateSizeAttr(1.0)

    xform = UsdGeom.Xformable(cube.GetPrim())

    xform.AddTranslateOp().Set(
        Gf.Vec3d(
            float(position[0]),
            float(position[1]),
            float(position[2])
        )
    )

    if rotation != (0.0, 0.0, 0.0):
        xform.AddRotateXYZOp().Set(
            Gf.Vec3f(
                float(rotation[0]),
                float(rotation[1]),
                float(rotation[2])
            )
        )

    xform.AddScaleOp().Set(
        Gf.Vec3f(
            float(dimensions[0]),
            float(dimensions[1]),
            float(dimensions[2])
        )
    )

    UsdShade.MaterialBindingAPI(cube.GetPrim()).Bind(material)

    return cube


# =========================================================
# DASHBOARD
#
# Lower than V1 so more of the roadway is visible.
# =========================================================

make_box(
    CABIN_PATH + "/DashboardTop",
    position=(0.0, 69.0, -6.0),
    dimensions=(168.0, 17.0, 48.0),
    material=MAT_INTERIOR
)

make_box(
    CABIN_PATH + "/DashboardLower",
    position=(0.0, 49.0, -21.0),
    dimensions=(168.0, 26.0, 38.0),
    material=MAT_TRIM
)

# Thin cowl instead of a large dashboard wall.
make_box(
    CABIN_PATH + "/WindshieldCowl",
    position=(0.0, 79.0, 25.0),
    dimensions=(168.0, 5.0, 8.0),
    material=MAT_INTERIOR
)


# =========================================================
# DRIVER DISPLAY / CENTER DISPLAY
#
# Kept low because the physical steering wheel will be in
# front of the participant in the laboratory.
# =========================================================

make_box(
    CABIN_PATH + "/DriverDisplayBezel",
    position=(30.0, 79.0, -29.0),
    dimensions=(46.0, 16.0, 3.0),
    material=MAT_INTERIOR
)

make_box(
    CABIN_PATH + "/DriverDisplay",
    position=(30.0, 79.0, -30.8),
    dimensions=(40.0, 11.0, 0.9),
    material=MAT_SCREEN
)

make_box(
    CABIN_PATH + "/CenterDisplayBezel",
    position=(-22.0, 75.0, -28.0),
    dimensions=(36.0, 23.0, 3.0),
    material=MAT_INTERIOR
)

make_box(
    CABIN_PATH + "/CenterDisplay",
    position=(-22.0, 75.0, -29.8),
    dimensions=(31.0, 18.0, 0.9),
    material=MAT_SCREEN
)


# =========================================================
# NO VIRTUAL STEERING WHEEL IN LAB MODE
# =========================================================

if SHOW_VIRTUAL_STEERING_WHEEL:
    print("Virtual steering wheel requested, but V2 lab mode is intended for a physical wheel.")
else:
    print("Virtual steering wheel disabled for physical lab wheel.")


# =========================================================
# WINDSHIELD FRAME
#
# Thinner than V1 to increase road visibility.
# =========================================================

make_box(
    CABIN_PATH + "/LeftAPillar",
    position=(76.0, 114.0, 12.0),
    dimensions=(7.0, 69.0, 8.0),
    material=MAT_INTERIOR,
    rotation=(0.0, 0.0, -12.0)
)

make_box(
    CABIN_PATH + "/RightAPillar",
    position=(-76.0, 114.0, 12.0),
    dimensions=(7.0, 69.0, 8.0),
    material=MAT_INTERIOR,
    rotation=(0.0, 0.0, 12.0)
)

make_box(
    CABIN_PATH + "/WindshieldHeader",
    position=(0.0, 149.0, 18.0),
    dimensions=(160.0, 7.0, 8.0),
    material=MAT_INTERIOR
)


# =========================================================
# DOOR / SIDE TRIM
# =========================================================

make_box(
    CABIN_PATH + "/LeftDoorTop",
    position=(84.0, 61.0, -29.0),
    dimensions=(7.0, 16.0, 58.0),
    material=MAT_TRIM
)

make_box(
    CABIN_PATH + "/RightDoorTop",
    position=(-84.0, 61.0, -29.0),
    dimensions=(7.0, 16.0, 58.0),
    material=MAT_TRIM
)


# =========================================================
# SMALL HOOD REFERENCE
#
# Kept intentionally low so it provides a vehicle reference
# without consuming the lower third of the view.
# =========================================================

make_box(
    CABIN_PATH + "/VisualHood",
    position=(0.0, 50.0, 66.0),
    dimensions=(164.0, 4.0, 42.0),
    material=MAT_HOOD
)


# =========================================================
# CENTER REAR-VIEW MIRROR
#
# Critical fix versus V1:
# the reflective plate is the DRIVER-FACING surface.
#
# Vehicle moves +Z.
# Driver sits behind the mirror toward -Z.
# Reflective face therefore needs to be on the -Z side.
#
# Slight yaw aims it toward the left-side driver seat.
# Slight downward pitch aims toward the driver's eye point.
# =========================================================

REAR_ROTATION = (-5.0, -8.0, 0.0)

make_box(
    CABIN_PATH + "/RearViewMirrorHousing",
    position=(5.0, 137.0, 26.0),
    dimensions=(40.0, 11.5, 4.0),
    material=MAT_HOUSING,
    rotation=REAR_ROTATION
)

make_box(
    CABIN_PATH + "/RearViewMirrorSurface",
    position=(5.0, 137.0, 23.7),
    dimensions=(36.5, 8.5, 0.6),
    material=MAT_MIRROR,
    rotation=REAR_ROTATION
)

make_box(
    CABIN_PATH + "/RearViewMirrorStem",
    position=(5.0, 144.0, 29.0),
    dimensions=(3.0, 10.0, 3.0),
    material=MAT_HOUSING
)


# =========================================================
# SIDE MIRRORS
#
# They are moved slightly inward compared with a literal
# road-car placement. This is intentional for a single-screen
# simulator so the reflective surfaces remain visible.
# =========================================================

LEFT_MIRROR_ROT = (0.0, 18.0, 0.0)
RIGHT_MIRROR_ROT = (0.0, -18.0, 0.0)

# Left mirror (+X = vehicle left)
make_box(
    CABIN_PATH + "/LeftMirrorHousing",
    position=(92.0, 96.0, 5.0),
    dimensions=(23.0, 13.0, 4.0),
    material=MAT_HOUSING,
    rotation=LEFT_MIRROR_ROT
)

make_box(
    CABIN_PATH + "/LeftMirrorSurface",
    position=(92.0, 96.0, 2.6),
    dimensions=(20.0, 10.0, 0.6),
    material=MAT_MIRROR,
    rotation=LEFT_MIRROR_ROT
)

make_box(
    CABIN_PATH + "/LeftMirrorMount",
    position=(83.5, 91.0, 8.0),
    dimensions=(12.0, 4.5, 6.0),
    material=MAT_HOUSING
)

# Right mirror (-X = vehicle right)
make_box(
    CABIN_PATH + "/RightMirrorHousing",
    position=(-92.0, 96.0, 5.0),
    dimensions=(23.0, 13.0, 4.0),
    material=MAT_HOUSING,
    rotation=RIGHT_MIRROR_ROT
)

make_box(
    CABIN_PATH + "/RightMirrorSurface",
    position=(-92.0, 96.0, 2.6),
    dimensions=(20.0, 10.0, 0.6),
    material=MAT_MIRROR,
    rotation=RIGHT_MIRROR_ROT
)

make_box(
    CABIN_PATH + "/RightMirrorMount",
    position=(-83.5, 91.0, 8.0),
    dimensions=(12.0, 4.5, 6.0),
    material=MAT_HOUSING
)


# =========================================================
# FINISHED
# =========================================================

print("")
print("======================================")
print("COCKPIT V2 LAB READY")
print("======================================")
print(f"Cabin root: {CABIN_PATH}")
print("Virtual steering wheel: OFF")
print("Rear mirror: rebuilt and re-aimed")
print("Side mirrors: moved inward / re-aimed")
print("")
print("Next: run driver_camera_v6_lab.py")
print("")

