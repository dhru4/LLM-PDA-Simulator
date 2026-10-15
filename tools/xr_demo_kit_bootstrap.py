"""Approved-scene observations and owned resource discard; no trial authority."""
import asyncio
import ctypes
import importlib.util
import json
import os
from pathlib import Path
import socket
import time

RENDERER_ID = "omni.kit.scene_view.xr-1.0.4+wx64.r.cp312"
RENDERER_PATH = "logs/xr-task7-warning-runtime-qa15/omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312"
PARTICIPANT_ID = "llmpda.xr.participant-0.1.0"
PARTICIPANT_NAME = "llmpda.xr.participant"


class BootstrapError(RuntimeError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class NativeBindings:
    """Borrow public getters; all native access stays on the Kit coroutine thread."""
    def __init__(self):
        from llm_pda_simulator.extension import get_existing_study_service
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        from llmpda_xr_participant.extension import get_media_status, get_media_diagnostics, get_media_failure_details
        from llmpda_xr_participant.media import render_completion
        from omni.kit.viewport.utility import get_active_viewport
        from omni.kit.xr.core import XRCore
        import omni.timeline
        import omni.usd
        self.service = get_existing_study_service
        self.ownership = xr_audit_owner_status
        self.media = get_media_status
        self.diagnostic = get_media_diagnostics
        self.failure_details = get_media_failure_details
        self.render_completion = render_completion
        self.render_viewport = lambda: get_active_viewport(usd_context_name='')
        self.native_active = XRCore.get_singleton().is_xr_enabled
        self.playing = omni.timeline.get_timeline_interface().is_playing
        self.opened = omni.usd.StageState.OPENED


def replace_snapshot(temporary, destination):
    """Deliberately standalone: Kit must not import launcher/Tk dependencies."""
    temporary, destination = Path(temporary), Path(destination)
    if os.name != 'nt':
        temporary.replace(destination)
    elif destination.exists():
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.ReplaceFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p,
                                      ctypes.c_ulong, ctypes.c_void_p, ctypes.c_void_p]
        kernel.ReplaceFileW.restype = ctypes.c_int
        if not kernel.ReplaceFileW(str(destination), str(temporary), None, 0, None, None):
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        temporary.rename(destination)


def publish(run, facts):
    temporary = run / "status.tmp"
    temporary.write_text(json.dumps(facts, sort_keys=True, allow_nan=False), encoding="utf-8")
    replace_snapshot(temporary, run / "status.json")


def empty_facts(run_id, *, failed=False):
    return dict(run_id=run_id, pid=os.getpid(), observed_at=time.time(), stage_ready=False,
                service_ready=False, gateway_ready=False, media_ready=False, connected=False,
                failed=failed, timeline_playing=False, service_state="UNKNOWN")


def report_failure(run, run_id, code):
    # Fixed codes only: no native exceptions, grants or owner objects.
    path = run / "bootstrap-diagnostic.json"
    samples = []
    phase = code
    if path.is_file():
        try:
            previous = json.loads(path.read_text(encoding="utf-8"))
            samples = previous.get("samples", [])[-32:]
            if previous.get('failed') is True: phase = previous['phase']
        except Exception: pass
    path.write_text(json.dumps(dict(run_id=run_id, pid=os.getpid(), failed=True, phase=phase, samples=samples),
                               sort_keys=True), encoding="utf-8")
    publish(run, empty_facts(run_id, failed=True))


