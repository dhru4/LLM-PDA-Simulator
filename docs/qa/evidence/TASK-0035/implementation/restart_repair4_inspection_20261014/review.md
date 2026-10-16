# Independent read-only status rejection review — authorized cumulative cycle4

Production remains frozen at candidate e0d68a6172f951839a8e769700e1b553f04d7d5edccc4256fce96f6d785c9db2.
Only this new evidence file was written. No source/test/doc, native/UI/process,
network/private/profile/Git or installed-artifact mutation. No duplicate I/O stress.
This is the separately authorized one additional cumulative cycle4, not a reset.

## Qualified source findings

1. runtime.read_status defaults now=time.time to the callable, not its result.
   It does not freeze an import-time timestamp. Both current native readiness and
   connected health calls use that default; the retained-lease historical reader
   separately supplies the recorded timestamp intentionally. No default-clock
   initialization defect was found.
2. bootstrap.empty_facts produces the exact required run_id/PID/observed_at/state
   and seven boolean keys. observations derives boolean fields explicitly and uses
   the allowed current RuntimeState values. Connecting changes connected, not the
   schema/identity. Run ID comes from the fixed owned launch environment and PID
   from that same Kit process. No normal valid-publication schema/type/run/PID
   rejection defect was established.
3. read_live_json opens one shared handle, bounds bytes, closes it, then decodes and
   parses with duplicate-key rejection. read_status catches all opening/read/JSON/
   validation errors and returns None. Its runtime consumer records status_invalid
   and immediately starts normal owned cleanup. Thus an exception before any parsed
   dictionary produces the exact observed terminal reason; healthy neighboring
   watcher reads cannot prove that this distinct open succeeded.
4. Existing exact0..5s age, identity/schema/type and state checks are unchanged.
   This review provides no evidence to widen them, bypass malformed status, cache
   old snapshots or alter expiry. The previously recorded live parent's exact
   lower-level exception remains uncaptured; no source-only inference replaces it.

## Independent Research coordination

Research reported its exact original-function disposable stress reproduction:
successful publisher4 writes; reader59 calls then read_status None; traced
CreateFileW raised PermissionError/WinError32/errno13 through open_live_snapshot
line121. No dictionary had been parsed and validation/time had not been reached.
See research/restart_repair4_20261014/concurrent_snapshot_probe.py/.json. This is
the separately qualified controlled OS-open failure, not a new native QA claim by
Implementation. It establishes a concrete path from concurrent publication to the
recorded status_invalid trigger without assuming a clock or schema problem.

Root asked this independent reviewer to stop further clock investigation after
that concrete evidence. No clock-policy change or other design is proposed here.
Await Research design, root approval and independently frozen scope before any
production repair. Owner's physical-Quest incident cause remains UNKNOWN; Task7
Confirm/look-focus and all previous UNKNOWN evidence stay preserved.
