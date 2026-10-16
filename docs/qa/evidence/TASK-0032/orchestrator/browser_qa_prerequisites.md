# Task32 browser QA prerequisite package

The owner deployment question is pending. No answer or trust-store change is inferred.
This record prepares the missing input; it does not grant a QA PASS or manual testing readiness.

To run the required browser phase, supply:

- The exact browser-trusted HTTPS hostname/origin and available HTTPS/WSS ports.
- Absolute paths to the external PEM certificate chain and matching private key. Provide paths only, never secret contents.
- Confirmation that the actual host-managed browser already trusts that chain and the certificate SAN matches the supplied hostname.

The Task7 deployment tools require explicit private configuration outside the repository. QA will generate its own bounded, short-lived test grant and one-use enrollment proof; private keys, proofs, grants and configuration contents must not enter evidence, URLs or browser storage. Only the ordinary enrollment flow may establish the test session.

Existing instructions: docs/XR_PARTICIPANT_INTERFACE.md. Preserve the exact protocol4 permissions/catalog/context and scoped public media composition. Loopback is the default; LAN deployment requires an explicit approved bind/origin configuration. Do not create a tunnel, alter firewall/DNS/trust stores, import browser credentials/profiles, bypass certificate warnings, disable TLS verification or substitute a transport.

Verified Node TLS and the temporary native-test CA establish local control evidence only. They do not establish browser trust, WebXR permission, synthetic hand/head interaction or decoded CloudXR stereo media. Those required browser results remain unexecuted until a suitable deployment is available. Existing QA phase checkpoints and source/helper/runtime/input fingerprints must be independently verified on resume; preserve all completed evidence and the current repair counter.