class RenderReadiness:
    """Qualify an initial target, then borrow the original frame coroutine once."""
    def __init__(self, bindings, deadline, *, root, context, owned_stage,
                 clock=time.monotonic, diagnostic=lambda phase, facts: None):
        self.bindings, self.deadline, self.clock = bindings, deadline, clock
        self.root, self.context, self.stage = root, context, owned_stage
        self.diagnostic = diagnostic
        self.task = None
        self.ready = False
        self.target = None
        self.terminal = None
        self.last_sample = None
        self.before = self.empty_target_facts()

    @staticmethod
    def empty_target_facts():
        return dict(viewport_present=False, context_present=False, id_present=False,
                    handle_present=False, default_context=False, owned_stage=False,
                    stage_path=False, retained_equal=False)

    @staticmethod
    def exception_name(error):
        name = type(error).__name__
        return name if name in {"ValueError", "TimeoutError", "RuntimeError", "CancelledError"} else "Other"

    def sample(self, phase, after, exception=None):
        facts = dict(attempt=int(self.task is not None), before=dict(self.before), after=dict(after))
        if exception is not None: facts["exception"] = exception
        value = (phase, facts)
        if value != self.last_sample:
            self.diagnostic(phase, facts)
            self.last_sample = value

    def fail(self, code, phase, facts, error=None):
        self.terminal = code
        self.sample(phase, facts, self.exception_name(error) if error is not None else None)
        raise BootstrapError(code) from None

    def probe(self):
        facts = self.empty_target_facts()
        try:
            viewport = self.bindings.render_viewport()
            facts["viewport_present"] = viewport is not None
            if viewport is None: return None, facts
            context, name, identity = viewport.usd_context, viewport.usd_context_name, viewport.id
            frame_info = viewport.frame_info
            if type(frame_info) is not dict or type(name) is not str:
                self.fail("render_target_type", "render_task_failed", facts)
            handle = frame_info.get("viewport_handle")
            facts.update(context_present=context is not None, id_present=identity is not None,
                         handle_present=handle is not None, default_context=name == '')
            if ((identity is not None and (type(identity) is not str or not identity)) or
                    (handle is not None and (type(handle) is not int or not 0 <= handle <= 0xffffffffffffffff))):
                self.fail("render_target_type", "render_task_failed", facts)
            if name != '' or (context is not None and context is not self.context):
                self.fail("render_foreign_target", "render_target_changed", facts)
            stage_id = None
            if context is not None:
                stage = context.get_stage()
                facts["owned_stage"] = stage is self.stage
                facts["stage_path"] = stage_matches(stage, self.root)
                if not facts["owned_stage"] or not facts["stage_path"]:
                    self.fail("render_foreign_target", "render_target_changed", facts)
                stage_id = context.get_stage_id()
                if type(stage_id) is not int or stage_id < 0:
                    self.fail("render_target_type", "render_task_failed", facts)
            if context is None or identity is None or handle is None:
                return None, facts
            target = (viewport, context, identity, handle, stage_id)
            if self.target is not None:
                facts["retained_equal"] = (viewport is self.target[0] and context is self.target[1] and
                                           target[2:] == self.target[2:])
            return target, facts
        except BootstrapError:
            raise
        except Exception as error:
            self.fail("render_target_getter", "render_task_failed", facts, error)

    def failure_probe(self):
        # An unavailable diagnostic getter must remain failure, never readiness.
        try:
            return self.probe()[1]
        except BootstrapError:
            return self.last_sample[1]["after"]

    async def complete(self):
        target, facts = self.probe()
        if target is None or not facts["retained_equal"]:
            self.fail("render_target_changed", "render_target_changed", facts)
        # No await between retained-target entry validation and original invocation.
        try:
            result = await self.bindings.render_completion()
        except asyncio.CancelledError as error:
            if self.terminal is None:
                self.terminal = "render_target_failed"
                self.sample("render_task_failed", self.failure_probe(), self.exception_name(error))
            raise
        except Exception as error:
            self.fail("render_target_failed", "render_task_failed", self.failure_probe(), error)
        if result is not None:
            self.fail("render_target_failed", "render_task_failed", self.failure_probe(), RuntimeError())
        target, facts = self.probe()
        if target is None or not facts["retained_equal"]:
            self.fail("render_target_changed", "render_target_changed", facts)
        self.sample("render_complete", facts)

    def update(self, facts):
        candidate = facts["media_ready"]
        facts["media_ready"] = False
        if self.terminal is not None:
            raise BootstrapError(self.terminal)
        if self.ready:
            facts["media_ready"] = candidate
            return
        if self.clock() >= self.deadline:
            self.fail("render_timeout", "render_timeout", self.failure_probe(), TimeoutError())
        if self.task is None and candidate:
            target, present = self.probe()
            if target is None:
                self.sample("render_waiting_initial_target", present)
                return
            self.target = target
            self.before = dict(present)
            self.task = asyncio.ensure_future(self.complete())
            self.sample("render_task_started", present)
        if self.task is not None and self.task.done():
            try:
                self.task.result()
            except BootstrapError as error:
                raise BootstrapError(error.code) from None
            except asyncio.CancelledError as error:
                self.fail("render_target_failed", "render_task_failed", self.failure_probe(), error)
            except Exception:
                raise BootstrapError("render_target_failed") from None
            self.ready = True
            # This invocation's facts were freshly re-observed after frame completion.
            facts["media_ready"] = candidate

    async def close(self):
        if self.task is not None:
            if not self.task.done(): self.task.cancel()
            try: await self.task
            except (asyncio.CancelledError, Exception): pass


