# Cycle11 frozen probe preflight — not executed

PREFLIGHT_CONFLICT_NOT_EXECUTED. Zero Kit/probe launches, no settings/scene/runtime
mutation, no production/test/vendor/authority or frozen-script edits.

The approved recipe requires release of borrowed Items before deleting the owned
prefix. In the frozen script, item=None occurs only after all row inspection and
optional serialization succeed. An exception in get_item_type, array inspection or
serialization after item acquisition enters the outer finally while item still
references the borrowed object; settings.destroy_item(PREFIX) then runs first.
This is a static failure-path contract conflict, not an observed Carb failure or
claim about the historical settings/cleanup cause. The ordinary success path clears
the reference; the exception path lacks equivalent release.

Proposed narrow plan: Research freezes a corrected probe with borrowed Item release
in per-row finally (also initialized before acquisition), preserving every approved
case, API, prefix, limit and recipe. Root reviews the new hash before authorizing the
one permitted execution. No automatic edit, launch or retry by Implementation.

All51 source hashes match timing checkpoint9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c.
All77 QA10 seal entries and both frozen Research hashes match; preflight-01.json
records exact pins. Runtime-selection/protected process receipts are not execution
receipts and were not claimed; this stop occurred before launch preparation.
