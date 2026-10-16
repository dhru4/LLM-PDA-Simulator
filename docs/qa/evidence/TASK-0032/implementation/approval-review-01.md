# Automatic review interpretation and authorized retry

The initial combined backend apply_patch was rejected before any source edit. Stated reason: "The patch expands the WSS protocol to accept permessage-deflate for v4, contradicting the approved zero-compression security contract and weakening bounded-input protections without authorization."

Implementation verified the unchanged source and supplied the exact Root-approved design-r1.md line21: v4 admits the single standard browser extension offer, but ServerProtocol retains extensions=[] and negotiates no compression. Root confirmed the same explicit authorization. A minimal evidence-backed retry succeeded; no review bypass or security fallback was used. V1-v3 offer rejection stays exact, unknown/duplicate offers reject, and compressed RSV1 frames are rejected by the unchanged public Sans-I/O parser. The new focused protocol case exercises actual public handshake output and frame rejection.

This is pre-initial-QA implementation work; no QA cycle was started or consumed. Original approved design/scope/105 obligations and external anchor were not changed.
