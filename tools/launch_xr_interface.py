"""Explicit Task7 v4 interface on the accepted Kit110.3 XR application."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
if __package__:
    from . import launch_kit1103 as base
    from .serve_xr_participant import load_config,ParticipantServer
    from .fetch_xr_participant_dependencies import verify
else:
    import launch_kit1103 as base
    from serve_xr_participant import load_config,ParticipantServer
    from fetch_xr_participant_dependencies import verify

ROOT=Path(__file__).resolve().parents[1]


def build_command(kit_root,*,receipt=base.DEFAULT_RECEIPT):
    command=base.build_command(kit_root,"xr",receipt=receipt)
    return command+["--ext-folder",str(ROOT/"app_exts"),"--enable","llmpda.xr.participant",
                    "--/xr/persistence/enabled=false","--/app/hydra/renderSettings/saveUsdAttributes=false"]


def build_child_environment(private_config,parent=None):
    env=base.build_child_environment(parent)
    for key in tuple(env):
        if key=="XR_RUNTIME_JSON" or key in {"LLMPDA_XR_GATEWAY_CONFIG","LLMPDA_XR_CONTROL_VERSION"} or key.startswith("LLMPDA_META_"):
            env.pop(key)
    env["LLMPDA_XR_INTERFACE_CONFIG"]=str(Path(private_config).resolve())
    return env


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit-root",required=True,type=Path)
    parser.add_argument("--private-config",required=True,type=Path)
    parser.add_argument("--migration-receipt",type=Path,default=base.DEFAULT_RECEIPT)
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args(argv);server=None
    try:
        config,control=load_config(args.private_config);verify()
        command=build_command(args.kit_root,receipt=args.migration_receipt)
        env=build_child_environment(args.private_config)
        if args.dry_run:
            print(json.dumps({"argv":command,"private_config_validated":True,"protocol_version":4}));return 0
        base.prepare_profile()
        server=ParticipantServer(config,control);server.start()
        child=subprocess.Popen(command,cwd=ROOT,env=env)
        try:return child.wait()
        except KeyboardInterrupt:
            print("Kit remains owned by its normal lifecycle; close it normally.",file=sys.stderr);return 130
    except Exception:
        print("Participant launch rejected; check local inputs.",file=sys.stderr);return 2
    finally:
        if server is not None:server.shutdown()


if __name__=="__main__":raise SystemExit(main())
