# TASK-0032 cycle7 implementation — CSP compatibility

READY_FOR_PRE_QA. Same final cumulative cycle7 / conditional1of1; no new repair allocation.

## Exact approved change

Only `tools/serve_xr_participant.py` and `tests/test_xr_interface_web_host.py` changed.
The production byte comparison proves the sole change is adding ` data:` to the
existing connect-src directive. Every other production byte, security header,
network destination, route, authentication and proxy bound is unchanged.
The other49 candidate sources, including the pinned vendor, remain identical to
repair05 checkpoint `2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1`.

This explicitly approved scheme-wide local Fetch allowance cannot constrain MIME,
payload length or literal hash. It adds no remote network destination or script
permission. The pinned SDK's embedded AVIF Fetch requires connect-src data:.
The prior observed failure is consistent with this source/standards mismatch;
an explicit browser CSP violation event was not captured. No browser/native attempt
was made here, and these results do not establish SDK streaming or decoded media.

## Regression and fresh validation

The existing enrollment/cookie/bootstrap test retains its original auth, one-use,
origin, bound and privacy assertions and now checks the complete actual TLS CSP,
duplicate directives, every security header and cookie attributes for both normal
and development configurations. Enrollment, page and bootstrap policies match.
The added pinned-probe test uses actual verified-TLS served SDK bytes and policy,
checks the SDK hash, literal hash/length, ASCII data scheme, AVIF MIME, no authority,
and valid embedded base64. It does not simulate browser Fetch or decoding.

Before the production edit, the strengthened suite ran7 tests and failed4 subtests
(both security cases in both profiles), all for the missing data: token. The raw
`focused-before.log` and original two file bodies are retained. After the fix:

- Focused web-host suite: 7 tests PASS, exit0.
- Existing and Task7 JavaScript: 39 tests PASS, zero skipped, exit0.
- `python tools/validate_project.py`: PASS, exit0.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS, exit0.
- `python -m unittest discover -s tests -v`: 485 tests PASS, exit0.
- `python tools/build_extension.py`: PASS, exit0.

All fresh commands, durations and raw log hashes are in results.json. The Python
runtime was the existing primary Python3.12; tests set XR_GATEWAY_WEBSOCKETS_PATH
to the installed pinned websockets12 pip_prebundle before construction. Narrow
execution elevation permitted that dependency and owned loopback TLS fixtures.
No tests, authority, vendor, settings, runtime, trust or scientific semantics changed
outside the two approved paths. No Git operation or native/browser QA was performed.

## Sealed source and preservation

51-file before/after validation checkpoint SHA256:
`8426de8d5988adcf31762fede8557a77e95e1757fbd752c44e6ab67379a563f6`. Checkpoint bytes match across all final checks.

- `tests/test_xr_interface_web_host.py`: `ab8d4211cdf2201756aafe1e0424ab8c90f41ae6c0c7adce4e1665b94352fcc6` (14162 bytes).
- `tools/serve_xr_participant.py`: `c039c67f495feecdd6939b2718b2cbc8c0ecbd4b6359a09e89069cc49dbfae94` (24366 bytes).

All71 QA resume artifacts and their existing seal were independently hash-verified
before and after this repair. Seal remains
`fc974a433b870982bd676b51dd52732d8dff6d52dd2b8a221d26d87a47e2e8af`.
No previous evidence was overwritten. `scoped.diff`, original checkpoint/file
bodies, comparison.json and before-verification.json retain exact scope provenance.
The frozen105 obligations and external anchor were neither edited nor executed.
Root alone runs the unchanged deterministic gate, then independently routes QA.
