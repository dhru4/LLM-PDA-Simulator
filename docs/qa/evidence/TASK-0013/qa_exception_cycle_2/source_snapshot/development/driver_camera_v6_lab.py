import omni.usd

from pxr import UsdGeom, Gf, Sdf

from omni.kit.viewport.utility import get_active_viewport


# =========================================================
# DRIVER CAMERA V6 - LAB CONFIGURATION
#
# Changes from V5:
#   - camera moved substantially forward
#   - camera raised slightly
#   - slightly narrower perspective to emphasize road
#   - intended for cockpit_v2_lab.py
#   - physical steering wheel is outside the rendered scene
#
# RERUN SAFETY:
#   This script DOES NOT delete the camera.
#   It clears only the camera's transform op order and writes
#   one translate + one rotate op, preventing stacked transforms.
#
# Exposure settings are intentionally left untouched because
# V5 restored the working RTX exposure configuration.
# =========================================================


stage = omni.usd.get_context().get_stage()

if stage is None:
    raise RuntimeError("No USD stage is currently open.")


EGO_PATH = "/World/WizardVehicle1/Vehicle"
CAMERA_PATH = EGO_PATH + "/DriverCamera"


ego_prim = stage.GetPrimAtPath(EGO_PATH)

if not ego_prim.IsValid():
    raise RuntimeError(
        "PhysX ego vehicle was not found at:\n"
        f"{EGO_PATH}"
    )


# =========================================================
# CAMERA POSITION
#
# Vehicle coordinates:
#   +X = left
#   +Y = up
#   +Z = forward
#
# V5 was approximately:
#   X = +28
#   Y = +111
#   Z = -104
#
# V6:
#   forward by ~40 cm
#   upward by ~11 cm
#
# This places the virtual eye closer to the windshield and
# gives the roadway much more of the screen.
# =========================================================

CAMERA_X_CM = 30.0
CAMERA_Y_CM = 122.0
CAMERA_Z_CM = -64.0


# =========================================================
# OPTICS
#
# 28 mm with a 42 mm horizontal aperture gives a moderately
# wide simulator view without the exaggerated cockpit view
# produced by the previous setup.
# =========================================================

FOCAL_LENGTH_MM = 28.0
HORIZONTAL_APERTURE_MM = 42.0
VERTICAL_APERTURE_MM = 23.625


# =========================================================
# GET OR CREATE CAMERA
# =========================================================

camera_prim = stage.GetPrimAtPath(CAMERA_PATH)

if camera_prim.IsValid():
    camera = UsdGeom.Camera(camera_prim)
else:
    print("WARNING: DriverCamera was missing. Creating it.")
    camera = UsdGeom.Camera.Define(stage, Sdf.Path(CAMERA_PATH))


camera.CreateProjectionAttr().Set(
    UsdGeom.Tokens.perspective
)

camera.CreateFocalLengthAttr().Set(
    FOCAL_LENGTH_MM
)

camera.CreateHorizontalApertureAttr().Set(
    HORIZONTAL_APERTURE_MM
)

camera.CreateVerticalApertureAttr().Set(
    VERTICAL_APERTURE_MM
)

camera.CreateClippingRangeAttr().Set(
    Gf.Vec2f(
        1.0,
        1000000.0
    )
)


# =========================================================
# RESET CAMERA TRANSFORM SAFELY
#
# USD cameras look down local -Z.
# Vehicle travels local +Z.
# Therefore rotate 180 degrees about Y.
# =========================================================

camera_xform = UsdGeom.Xformable(
    camera.GetPrim()
)

# Prevent old camera scripts from stacking transform ops.
try:
    camera_xform.ClearXformOpOrder()
except Exception:
    try:
        camera_xform.SetXformOpOrder([])
    except Exception as exc:
        raise RuntimeError(
            "Could not clear DriverCamera transform order."
        ) from exc


camera_xform.AddTranslateOp().Set(
    Gf.Vec3d(
        CAMERA_X_CM,
        CAMERA_Y_CM,
        CAMERA_Z_CM
    )
)

camera_xform.AddRotateXYZOp().Set(
    Gf.Vec3f(
        0.0,
        180.0,
        0.0
    )
)


# =========================================================
# SWITCH VIEWPORT
# =========================================================

viewport = get_active_viewport()

if viewport is None:
    print(
        "WARNING: Camera updated, but no active viewport "
        "was found."
    )
else:
    viewport.camera_path = CAMERA_PATH


# =========================================================
# FINISHED
# =========================================================

print("")
print("======================================")
print("DRIVER CAMERA V6 LAB READY")
print("======================================")
print(f"Position X: {CAMERA_X_CM / 100.0:.2f} m")
print(f"Position Y: {CAMERA_Y_CM / 100.0:.2f} m")
print(f"Position Z: {CAMERA_Z_CM / 100.0:.2f} m")
print(f"Focal length: {FOCAL_LENGTH_MM:.1f} mm")
print(f"Horizontal aperture: {HORIZONTAL_APERTURE_MM:.1f} mm")
print("")
print(
    "This version is intentionally closer to the windshield "
    "for a road-dominant lab view."
)
print("")

