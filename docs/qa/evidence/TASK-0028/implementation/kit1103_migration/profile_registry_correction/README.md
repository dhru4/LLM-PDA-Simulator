# Task3 profile registry correction handoff

READY_FOR_PRE_QA. This is the approved same-cycle correction within repair 3/3; no additional repair cycle was consumed. Production and test sources are frozen.

The launcher admits only the two pinned task-owned-profile directory junction aliases for `omni.kit.uiapp-0.0.0+00c488ae`. It requires the exact mount-point tag, canonical registry target, directory inventory and three-file payload; ordinary copied directories and other links are rejected. Traversal inspects each entry before descending and rechecks alias, target, boundary, root and marker identities. Policy comes only from the verified production provenance. Existing marker bytes and launch/profile paths remain unchanged. Detached admission facts are available in dry-run output and immediately before an actual launch.

Only four approved source files changed:

| File | Final SHA-256 |
| --- | --- |
| `tools/launch_kit1103.py` | `c9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb` |
| `apps/kit1103/application_provenance.json` | `2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151` |
| `tests/test_kit1103_migration.py` | `32dc7c94ca04379f9ccd1a6992bce603e3e9297f0696c80e887ae3abdd3c7fcb` |
| `docs/XR_META_SIMULATOR.md` | `4f176805ec6fe4c9f40f85f9f8ab7769f66db4781abe91940c97708c479e5674` |

Provenance is the exact root-approved copy, adding only `profile_registry_packages`; the original 214-package graph and 4,959 kernel-member pins are unchanged. The other four B3 candidate files and adapter are unchanged. `source_checkpoint.json` proves exact AST/constant preservation of the owner-approved metadata helper, original preservation test and metadata negative test against approved source SHA `45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111`. All original test names remain; only the two authorized profile tests were added.

Validation completed with all final commands exiting zero:

- Migration discovery: 13 tests PASS in 19.325s, including real temporary Windows junction fixtures and repeat read-only admission of the existing owned profile.
- Full discovery: 379 tests PASS in 35.899s; original nine Meta tests also PASS.
- Project, USD-path and application validators PASS. USD validation used the disclosed text fallback outside Omniverse.
- Two deterministic extension builds PASS with identical ZIP SHA `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.
- Eight legacy and migration dry-runs PASS; the existing profile was present before and after, with no profile creation or native launch.

`targeted_1.log` and `targeted_1_correction.md` preserve the initial two fixture failures caused by cmd parsing forward-slash targets. The fixture uses Windows path rendering and a bounded timeout; `targeted_2.log` preserves the successful correction. Temporary cleanup removes the junction itself before verified temporary-root removal, without traversing the vendor target.

Preservation receipts match 1,273 protected rows, 896 Task2 files, 230 earlier Task3 evidence files and 331 old critical files. All 23 shared-profile recorded paths exist; 22 raw hashes match. The one previously approved generated-metadata two-hash variant remains explicitly recorded as a raw mismatch with valid approved scope, rather than relabeled as a raw match. No user configuration, vendor payload, application, adapter, scientific source or registry/profile setting was changed.

`checks_receipt.json` and `source_checkpoint.json` contain the exact checks and hash records. Root's independent 141-obligation gate uses externally supplied canonical SHA `2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0`; anchors, obligations and prior findings remain untouched. Root reported PRE_QA_READY 141/141 and resumed independent QA. Implementation did not run the gate or native acceptance. No stereo, physical-head, scientific equivalence, publisher-archive or historical-license acceptance is claimed. No staging, commit, push, merge or tag occurred.
