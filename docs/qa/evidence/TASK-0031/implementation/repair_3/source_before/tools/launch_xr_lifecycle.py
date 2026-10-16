"""Pin audited lifecycle controls to v3 using the accepted gateway launcher."""
import argparse
import json
import os
from pathlib import Path
import sys

if __package__:
    from . import launch_xr_gateway as gateway
else:
    import launch_xr_gateway as gateway


def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument("--private-config",required=True,type=Path)
    selected,_=parser.parse_known_args(args)
    try:
        path=selected.private_config.resolve()
        if path.is_relative_to(gateway.base.ROOT.resolve()) or path.stat().st_size>1024*1024: raise ValueError()
        config=json.loads(path.read_text(encoding="utf-8"))
        if type(config.get("protocol_version")) is not int or config["protocol_version"]!=3: raise ValueError()
    except Exception:
        print("Lifecycle launcher requires a private v3 configuration.",file=sys.stderr)
        return 2
    marker = "LLMPDA_XR_CONTROL_VERSION"
    previous = os.environ.get(marker)
    try:
        os.environ[marker] = "3"
        return gateway.main(args)
    finally:
        if previous is None: os.environ.pop(marker, None)
        else: os.environ[marker] = previous


if __name__=="__main__": raise SystemExit(main())
