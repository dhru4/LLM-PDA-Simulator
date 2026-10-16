# Kit110.3 migration phase A static receipt

PHASE_A_RECEIPT_READY. Acquisition/static inspection only, same incomplete
repair2/3. No project production/app/XR source edits, Kit/native app launch,
build/precache, lock regeneration, renderer control, Meta/registry action,
installation bypass or acceptance/QA claim occurred in this phase.

Exact approved plan SHA256:
`b38aad05417303ff619d186015ad5f87e5c24a3dd64426435d57283f58c998eb`.
All three approved commands exited0; separate raw logs retained:

1. Official `git clone --no-checkout` into new
   `D:/ov/kit-app-template-llmpda-1103` (`clone.log`).
2. Detached exact commit `0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de`
   (`checkout.log`). New tracked diff/status empty after acquisition.
3. From that checkout, exact official `tools/packman/packman.cmd pull
   tools/deps/kit-sdk.packman.xml -p windows-x86_64 -t
   platform_target=windows-x86_64 -t platform_target_abi=windows-x86_64 -t
   config=release` (`packman_pull.log`). No login/license prompt occurred;
   shipped licenses remain intact, with no inferred redistribution permission.

New `_build/windows-x86_64/release/kit` junction resolves to
`D:/packman-repo/chk/kit-kernel/110.3.0+feature.windows-x86_64.release`.
Shipped `kernel/config/kit-core.json` identifies actual acquired build
`110.3.0+feature.371399.00c488ae.gl`, build371399/hash00c488ae/release/windows;
this declaration is paired with all installed payload member hashes, not a
runtime getter claim. kit.exe has no FileVersion/ProductVersion resource;
that absence is retained in `executable_version_resources.json`.

`static_receipt.json` records XML/bootstrap/config/kernel/binary/license hashes,
88 shipped dependency declarations, three available core extension configs,
Python ABI3.12 and raw driver-requirements text/hash. Declared Carbonite
210.3.2+release.14366.2926fc80.gl; OpenUSD0.25.11.kit.5-gl.21175 and extension
targetu7f41+stock+25.11+cxx11; CUDA12.8.0-5; Python3.12.13+nv3 with executable
version resource3.12.13. RTX payload declaration is
110.3.0+feature.371399.00c488ae.gl.windows-x86_64-rendering-usd_25.11_3.12-00c488aec8.
Only core client/async-engine/registry extensions ship here; XR/renderer/PhysX
resolution is not established by kernel acquisition. Existing official
Packman8.3.0 and bootstrap Python3.12.13-nv3 were reused, with ready markers
dated2026-08-14; tooling hashes/markers are recorded, no new tooling prompt.

Packman downloads to a temporary directory and deletes its archive at return
(public main.py1233/1304 and utils.py189–201); installed `.packman.sha1` is a
zero-byte completion marker, not a published checksum. Root approved one exact
official HTTPS refetch, stored only under the new checkout `_verification/`,
without extraction/install/execution. `archive_receipt.json` records resolved
URL, actual HTTP headers, SHA256/bytes/CRC/member comparisons:

- Archive bytes80539423; SHA256
  `68f57d041a913069b87e7aefe2e8c47f3bf67fac66ec280940f3a67fc5855127`.
- All4959 ZIP members pass CRC and match installed payload SHA256; no mismatch.
- Installed extra only `.packman.sha1`. HTTPS/ETag/frozen hashes are provenance,
  not a publisher-signature or externally published SHA authenticity claim.

`preservation_before.json`/`preservation_after.json` match all1273 root-protected
rows, all6 candidate hashes, all230 prior Task3 evidence files, 331 bounded old
checkout/runtime critical/config/source files and217 old links. Old HEAD
483e364a4176f102f2d3c3aaf9f301a103d61d69, modified premake5.lua/repo.toml/local
source state, and linked110.2 target unchanged. The bounded old-runtime scope
is explicit; shared-cache binaries were not exhaustively hashed. Before/after
related-process snapshots match owner MetaPID3308/birth/path/parent exactly;
no Kit/Hub appears. Project/source/Task2/science/governance bytes unchanged.

Public shipped text/header/config search found no saveUsdAttributes occurrence.
Its exact type/session value/default/timing/read-only-cameraISO/edit-target/
cleanup semantics remain NOT_ESTABLISHED, with no guessed False or flag applied.
The declared renderer payload and official registry resolver are the next
dependency stage; phase A did not acquire them. Research was promptly notified
of the new kernel path/build/declarations for read-only contract investigation.

The initial static inventory collector attempted strict JSON parsing on shipped
commented driver-requirements.json and failed. Original `static_inventory.log`
retains the error. Corrected `static_inventory_r2.log`/receipt preserve exact
driver text/hash as NOT_PARSED commented JSON without rewriting vendor metadata.
This evidence formatting issue is not a native failure or repair-cycle change.

Original production105 anchor/tuple/independent expected canonical SHA256
`31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7` unchanged.
No gate, validators or acceptance run by Implementation in acquisition phase.
PhaseB project/app/routing changes still require Root review and separate freeze.
