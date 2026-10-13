"""Acquire exact Task7 upstream bytes; never install packages or reuse Task2."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
CLIENT=ROOT/"clients/xr_participant"
PINNED_ARCHIVES={
    "https://api.ngc.nvidia.com/v2/resources/nvidia/cloudxr-js/versions/6.1.0/files/nvidia-cloudxr-6.1.0.tgz?download=true":
        "14ce0393c394ba1455ceb2b872a7014b8b456aba3bd5dede8c81b25778dd82de",
    "https://registry.npmjs.org/iwer/-/iwer-2.2.1.tgz":
        "a72c6359226cabfb0fcbfdd9c5e83d253807e0e8e0453dd75d427b13a4d0a053",
}
FILES=frozenset({"vendor/cloudxr.js","vendor/CLOUDXR-LICENSE","vendor/cloudxr-package.json","vendor/iwer.min.js","vendor/IWER-LICENSE"})


def manifest():
    value=json.loads((CLIENT/"dependencies.json").read_text())
    packages=value["packages"]
    if len(packages)!=2 or {p["url"] for p in packages}!=set(PINNED_ARCHIVES): raise ValueError("invalid")
    if {f["path"] for p in packages for f in p["files"]}!=FILES: raise ValueError("invalid")
    if any(p["archive_sha256"]!=PINNED_ARCHIVES[p["url"]] for p in packages): raise ValueError("invalid")
    return packages


def verify():
    for package in manifest():
        for member in package["files"]:
            raw=(CLIENT/member["path"]).read_bytes()
            if len(raw)!=member["bytes"] or hashlib.sha256(raw).hexdigest()!=member["sha256"]: raise ValueError("dependency mismatch")


def fetch():
    staged=[]
    for package in manifest():
        with urllib.request.urlopen(package["url"],timeout=30) as response: raw=response.read(8*1024*1024+1)
        if len(raw)!=package["archive_bytes"] or hashlib.sha256(raw).hexdigest()!=package["archive_sha256"]: raise ValueError("archive mismatch")
        with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as archive:
            for item in package["files"]:
                member=archive.getmember(item["member"])
                if not member.isfile() or member.size!=item["bytes"] or member.size>8*1024*1024: raise ValueError("invalid member")
                content=archive.extractfile(member).read()
                if hashlib.sha256(content).hexdigest()!=item["sha256"]: raise ValueError("member mismatch")
                destination=CLIENT/item["path"]
                if destination.exists() and destination.read_bytes()!=content: raise ValueError("existing dependency differs")
                staged.append((destination,content))
    for destination,content in staged:
        destination.parent.mkdir(parents=True,exist_ok=True)
        if not destination.exists():
            with destination.open("xb") as stream: stream.write(content)
    verify()


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--verify",action="store_true")
    args=parser.parse_args(argv)
    try:
        verify() if args.verify else fetch()
        print("Pinned Task7 dependency bytes verified.");return 0
    except Exception:
        print("Task7 dependency verification failed.");return 2


if __name__=="__main__":raise SystemExit(main())
