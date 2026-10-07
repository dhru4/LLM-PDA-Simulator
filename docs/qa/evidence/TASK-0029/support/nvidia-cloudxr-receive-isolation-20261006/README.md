# NVIDIA support package: CloudXR receive isolation

Prepared 2026-10-06 for XR Integration Task 4 (repository TASK-0029).
Status: **HUMAN_REVIEW_REQUIRED**. Prepared locally; not transmitted.

The application must retain CloudXR. Every inbound command must follow:

WebXR client -> dedicated CloudXR/OpenXR UUID channel -> bounded raw bytes -> protocol validation and authentication -> narrow gateway -> existing StudyService / PlatformRuntime.

No unvalidated client-selected event name may reach the global Kit event bus, including through a default or legacy channel that bypasses the dedicated gateway. Public Kit OpenXR interoperability and NVIDIA's opaque-channel APIs make a custom raw channel plausible. The unresolved requirement is a supported, version-specific way to exclude the default event relay and establish receive bounds and ownership. This package does not assert that NVIDIA has no such mechanism; it requests the missing contract for the inspected stack.

## Contents

- `nvidia-support-question.md`: precise vendor question and requested answer checklist.
- `environment-and-api.json`: pinned extension/runtime versions, public API candidates, installed-file fingerprints and explicit limitations. Vendor source and binaries are excluded.
- `native-isolation-acceptance-plan.md`: proposed native network/sentinel verification, with positive controls and receipt/rejection evidence. All runtime tests are **NOT_EXECUTED**.
- `public-references.md`: primary NVIDIA sources and their evidentiary limits.
- `SHA256SUMS.json`: hashes and sizes of these package members, excluding the checksum file itself.

Only documentation and read-only discovery were performed for this investigation. No vendor patch, ABI/vtable technique, guessed handle, component removal, runtime replacement, alternate transport, production implementation or QA verdict is included. No credentials, participant data, private project source, machine account paths, or raw historic QA logs are bundled. The outer ZIP checksum is recorded separately in the task's local packaging receipt.

## Resume criteria

NVIDIA must identify the exact supported API/configuration for raw UUID receive and default-relay exclusion on the stated versions, or explicitly identify the unsupported requirement and the supported version that provides it. A preference setting or a UUID alone is insufficient evidence of exclusion.

After receiving that contract, the Orchestrator reviews the smallest scoped design and freezes the deterministic Pre-QA gate. Implementation and independent QA follow only through the repository workflow. Native QA must show that forbidden outer events cannot reach the sentinel before validation, with verified delivery/rejection and successful valid traffic as controls. Task 4 remains unimplemented and unaccepted pending those gates; no merge is authorized.
