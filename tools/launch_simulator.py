#!/usr/bin/env python3
"""Launch an explicitly selected local Kit app using repository extension source."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
APP_FILES = {"desktop": "llmpda.sim.kit", "xr": "llmpda.sim.xr.kit"}


def build_command(kit_root: Path, mode: str = "desktop", *, repo_root: Path = ROOT) -> list[str]:
    """Build argv only: no process, settings writes, or dependency resolution."""
    if mode not in APP_FILES:
        raise ValueError(f"Unsupported mode: {mode!r}; choose desktop or xr.")
    runtime = Path(kit_root).resolve()
    repository = Path(repo_root).resolve()
    folders = [runtime / "exts", runtime / "extscache", repository / "apps"]
    extension = repository / "extension" / "llm_pda.simulator"
    command = [
        str(runtime / "kit" / "kit.exe"),
        str(repository / "apps" / APP_FILES[mode]),
    ]
    for folder in folders:
        command.extend(["--ext-folder", str(folder)])
    command.extend([
        "--/app/exts/devPaths=" + json.dumps([str(extension)]),
        "--enable", "llm_pda.simulator",
    ])
    return command


def validate_paths(kit_root: Path, mode: str = "desktop", *, repo_root: Path = ROOT) -> None:
    """Validate local inputs, without claiming Kit/XR package availability."""
    build_command(kit_root, mode, repo_root=repo_root)  # Reject mode before path work.
    runtime, repository = Path(kit_root).resolve(), Path(repo_root).resolve()
    for directory in (runtime / "exts", runtime / "extscache"):
        if not directory.is_dir():
            raise ValueError(f"Required runtime directory is missing: {directory}")
    files = [
        runtime / "kit" / "kit.exe",
        repository / "apps" / APP_FILES[mode],
        repository / "extension" / "llm_pda.simulator" / "config" / "extension.toml",
    ]
    if mode == "xr":
        files.append(repository / "apps" / APP_FILES["desktop"])
    for path in files:
        if not path.is_file():
            raise ValueError(f"Required launch file is missing: {path}")


def launch(command: list[str], *, repo_root: Path = ROOT) -> int:
    """Wait for Kit; interruption leaves application shutdown with its lifecycle."""
    process = subprocess.Popen(command, cwd=str(repo_root.resolve()), shell=False)
    try:
        return process.wait()
    except KeyboardInterrupt:
        print("Launcher interrupted. Kit may still be running; close it normally through its UI so shutdown callbacks and logs can finalize.", file=sys.stderr)
        return 130


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit-root", required=True, type=Path, help="Built release directory containing kit/kit.exe, exts, extscache")
    parser.add_argument("--mode", choices=tuple(APP_FILES), default="desktop")
    parser.add_argument("--dry-run", action="store_true", help="Print argv JSON; never start Kit or resolve packages")
    args = parser.parse_args(argv)
    try:
        validate_paths(args.kit_root, args.mode, repo_root=ROOT)
        command = build_command(args.kit_root, args.mode, repo_root=ROOT)
        if args.dry_run:
            print(json.dumps(command, indent=2))
            return 0
        return launch(command, repo_root=ROOT)
    except (ValueError, OSError) as exc:
        print(f"Launch error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
