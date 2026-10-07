"""Pin participant control to v2 while reusing the accepted XR gateway launcher."""
import argparse
import json
from pathlib import Path
import sys

if __package__:
    from . import launch_xr_gateway as gateway
else:
    import launch_xr_gateway as gateway


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument("--private-config", required=True, type=Path)
    selected, _ = parser.parse_known_args(args)
    try:
        path = selected.private_config.resolve()
        if path.is_relative_to(gateway.base.ROOT.resolve()) or path.stat().st_size > 1024 * 1024:
            raise ValueError()
        config = json.loads(path.read_text(encoding="utf-8"))
        if type(config.get("protocol_version")) is not int or config["protocol_version"] != 2:
            raise ValueError()
    except Exception:
        print("Participant launcher requires a private v2 configuration.", file=sys.stderr)
        return 2
    return gateway.main(args)


if __name__ == "__main__":
    raise SystemExit(main())