def finite_public_facts(owned):
    """Original public copied facts only; never settings, paths, owner/token objects."""
    result = {}
    try:
        bindings = owned.bindings
        state = bindings.ownership()
        result.update(ownership=state.disposition if state.disposition in {"active", "free", "quarantined", "unknown", "orphaned", "unavailable"} else "unknown",
                      audit_busy=bool(state.busy), native_active=bool(bindings.native_active()),
                      stage_match=bool(owned.context.get_stage() is None or
                          (owned.context.get_stage() is owned.stage and stage_matches(owned.stage, owned.root))))
        enabled = owned.app.get_extension_manager().get_enabled_extension_id(PARTICIPANT_NAME)
        result.update(participant_enabled=bool(enabled), participant_identity_match=enabled in ("", None, PARTICIPANT_ID))
        for name, getter in (("media", bindings.media), ("diagnostic", bindings.diagnostic), ("failure_details", bindings.failure_details)):
            value = getter()
            result[name + "_observed"] = value is not None
            if type(value) is dict:
                allowed = {"media": {"profile_owned", "anchor_owned", "stopping", "failed", "setting_count", "calibrations"},
                    "diagnostic": {"phase", "failure_phase", "failure_reason", "scene_admitted", "cleanup_failed"},
                    "failure_details": {"setting_ordinal", "setting_operation", "requested_type", "observed_type", "item_type",
                        "child_count", "array_length", "cleanup_phase", "cleanup_restore_ordinal", "cleanup_error_name"}}[name]
                result[name] = {k: v for k, v in value.items() if k in allowed and (v is None or type(v) is bool or
                    (type(v) is int and 0 <= v <= 65535) or (type(v) is str and len(v) <= 48))}
        gateway = owned.gateway
        result["gateway_captured"] = gateway is not None
        if gateway is not None:
            result.update(gateway_closed=bool(gateway.closed), subscription_present=gateway.subscription is not None,
                          server_present=gateway.server is not None, journal_present=gateway.journal is not None)
            if gateway.server is not None:
                server = gateway.server
                result.update(worker_count=min(64, len(server.workers)), listener_present=server.listener is not None,
                              acceptor_alive=bool(server.acceptor is not None and server.acceptor.is_alive()))
            if gateway.journal is not None:
                journal = gateway.journal.status()
                result.update(journal_failed=bool(journal["failed"]), writer_alive=bool(journal["writer_alive"]),
                              pending_tickets=min(65535, journal["pending_tickets"]))
    except Exception:
        result["observation_failed"] = True
    return result


def approved_scene(root):
    return (root / "scenes/highway_v4_physics.usda").resolve()


def stage_matches(stage, root):
    return stage is not None and Path(stage.GetRootLayer().realPath).resolve() == approved_scene(root)


def successful_stage_result(value):
    return type(value) is tuple and len(value) == 2 and value[0] is True and type(value[1]) is str


async def open_owned_stage(root, context, opened):
    result = await context.open_stage_async(str(approved_scene(root)))
    if not successful_stage_result(result):
        raise BootstrapError("stage_open")
    stage = context.get_stage()
    if context.get_stage_state() != opened or not stage_matches(stage, root):
        raise BootstrapError("stage_identity")
    return stage


def renderer_admitted(root, manager):
    enabled = manager.get_enabled_extension_id("omni.kit.scene_view.xr")
    if not enabled:
        return False, False
    metadata = manager.get_extension_dict(enabled)
    valid = bool(metadata is not None and metadata["package/packageId"] == RENDERER_ID and
                 Path(manager.get_extension_path(enabled)).resolve() == (root / RENDERER_PATH).resolve())
    return valid, not valid


