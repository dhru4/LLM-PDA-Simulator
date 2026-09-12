# Development Utility Provenance

The filenames in the lab accumulated older version numbers even when their internal
contents had been updated. The repository normalizes names according to the versions
reported inside the files:

- `scene_setup_v6.py` <- uploaded as `scene_setup_v5.py`; internal banner says Scene Setup V6.
- `cockpit_v2_lab.py` <- uploaded as `cockpit_v1.py`; internal banner says Cockpit V2 Lab.
- `driver_camera_v6_lab.py` <- uploaded as `driver_camera_v3.py`; internal banner says Driver Camera V6 Lab.

These utilities are rerun-safe authoring/setup tools. The saved USD scene is the normal
runtime artifact; participants should not require these scripts to be executed.
