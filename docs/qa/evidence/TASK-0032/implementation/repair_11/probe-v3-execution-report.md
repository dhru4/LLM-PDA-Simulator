# Cycle11 v3 diagnostic — supervisor TEST_ERROR, no native result

Exactly one v3 launch ran. Root PID27356 had immediate argv/executable/creation
receipts. The supervisor captured actual root exit1, natural_exit=false,
timed_out=false and supervisor_error=ValueError. It terminated its directly owned
Popen root while handling the monitor error. No native result exists; Kit log and
stdout/stderr are empty. No Carb/settings-container observation can be inferred.

The ValueError message/reason and offending query row were not retained. The
supervisor's strict normalization rejects any row with invalid schema/PID/ticks/
executable; transient metadata disappearance is a static candidate, not established
as the observed cause. Exact failing field and query role are unknown. Recording
ValueError alone was insufficient diagnostic detail.33 descendant identities were
retained, including transient processes; this does not prove they were all alive
at the error. Cleanup retained10 RuntimeErrors without exact reasons. Most
descendants had exited. One exact owned hub child PID13384 remained; separate
held-handle verification of creation ticks,parent,executable and SHA terminated it.
Its receipt is hub-cleanup-final.json; this is separate from root exit1. Final
query confirms no retained matching owned identities. No unrelated process killed.

All frozen v3 script/tests/supervisor/recipe bytes remain exact. All51 candidate
sources,77 QA10 artifacts,41 sealed v2 artifacts and Meta runtime selection/
manifest/DLL hashes are unchanged. No second v3 launch, production/vendor/security
or Git change. Original failed monitor and cleanup outcomes remain preserved.

## Narrow helper correction proposal for Root approval

Version only the diagnostic supervisor/tests; keep the v3 probe frozen. Record
bounded fixed schema-validation reasons (object/schema/pid/creation/exe), query role
(root/owned/discovery/cleanup), PID when a valid integer, creation-present/valid
booleans, and executable-present boolean. Do not retain command lines, exception
text or arbitrary returned metadata. Saturate event counts, cap records and output.
Normalize empty/singleton/list responses. Keep valid rows when another ephemeral
row lacks metadata; treat invalid/inaccessible rows as UNKNOWN and never as owned.
An incomplete discovery latches incomplete inventory, not a false zero. Metadata
observation failure must leave the directly owned Popen root running to its
original deadline/natural exit; no immediate root kill for such a monitoring gap.

Termination still requires an exact retained PID+creation+executable identity and
matching executable hash with a held process handle. Persist direct natural/forced
root exit before child cleanup, partial child outcomes despite errors, and final
inventory completeness separately from known-live owned count. Add offline tests
for disappearing/unknown metadata, mixed valid/invalid rows, query failure, schema
reason redaction/bounds, retained child cleanup/PID reuse, direct natural/timeout
root exit and cleanup failure receipts. No subsequent native execution until Root
reviews the corrected helper and explicitly authorizes a new bounded observation.