def media_health(media, diagnostic):
    if media is None and diagnostic is None:
        return False, False
    if type(media) is not dict or type(diagnostic) is not dict:
        return False, True
    # Original public getters validate/copy exact field sets and native types.
    failed = bool(media["failed"] or diagnostic["cleanup_failed"] or
                  diagnostic["failure_phase"] is not None or diagnostic["failure_reason"] is not None)
    ready = bool(media["profile_owned"] and not media["stopping"] and
                 diagnostic["scene_admitted"] and not failed)
    return ready, failed


def listener_probe():
    """Pure finite socket work; no Kit objects, callbacks, authentication or settings."""
    try:
        with socket.create_connection(("127.0.0.1", 49100), timeout=.05):
            return True
    except OSError:
        return False


async def observations(root, run_id, *, app, context, owned_stage, bindings, prior_failed=False):
    result = empty_facts(run_id, failed=prior_failed)
    result["timeline_playing"] = bool(bindings.playing())
    stage = context.get_stage() if context.get_stage_state() == bindings.opened else None
    result["stage_ready"] = bool(stage is owned_stage and stage_matches(stage, root))
    if stage is not None and not result["stage_ready"]:
        result["failed"] = True
    service, service_stage = bindings.service()
    if service is not None:
        status = service.status()
        result["service_state"] = status.state.value.upper()
        result["service_ready"] = bool(result["stage_ready"] and not status.closed and
                                       status.manager_attached and service_stage is stage)
    ownership = bindings.ownership()
    owner = ownership.owner
    if owner is not None:
        server = owner.server
        result["gateway_ready"] = bool(result["service_ready"] and ownership.disposition == "active" and
            not owner.closed and owner.host.service is service and owner.host.stage is stage and
            owner.subscription is not None and owner.sessions.protocol_version == 4 and
            server is not None and server.protocol_version == 4 and server.listener is not None and
            server.acceptor is not None and server.acceptor.is_alive() and not server.stop.is_set())
        with owner.sessions.lock:
            current = owner.sessions.current
            result["connected"] = bool(result["gateway_ready"] and current is not None and owner.sessions.valid(current.generation))
    renderer_valid, renderer_failed = renderer_admitted(root, app.get_extension_manager())
    media, diagnostic = bindings.media(), bindings.diagnostic()
    media_valid, media_failed = media_health(media, diagnostic)
    result["failed"] = bool(result["failed"] or renderer_failed or media_failed or
                            (media is not None and media["stopping"]) or
                            ownership.disposition in {"quarantined", "orphaned", "unknown"})
    admitted = bool(not result["failed"] and result["gateway_ready"] and renderer_valid and
                    media_valid and bindings.native_active() and not result["timeline_playing"])
    if admitted:
        result["media_ready"] = bool(await asyncio.to_thread(listener_probe))
    return result


