# Implementation validation attempts — XR8

No Omniverse or participant runtime was launched by Implementation. Native QA is
independent and requires the Orchestrator's anchored Pre-QA gate.

Initial restricted full-suite invocations stopped at the first existing Windows
asyncio test. A single-test faulthandler diagnosis showed `socket.py:647 socketpair`
waiting in `socket.py:295 accept`, reached through asyncio Windows proactor
`_make_self_pipe`. This is the restricted Windows loopback sandbox, not a Task7
repair. The exact owned unittest PID31352, direct-capture retry PID13656
(parent11276), and single-test faulthandler diagnostic PID16996 were read back
through CIM and their command lines checked before stopping only those test
processes. Original partial outputs are retained in unittest.log and
unittest-direct.log. No application, gateway or unrelated process was terminated.

The first host-context retry ran 527 tests in143.814s and failed3/errors7 because
TEMP/TMP pointed to ignored workspace build storage. Existing XR credential/config
guards correctly reject private temporary files inside the repository. The source
guards and old tests were preserved. See unittest-unsandboxed.log.

The next host retry explicitly verified canonical external TEMP/TMP under the new
Task8 private test-temp sibling. It ran543 tests in52.685s; all original baseline
checks succeeded, with one new packaging receipt assertion failing because a
justified launcher TLS-preflight correction and rebuild were still underway. The
failed attempt is retained in unittest-external-temp.log. The first focused pass
after that source edit similarly caught the stale source receipt, retained in
focused-final.log. Neither result was relabeled PASS.

Actual read-only trusted TLS preflight exposed a TLS1.3 close race: the client
could close while the server completed handshake/session tickets, producing a
false rejection. Only the new wrapper was corrected to create a finite local TCP
pair and exchange one completion byte after verified TLS. No auth, TLS verification
or original transport logic was changed. Offline positive host TLS handshakes then
passed for both configured authorities. New automated tests cover three consecutive
trusted handshakes, wrong hostname and untrusted CA; no enrollment or Kit is started.

Final allowlisted onefile/windowed build succeeded with Python3.12.4,
PyInstaller6.22.3 and Tcl/Tk8.6.13. This build interpreter is separate from admitted
Kit's unchanged embedded Python3.12.13. Final EXE SHA256:
`a14e73a843fb4ac86e42b937d384b562a4e5b68b60c983fb6688ae26229fadd1`.
See exe-build-final.log, build-receipt-final.json, source-receipt-final.json and
build-dependencies.txt. Package collection has no private credentials or Task7 code.

Final focused launcher/packaging verification:28 tests PASS, exit0, including real
trusted TLS fixtures and current artifact/source hashes; see
focused-final-verified.log. Final full-suite host capture is unittest-final.log;
the exact command is `python -m unittest discover -s tests -v`, with external
task-owned TEMP/TMP and direct OS file capture. Final three other normal command
outputs are project-final.log, usd-final.log and extension-final-verified.log.
The intermediate extension-final.log records a sandbox temporary-directory
permission error; rerunning with explicit permitted build temp succeeded, exit0.
Final complete full suite:545 tests in52.835s, PASS, exit0. No required automated
check remains failing on the frozen candidate.

Unrelated Task7 behavior was not re-tested natively, repaired or accepted. Its
post-ABORT/reconnect START Confirm/look-focus issue remains unresolved, cause UNKNOWN,
second pinch/START blocked or unexecuted. Optional QR omitted as approved. Physical
Quest trust/network/hardware acceptance remains unexecuted by Implementation.
