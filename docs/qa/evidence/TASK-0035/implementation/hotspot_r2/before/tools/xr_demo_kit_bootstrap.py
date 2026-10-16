"""Approved-scene observations and owned resource discard; no trial authority."""
import asyncio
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
        from llmpda_xr_participant.extension import get_media_status, get_media_diagnostics
        from omni.kit.xr.core import XRCore
        import omni.timeline
        import omni.usd
        self.service = get_existing_study_service
        self.ownership = xr_audit_owner_status
        self.media = get_media_status
        self.diagnostic = get_media_diagnostics
        self.native_active = XRCore.get_singleton().is_xr_enabled
        self.playing = omni.timeline.get_timeline_interface().is_playing
        self.opened = omni.usd.StageState.OPENED


def publish(run, facts):
    temporary = run / "status.tmp"
    temporary.write_text(json.dumps(facts, sort_keys=True, allow_nan=False), encoding="utf-8")
    temporary.replace(run / "status.json")


def empty_facts(run_id, *, failed=False):
    return dict(run_id=run_id, pid=os.getpid(), observed_at=time.time(), stage_ready=False,
                service_ready=False, gateway_ready=False, media_ready=False, connected=False,
                failed=failed, timeline_playing=False, service_state="UNKNOWN")


def report_failure(run, run_id, code):
    # Fixed codes only: no native exceptions, grants or owner objects.
    publish(run, empty_facts(run_id, failed=True))
    (run / "bootstrap-diagnostic.json").write_text(json.dumps(dict(
        run_id=run_id, pid=os.getpid(), failed=True, phase=code), sort_keys=True), encoding="utf-8")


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
    def __init__(self, root, app, context, bindings, *, timeout=40, clock=time.monotonic):
        self.root, self.app, self.context, self.bindings = root, app, context, bindings
        self.stage = None
        self.gateway = None
        self.media_seen = False
        self.started = False
        self.timeout, self.clock = timeout, clock

    def capture(self):
        ownership = self.bindings.ownership()
        if ownership.disposition in {"quarantined", "orphaned", "unknown"}:
            raise BootstrapError("drain")
        owner = ownership.owner
        if owner is not None:
            if ownership.disposition != "active" or (self.gateway is not None and self.gateway is not owner):
                raise BootstrapError("drain")
            if owner.host.stage is not None and owner.host.stage is not self.stage:
                raise BootstrapError("foreign_stage")
            self.gateway = owner
        media, diagnostic = self.bindings.media(), self.bindings.diagnostic()
        _, failed = media_health(media, diagnostic)
        if failed:
            raise BootstrapError("drain")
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
            raise BootstrapError("drain")
        if ownership.owner is not None and ownership.owner is not self.gateway:
            raise BootstrapError("drain")
        media, diagnostic = self.bindings.media(), self.bindings.diagnostic()
        _, failed = media_health(media, diagnostic)
        if failed:
            raise BootstrapError("drain")
        gateway_clean = self.gateway is None
        if self.gateway is not None:
            server, journal = self.gateway.server, self.gateway.journal
            if server is None or journal is None:
                raise BootstrapError("drain")
            state = journal.status()
            if state["failed"]:
                raise BootstrapError("drain")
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
        began = self.clock()
        deadline = began + self.timeout
        def remaining(limit):
            value = min(limit, deadline - self.clock())
            if value <= 0:
                raise BootstrapError("cleanup_timeout")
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
        drain_deadline = min(began + 35, deadline - min(6, self.timeout / 2))
        while not self.drained(manager):
            drain_remaining = min(drain_deadline - self.clock(), remaining(35))
            if drain_remaining <= 0:
                raise BootstrapError("drain_timeout")
            await asyncio.wait_for(self.app.next_update_async(), drain_remaining)
        self.guard_stage()
        if self.context.get_stage() is not None:
            result = await asyncio.wait_for(self.context.close_stage_async(), remaining(5))
            if not successful_stage_result(result) or self.context.get_stage() is not None:
                raise BootstrapError("stage_close")
        for _ in range(3):
            await asyncio.wait_for(self.app.next_update_async(), remaining(2))
        if self.context.get_stage() is not None:
            raise BootstrapError("foreign_stage")
        remaining(1)
        self.app.post_quit(0)


def stop_requested(run, run_id):
    marker = run / "stop.json"
    return marker.exists() and json.loads(marker.read_text(encoding="utf-8")) == {"run_id": run_id, "pid": os.getpid()}


async def run_session(root, run, run_id, *, app, context, bindings, validate, shutdown_seconds=45):
    owned = OwnedStop(root, app, context, bindings, timeout=max(1, shutdown_seconds - 2))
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
            deadline = time.monotonic() + 1200
            last = 0
            failed = False
            while time.monotonic() < deadline:
                await app.next_update_async()
                if stop_requested(run, run_id):
                    await owned.stop()
                    return
                if time.monotonic() - last >= .25:
                    phase = "observations"
                    owned.capture()
                    facts = await observations(root, run_id, app=app, context=context, owned_stage=owned.stage,
                                               bindings=bindings, prior_failed=failed)
                    failed = facts["failed"]
                    publish(run, facts)
                    last = time.monotonic()
            raise BootstrapError("session_timeout")
        except asyncio.CancelledError:
            if not owned.started:
                await owned.stop()
            raise
        except Exception as error:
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
                      shutdown_seconds=int(os.environ.get("LLMPDA_XR_DEMO_SHUTDOWN_SECONDS", "45")))


if os.environ.get("LLMPDA_XR_DEMO_RUN"):
    _task = asyncio.ensure_future(bootstrap())