class OwnedStop:
    """Observe original shutdown, then discard only the retained approved stage."""
    def __init__(self, root, app, context, bindings, *, timeout=40, clock=time.monotonic, diagnostic=lambda phase, facts: None):
        self.root, self.app, self.context, self.bindings = root, app, context, bindings
        self.stage = None
        self.gateway = None
        self.media_seen = False
        self.started = False
        self.timeout, self.clock = timeout, clock
        self.diagnostic = diagnostic
        self.last_record = (None, 0)

    def record(self, phase):
        now = time.monotonic()
        if phase == self.last_record[0] and now - self.last_record[1] < .25:
            return
        self.last_record = (phase, now)
        self.diagnostic(phase, finite_public_facts(self))

    def fail(self, code):
        self.record(code)
        raise BootstrapError(code)

    def capture(self):
        ownership = self.bindings.ownership()
        if ownership.disposition in {"quarantined", "orphaned", "unknown"}:
            self.fail("audit_disposition")
        owner = ownership.owner
        if owner is not None:
            if ownership.disposition != "active" or (self.gateway is not None and self.gateway is not owner):
                self.fail("gateway_identity")
            if owner.host.stage is not None and owner.host.stage is not self.stage:
                raise BootstrapError("foreign_stage")
            self.gateway = owner
        media, diagnostic = self.bindings.media(), self.bindings.diagnostic()
        _, failed = media_health(media, diagnostic)
        if failed:
            self.fail("media_failure")
        if media is not None:
            self.media_seen = True
        elif not self.media_seen and (owner is not None or self.bindings.native_active()):
            raise BootstrapError("media_observation")

    def guard_stage(self):
        current = self.context.get_stage()
        if current is not None and (current is not self.stage or not stage_matches(current, self.root)):
            raise BootstrapError("foreign_stage")

    def drained(self, manager):
        self.guard_stage()
        enabled = manager.get_enabled_extension_id(PARTICIPANT_NAME)
        if enabled and enabled != PARTICIPANT_ID:
            raise BootstrapError("participant_identity")
        ownership = self.bindings.ownership()
        if ownership.disposition in {"quarantined", "orphaned", "unknown"}:
            self.fail("audit_disposition")
        if ownership.owner is not None and ownership.owner is not self.gateway:
            self.fail("gateway_identity")
        media, diagnostic = self.bindings.media(), self.bindings.diagnostic()
        _, failed = media_health(media, diagnostic)
        if failed:
            self.fail("media_failure")
        gateway_clean = self.gateway is None
        if self.gateway is not None:
            server, journal = self.gateway.server, self.gateway.journal
            if server is None or journal is None:
                self.fail("gateway_resources_missing")
            state = journal.status()
            if state["failed"]:
                self.fail("journal_failed")
            gateway_clean = bool(self.gateway.closed and self.gateway.subscription is None and
                not server.workers and server.listener is None and
                (server.acceptor is None or not server.acceptor.is_alive()) and
                state["writer_alive"] is False and type(state["pending_tickets"]) is int and state["pending_tickets"] == 0)
        # Getter absence can mean malformed facts; require independent original
        # native/gateway/journal/audit facts and the captured previous owner release.
        return bool(not enabled and not self.bindings.native_active() and media is None and diagnostic is None and
                    ownership.disposition == "free" and not ownership.busy and ownership.owner is None and gateway_clean)

    async def stop(self):
        self.started = True
        self.record("stop_requested")
        began = self.clock()
        deadline = began + self.timeout
        def remaining(limit):
            value = min(limit, deadline - self.clock())
            if value <= 0:
                self.fail("cleanup_timeout")
            return value
        self.guard_stage()
        manager = self.app.get_extension_manager()
        enabled = manager.get_enabled_extension_id(PARTICIPANT_NAME)
        if enabled:
            if enabled != PARTICIPANT_ID or Path(manager.get_extension_path(enabled)).resolve() != (self.root / "app_exts/llmpda.xr.participant").resolve():
                raise BootstrapError("participant_identity")
        self.capture()
        if enabled:
            manager.set_extension_enabled_immediate(enabled, False)
        self.record("participant_disabled")
        drain_deadline = min(began + 35, deadline - min(6, self.timeout / 2))
        while not self.drained(manager):
            self.record("drain_pending")
            drain_remaining = min(drain_deadline - self.clock(), remaining(35))
            if drain_remaining <= 0:
                self.fail("drain_timeout")
            await asyncio.wait_for(self.app.next_update_async(), drain_remaining)
        self.guard_stage()
        self.record("original_resources_drained")
        if self.context.get_stage() is not None:
            allowance = remaining(5)
            result = await asyncio.wait_for(self.context.close_stage_async(), allowance)
            if not successful_stage_result(result) or self.context.get_stage() is not None:
                raise BootstrapError("stage_close")
        for _ in range(3):
            allowance = remaining(2)
            await asyncio.wait_for(self.app.next_update_async(), allowance)
        if self.context.get_stage() is not None:
            raise BootstrapError("foreign_stage")
        remaining(1)
        self.record("stage_closed_quit")
        self.app.post_quit(0)


def stop_requested(run, run_id):
    marker = run / "stop.json"
    return marker.exists() and json.loads(marker.read_text(encoding="utf-8")) == {"run_id": run_id, "pid": os.getpid()}


