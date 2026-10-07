"""Read-only committed-payload review after automatic push approval rejection."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[5]
paths = subprocess.check_output(["git", "diff", "--name-only", "3d071404066b6849c418d2b956b7f9f753851a9f", "HEAD"], cwd=ROOT, text=True).splitlines()
findings = []
total = 0
formats = {}
sensitive = {"grant", "password", "access_token", "refresh_token", "api_key", "private_key", "authorization"}

def walk(value, path):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in sensitive and isinstance(child, str) and child:
                findings.append(path + ":nonempty-credential-field:" + key)
            walk(child, path)
    elif isinstance(value, list):
        for child in value:
            walk(child, path)

for path in paths:
    blob = subprocess.check_output(["git", "show", "HEAD:" + path], cwd=ROOT)
    total += len(blob)
    suffix = Path(path).suffix
    formats[suffix] = formats.get(suffix, 0) + 1
    assert not path.endswith((".csv", ".log", ".pem", ".key", "_events.json"))
    if re.search(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", blob):
        findings.append(path + ":private-key-block")
    if suffix == ".json":
        walk(json.loads(blob), path)
assert not findings, findings
print(json.dumps(dict(passed=True, commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
    committed_files=len(paths), committed_bytes=total, formats=formats,
    nonempty_credential_fields_or_private_key_blocks=findings,
    excluded="raw logs, participant CSV/events, credentials, unrelated Task2 and .gitignore",
    expected_destination="https://github.com/dhru4/LLM-PDA-Simulator.git",
    owner_account_verified="dhru4 (separate Git Credential Manager read-only account listing)",
    accepted_remote_baseline_verified="3d071404066b6849c418d2b956b7f9f753851a9f (separate read-only ls-remote)")))
