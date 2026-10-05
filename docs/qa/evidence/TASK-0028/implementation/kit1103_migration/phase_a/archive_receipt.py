"""Approved exact official ZIP refetch and read-only installed-member comparison."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import urllib.request
import zipfile

EVIDENCE = Path(__file__).resolve().parent
KERNEL = Path("D:/packman-repo/chk/kit-kernel/110.3.0+feature.windows-x86_64.release")
CHECKOUT = Path("D:/ov/kit-app-template-llmpda-1103")
URL = "https://d4i3qtqj3r0z5.cloudfront.net/kit-kernel%40110.3.0%2Bfeature.windows-x86_64.release.zip"
DESTINATION = CHECKOUT / "_verification/kit-kernel@110.3.0+feature.windows-x86_64.release.zip"

assert DESTINATION.resolve().is_relative_to(CHECKOUT.resolve())
assert not DESTINATION.exists(), "Do not overwrite an existing verification artifact"
DESTINATION.parent.mkdir(parents=True, exist_ok=True)
with urllib.request.urlopen(URL, timeout=60) as response, DESTINATION.open("xb") as output:
    metadata = {"requested_url": URL, "resolved_url": response.url, "http_status": response.status,
                "headers": {key: response.headers.get(key) for key in ("Content-Length", "ETag", "Last-Modified", "Content-Type")}}
    while chunk := response.read(1024 * 1024):
        output.write(chunk)
data_hash = hashlib.sha256(DESTINATION.read_bytes()).hexdigest()
assert DESTINATION.stat().st_size == int(metadata["headers"]["Content-Length"])
rows, mismatches, names = [], [], set()
with zipfile.ZipFile(DESTINATION) as archive:
    for member in archive.infolist():
        if member.is_dir():
            continue
        logical = PurePosixPath(member.filename)
        assert not logical.is_absolute() and ".." not in logical.parts
        path = KERNEL / Path(*logical.parts)
        names.add(logical.as_posix())
        # ZipFile.read checks the member CRC while reading. No extraction occurs.
        data = archive.read(member)
        expected = hashlib.sha256(data).hexdigest()
        mode = member.external_attr >> 16
        actual = path.readlink().as_posix().encode() if stat.S_ISLNK(mode) else path.read_bytes()
        actual_hash = hashlib.sha256(actual).hexdigest()
        rows.append({"path": logical.as_posix(), "bytes": len(data), "crc32": f"{member.CRC:08x}",
                     "sha256": expected, "installed_sha256": actual_hash, "match": expected == actual_hash})
        if expected != actual_hash:
            mismatches.append(logical.as_posix())
extras = [p.relative_to(KERNEL).as_posix() for p in KERNEL.rglob("*") if p.is_file()
          and p.relative_to(KERNEL).as_posix() not in names]
receipt = {"recorded_utc": datetime.now(timezone.utc).isoformat(), **metadata,
           "archive_path": str(DESTINATION), "archive_bytes": DESTINATION.stat().st_size,
           "archive_sha256": data_hash, "zip_crc_all_members": "PASS", "members": rows,
           "mismatches": mismatches, "installed_extra_files": extras,
           "original_packman_archive": "Official Packman deleted its temporary archive on return; this is a separate exact-URL refetch validated against every installed payload member.",
           "authenticity_limit": "HTTPS provenance and frozen SHA256 receipt, not a publisher-signature or published SHA256 assertion. ETag is HTTP identity only."}
(EVIDENCE / "archive_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
assert not mismatches, mismatches
print(json.dumps({"archive_sha256": data_hash, "archive_bytes": receipt["archive_bytes"],
                  "members": len(rows), "mismatches": mismatches, "extras": extras}))
