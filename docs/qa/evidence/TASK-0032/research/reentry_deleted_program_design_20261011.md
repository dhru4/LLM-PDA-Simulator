# Same cycle17: deleted-current-program restoration correction

**RECOMMEND_DESIGN_REVIEW: exactly `clients/xr_participant/panel.js` and existing `clients/xr_participant/tests/media.test.mjs`.** Research performed read-only source/evidence inspection. No code/test edits, execution, browser/native action, vendor changes or credentials. Original reports remain unchanged.

The new safe receipt `qa_cycle_18_reentry_diagnostic_v2/console_enter2.json` proves second entry reached sdk_create_session with a created WebXR session and the pinned SDK's RENDERER_INIT wrapper at 03:04:35.806Z. It does not record the underlying GL predicate. A reachable project restoration defect is now source-backed; whether it caused that exact live failure remains to be established by focused QA.

## Concrete source chain

Pinned distributed CloudXR.js6.1 SHA256 `c8849de91ffa06abddc282f64d2b406f6e27b135ac567d473b6397d3634b1a7a`:

1. SDK Renderer.render uses its own program at text offset1532888 and returns without unbinding that program. It unbinds framebuffer/texture/VAO, not CURRENT_PROGRAM.
2. Project `media.js` renders SDK media then draws the panel inside withGlState; `panel.js:5` captures CURRENT_PROGRAM and `:13` restores it. Thus the SDK program can remain current after each completed frame.
3. SDK renderer cleanup deletes its program at offset1519831. Public disconnect later invokes reset/cleanupResources around1111482; the project retains the same canvas across closed-app replacement (`app.js:164,177–187`).
4. During the next entry, panel construction uses withGlState before SDK creation (`media.js`, panel stage). withGlState currently restores its captured program unconditionally. A program marked for deletion can still be current and appear valid to isProgram, yet cannot safely be passed to useProgram again under the browser contract below.
5. SDK initializeWebGL unconditionally invokes its public-context error checker at offset1528397. That checker (`logOrThrow`, at1060801) reads gl.getError and throws on a pending error, even if it predates initialization. The constructor wraps it in the observed fixed renderer error around1095488. Invalid restoration is therefore a concrete path to the observed wrapper, without a singleton guard, canvas replacement or private SDK access.

## Public deletion contract and limits

[Khronos WebGL specification](https://registry.khronos.org/webgl/specs/latest/1.0/) defines program deletion as marking for deletion and exposes isProgram/getProgramParameter/DELETE_STATUS. The distinction matters for programs still current. See also [WebGL2 specification](https://registry.khronos.org/webgl/specs/latest/2.0/).

The exact public [Chromium source commit eb59c72731d60b8f7d2e13189246a7fd2bbe0e26](https://chromium.googlesource.com/chromium/src.git/+/eb59c72731d60b8f7d2e13189246a7fd2bbe0e26/third_party/blink/renderer/modules/webgl/webgl_rendering_context_base.cc) confirms:

- deleteProgram retains the current program binding because destruction is deferred (source lines3019–3023).
- isProgram deliberately does not reject a current program marked for deletion (4889–4898).
- getProgramParameter DELETE_STATUS returns the deletion marker (4214–4229).
- useProgram calls nullable-object validation; its ordinary object validation rejects marked-for-deletion objects with INVALID_OPERATION (7242–7244,3189–3197).

This is a pinned public Chromium implementation contract, not a claim that the exact installed154 binary was reconstructed. The exact154 tag page was unavailable through the research web tool. No actual retained CURRENT_PROGRAM/DELETE_STATUS/error flag exists from the failed attempt. The concrete reachable invalid restore is established from source; historical attribution and repaired runtime success still require fresh evidence.

## Smallest correction

Within withGlState's existing finally block, restore the saved program only when it is non-null, public gl.isProgram(saved.program) is true, and public gl.getProgramParameter(saved.program, gl.DELETE_STATUS) is **exactly false**. Otherwise call gl.useProgram(null). Query DELETE_STATUS only after isProgram true; fully destroyed objects must not receive an invalid query. Null stays null. A live nondeleted program is restored unchanged; all other saved state, action result, original exception/finally behavior and owned resources remain unchanged.

This prevents creation of an invalid restore. It neither drains error flags nor suppresses the SDK checker: **no gl.getError, error loop, getProgramInfoLog, private renderer field, forced context loss, replacement canvas, guessed wait or session reset**. It does not change scientific behavior, participant copy, view/lifecycle authority, protocol, TLS/CSP or production/headset input. Do not expand to other GL object types without independent evidence.

## Focused tests and acceptance

In existing media.test.mjs import the production withGlState and model the public deferred-deletion behavior explicitly. Exact proposed cases:

- `gl_state_restore_skips_current_marked_deleted_program_even_when_isProgram_true`: saved current program remains valid by isProgram, DELETE_STATUS true; a direct attempt to use it would set INVALID_OPERATION; production helper binds null and adds no error.
- `gl_state_restore_preserves_live_program_and_other_state`: action switches programs; helper restores the original live program and all existing bindings/scalars.
- `gl_state_restore_skips_destroyed_program_without_invalid_delete_status_query`: isProgram false prevents the invalid query; null is restored.
- `gl_state_restore_detects_program_deleted_during_action`: action changes current program and deletes the saved object; restore must recheck validity after the action and bind null.
- `gl_state_restore_keeps_primary_exception_and_never_drains_errors`: throwing action identity preserved; pre-existing unrelated error untouched; no getError call.
- `same_canvas_second_entry_after_sdk_program_deletion_has_no_invalid_restore`: actual XRView entry/frame/leave and second owner share the fake public context; SDK mock leaves current program bound then marks it deleted during cleanup; next SDK initialization rejects pending error. Exercise the real production helper, not a patched fake success; keep input/listener/frame/panel cleanup assertions.

If the existing composition test carries a literal panel hash, Root must separately admit only its exact hash-fixture update as a third path; no behavioral assertion or obligation change.

Implementation runs affected Node tests and required applicable regression/Pre-QA, preserving existing assertions. Independent focused QA uses the already admitted zero-world-command stopped EXIT/reentry route: require genuine generation-specific SDK Connected/start and BOTH decoded cockpit/highway views in the second generation, fresh controls, no stale callback disposal, no world/journal mutation and owned cleanup. Prior first-view/control/ABORT/Meta/warning/audio evidence remains immutable; QA decides reuse and remaining Task7 gates remain required. If renderer failure persists, stop with its finite record and a proposed next boundary; do not secretly add a canvas/timing workaround.
