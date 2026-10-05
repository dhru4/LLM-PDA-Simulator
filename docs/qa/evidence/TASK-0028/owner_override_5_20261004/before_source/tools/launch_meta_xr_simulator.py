#!/usr/bin/env python3
"""Explicit local Meta system OpenXR launch; no global runtime activation."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

if __package__:
    from . import launch_simulator
else:
    import launch_simulator

ROOT = launch_simulator.ROOT
DEFAULT_RUNTIME_MANIFEST = Path("D:/MetaXR/meta_openxr_simulator.json")
HELPER_RELATIVE = Path("app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py")
HELPER_SHA256 = "421ae0d60077a9a31895831b52bc981df6c25e3364bf2947f3e6791942b5203d"


def validate_runtime_manifest(manifest: Path) -> Path:
    """Read static local manifest and DLL existence; never load the runtime."""
    path = Path(manifest).resolve()
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("file_format_version") != "1.0.0":
        raise ValueError("Invalid Meta OpenXR manifest format")
    runtime = raw.get("runtime")
    if not isinstance(runtime, dict) or runtime.get("name") != "Meta OpenXR Simulator":
        raise ValueError("Manifest must identify Meta OpenXR Simulator")
    library = runtime.get("library_path")
    if not isinstance(library, str) or not library or not (path.parent / library).is_file():
        raise ValueError("Meta runtime library is missing")
    return path


def validate_inputs(kit_root, runtime_manifest, scene_manifest, *, repo_root=ROOT):
    launch_simulator.validate_paths(kit_root, "xr", repo_root=repo_root)
    runtime = validate_runtime_manifest(runtime_manifest)
    for path in (Path(scene_manifest), Path(repo_root) / "app_exts/llmpda.xr.meta_simulator/config/extension.toml"):
        if not path.is_file():
            raise ValueError(f"Required Task3 launch input missing: {path}")
    helper = Path(repo_root) / HELPER_RELATIVE
    if hashlib.sha256(helper.read_bytes()).hexdigest() != HELPER_SHA256:
        raise ValueError("Preserved Task2 driver helper changed")
    return runtime


def build_command(kit_root, scene_manifest, *, start_viewing=False, repo_root=ROOT, migration_receipt=None):
    if migration_receipt is None:
        command = launch_simulator.build_command(kit_root, "xr", repo_root=repo_root)
    else:
        if __package__:
            from . import launch_kit1103
        else:
            import launch_kit1103
        command = launch_kit1103.build_command(kit_root, "xr", receipt=migration_receipt, repo_root=repo_root)
    command.extend([
        "--ext-folder", str((Path(repo_root) / "app_exts").resolve()),
        "--enable", "llmpda.xr.meta_simulator",
        "--/xr/persistence/enabled=false",
        "--/llmpda/xr/meta/autoStart=" + ("true" if start_viewing else "false"),
        "--/llmpda/xr/meta/manifest=" + str(Path(scene_manifest).resolve()),
    ])
    return command


def build_child_environment(runtime_manifest, parent=None):
    env = dict(os.environ if parent is None else parent)
    env["XR_RUNTIME_JSON"] = str(Path(runtime_manifest).resolve())
    env["OMNICLIENT_HUB_MODE"] = "disabled"
    return env


def launch(command, env, *, repo_root=ROOT):
    process = subprocess.Popen(command, cwd=str(Path(repo_root).resolve()), env=env, shell=False)
    try:
        return process.wait()
    except KeyboardInterrupt:
        print("Launcher interrupted. Kit may still be running; stop viewing and close Kit normally so native teardown can complete. The existing Meta frontend remains owner-controlled.", file=sys.stderr)
        return 130


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit-root", required=True, type=Path)
    parser.add_argument("--runtime-manifest", type=Path, default=DEFAULT_RUNTIME_MANIFEST)
    parser.add_argument("--scene-manifest", type=Path, default=ROOT / "scenes/highway_v4_interface.json")
    parser.add_argument("--start-viewing", action="store_true")
    parser.add_argument("--migration-receipt", type=Path, help="Explicit pinned Kit110.3 app/provenance selection")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        runtime = validate_inputs(args.kit_root, args.runtime_manifest, args.scene_manifest)
        command = build_command(args.kit_root, args.scene_manifest, start_viewing=args.start_viewing,
                                migration_receipt=args.migration_receipt)
        env = build_child_environment(runtime)
        if args.dry_run:
            print(json.dumps({"argv": command, "environment_overrides": {
                key: env[key] for key in ("XR_RUNTIME_JSON", "OMNICLIENT_HUB_MODE")}}, indent=2))
            return 0
        if args.migration_receipt is not None:
            if __package__:
                from . import launch_kit1103
            else:
                import launch_kit1103
            launch_kit1103.prepare_profile()
        return launch(command, env)
    except (ValueError, OSError) as exc:
        print(f"Meta launch error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
