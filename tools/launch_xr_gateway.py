"""Add WSS to the accepted Meta launcher without changing its app or provenance."""
import argparse
import json
from pathlib import Path
import os
import sys

if __package__:
    from . import launch_meta_xr_simulator as base
else:
    import launch_meta_xr_simulator as base


def build_command(kit_root, scene_manifest, **kwargs):
    command = base.build_command(kit_root, scene_manifest, **kwargs)
    return command + ["--enable", "llmpda.xr.gateway"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit-root", required=True, type=Path)
    parser.add_argument("--private-config", required=True, type=Path)
    parser.add_argument("--runtime-manifest", type=Path, default=base.DEFAULT_RUNTIME_MANIFEST)
    parser.add_argument("--scene-manifest", type=Path, default=base.ROOT / "scenes/highway_v4_interface.json")
    parser.add_argument("--migration-receipt", type=Path, default=base.ROOT / "apps/kit1103/application_provenance.json")
    parser.add_argument("--start-viewing", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        private_path = args.private_config.resolve()
        if private_path.is_relative_to(base.ROOT.resolve()) or not private_path.is_file():
            raise ValueError()
        runtime = base.validate_inputs(args.kit_root, args.runtime_manifest, args.scene_manifest)
        command = build_command(args.kit_root, args.scene_manifest, start_viewing=args.start_viewing,
                                migration_receipt=args.migration_receipt)
        env = base.build_child_environment(runtime)
        env["LLMPDA_XR_GATEWAY_CONFIG"] = str(private_path)
        if args.dry_run:
            print(json.dumps({"command": command, "private_config_supplied": True}))
            return 0
        if __package__:
            from . import launch_kit1103
        else:
            import launch_kit1103
        launch_kit1103.prepare_profile()
        return base.launch(command, env)
    except Exception:
        print("XR gateway launch rejected; check local inputs.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