async def run_session(root, run, run_id, *, app, context, bindings, validate, shutdown_seconds=45,
                      startup_deadline=None):
    samples = []
    def diagnostic(phase, facts):
        samples.append(dict(phase=phase, facts=facts)); del samples[:-32]
        path = run / "bootstrap-diagnostic.json"
        previous = {}
        if path.is_file():
            try: previous = json.loads(path.read_text(encoding="utf-8"))
            except Exception: pass
        failed = previous.get("failed") is True
        path.write_text(json.dumps(dict(run_id=run_id, pid=os.getpid(), failed=failed,
            phase=previous["phase"] if failed else phase, samples=samples), sort_keys=True, allow_nan=False), encoding="utf-8")
    owned = OwnedStop(root, app, context, bindings, timeout=max(1, shutdown_seconds - 2), diagnostic=diagnostic)
    render = None
    current_task = asyncio.current_task()
    def on_shutdown(event):
        if not owned.started and current_task is not None and not current_task.done():
            current_task.cancel()
    subscription = None
    try:
        subscription = app.get_shutdown_event_stream().create_subscription_to_pop(on_shutdown, name="llmpda.xr.demo.bootstrap")
        phase = "runtime_identity"
        try:
            validate()
            phase = "stage_open"
            owned.stage = await open_owned_stage(root, context, bindings.opened)
            render = RenderReadiness(bindings, startup_deadline if startup_deadline is not None else time.monotonic() + 178,
                                    root=root, context=context, owned_stage=owned.stage, diagnostic=diagnostic)
            deadline = time.monotonic() + 1200
            last = 0
            failed = False
            while time.monotonic() < deadline:
                await app.next_update_async()
                if stop_requested(run, run_id):
                    if render is not None: await render.close()
                    await owned.stop()
                    return
                if time.monotonic() - last >= .25:
                    phase = "observations"
                    owned.capture()
                    facts = await observations(root, run_id, app=app, context=context, owned_stage=owned.stage,
                                               bindings=bindings, prior_failed=failed)
                    render.update(facts)
                    failed = facts["failed"]
                    publish(run, facts)
                    last = time.monotonic()
            raise BootstrapError("session_timeout")
        except asyncio.CancelledError:
            if render is not None: await render.close()
            if not owned.started:
                await owned.stop()
            raise
        except Exception as error:
            if render is not None: await render.close()
            report_failure(run, run_id, error.code if isinstance(error, BootstrapError) else phase)
            if owned.started:
                return
            deadline = time.monotonic() + 1200
            while time.monotonic() < deadline:
                await app.next_update_async()
                if stop_requested(run, run_id):
                    await owned.stop()
                    return
    except asyncio.CancelledError:
        pass
    except Exception as error:
        report_failure(run, run_id, error.code if isinstance(error, BootstrapError) else "cleanup")
    finally:
        if render is not None: await render.close()
        if subscription is not None:
            subscription.unsubscribe()


async def bootstrap():
    import omni.kit.app
    import omni.usd
    import carb.settings
    app, context = omni.kit.app.get_app(), omni.usd.get_context()
    root = Path(os.environ["LLMPDA_XR_DEMO_ROOT"])
    run = Path(os.environ["LLMPDA_XR_DEMO_RUN"])
    run_id = os.environ["LLMPDA_XR_DEMO_RUN_ID"]
    if not root.is_absolute() or not run.is_absolute() or len(run_id) != 32 or run.name != run_id:
        return
    def validate():
        spec = importlib.util.spec_from_file_location("_xr_demo_original_kit_identity", root / "tools/launch_kit1103.py")
        original = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(original)
        original.validate_live_runtime(app, carb.settings.get_settings(), original.load_provenance())
    await run_session(root, run, run_id, app=app, context=context, bindings=NativeBindings(), validate=validate,
                      shutdown_seconds=int(os.environ.get("LLMPDA_XR_DEMO_SHUTDOWN_SECONDS", "45")),
                      startup_deadline=float(os.environ["LLMPDA_XR_DEMO_STARTUP_DEADLINE"]))


if os.environ.get("LLMPDA_XR_DEMO_RUN"):
    _task = asyncio.ensure_future(bootstrap())
