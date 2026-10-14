"""Fixed approved-scene bootstrap; observes existing owners, never controls trials."""
import asyncio
import importlib.util
import json
import os
from pathlib import Path
import socket
import time


def publish(run, facts):
    temporary = run / "status.tmp"
    temporary.write_text(json.dumps(facts, sort_keys=True, allow_nan=False), encoding="utf-8")
    temporary.replace(run / "status.json")


def observations(root, run_id, *, app, context):
    from llm_pda_simulator.extension import get_existing_study_service
    from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
    from llmpda_xr_participant.extension import get_media_status, get_media_diagnostics
    import omni.timeline
    import omni.usd
    result = dict(run_id=run_id, pid=os.getpid(), observed_at=time.time(), stage_ready=False,
                  service_ready=False, gateway_ready=False, media_ready=False, connected=False,
                  failed=False, timeline_playing=bool(omni.timeline.get_timeline_interface().is_playing()), service_state="UNKNOWN")
    stage = context.get_stage() if context.get_stage_state() == omni.usd.StageState.OPENED else None
    if stage is not None:
        result["stage_ready"] = Path(stage.GetRootLayer().realPath).resolve() == (root / "scenes/highway_v4_physics.usda").resolve()
    service, service_stage = get_existing_study_service()
    if service is not None:
        status = service.status()
        result["service_state"] = status.state.value.upper()
        result["service_ready"] = bool(not status.closed and status.manager_attached and service_stage is stage and stage is not None)
    ownership = xr_audit_owner_status()
    owner = ownership.owner
    if owner is not None:
        server = owner.server
        result["gateway_ready"] = bool(ownership.disposition == "active" and not owner.closed and
            owner.host.service is service and owner.host.stage is stage and stage is not None and owner.subscription is not None and
            owner.sessions.protocol_version == 4 and server is not None and server.protocol_version == 4 and
            server.listener is not None and server.acceptor is not None and server.acceptor.is_alive() and not server.stop.is_set())
        with owner.sessions.lock:
            current = owner.sessions.current
            result["connected"] = bool(current is not None and owner.sessions.valid(current.generation))
    media, diagnostic = get_media_status(), get_media_diagnostics()
    manager = app.get_extension_manager()
    enabled = manager.get_enabled_extension_id("omni.kit.scene_view.xr")
    if enabled:
        metadata = manager.get_extension_dict(enabled)
        renderer_valid = bool(metadata and metadata.get("package/packageId") == "omni.kit.scene_view.xr-1.0.4+wx64.r.cp312" and
            Path(manager.get_extension_path(enabled)).resolve() == (root / "logs/xr-task7-warning-runtime-qa15/omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312").resolve())
        if not renderer_valid:
            result["failed"] = True
    else:
        renderer_valid = False
    if media is not None:
        result["failed"] = bool(media["failed"] or media["stopping"])
        admitted = bool(renderer_valid and media["profile_owned"] and not result["failed"] and diagnostic and diagnostic["scene_admitted"])
        # Listener readiness plus native ownership, not decoded media/headset proof.
        if admitted:
            try:
                with socket.create_connection(("127.0.0.1", 49100), timeout=.05):
                    result["media_ready"] = True
            except OSError:
                pass
    if ownership.disposition in {"quarantined", "orphaned", "unknown"}:
        result["failed"] = True
    return result


async def bootstrap():
    import omni.kit.app
    import omni.usd
    app = omni.kit.app.get_app(); context = omni.usd.get_context()
    root = Path(os.environ["LLMPDA_XR_DEMO_ROOT"])
    run = Path(os.environ["LLMPDA_XR_DEMO_RUN"])
    run_id = os.environ["LLMPDA_XR_DEMO_RUN_ID"]
    if not root.is_absolute() or not run.is_absolute() or len(run_id) != 32 or run.name != run_id:
        return
    shutdown_subscription = None
    current_task = asyncio.current_task()
    def on_shutdown(event):
        if current_task is not None and not current_task.done():
            current_task.cancel()
    try:
        shutdown_subscription = app.get_shutdown_event_stream().create_subscription_to_pop(on_shutdown, name="llmpda.xr.demo.bootstrap")
        import carb.settings
        spec = importlib.util.spec_from_file_location("_xr_demo_original_kit_identity", root / "tools/launch_kit1103.py")
        original = importlib.util.module_from_spec(spec); spec.loader.exec_module(original)
        original.validate_live_runtime(app, carb.settings.get_settings(), original.load_provenance())
        opened = await context.open_stage_async(str(root / "scenes/highway_v4_physics.usda"))
        if not opened:
            raise RuntimeError("scene unavailable")
        # Hard bound is independent of trial lifecycle and never renews credentials.
        deadline = time.monotonic() + 1200
        last = 0
        while time.monotonic() < deadline:
            await app.next_update_async()
            marker = run / "stop.json"
            if marker.exists():
                value = json.loads(marker.read_text(encoding="utf-8"))
                if value == {"run_id": run_id, "pid": os.getpid()}:
                    app.post_quit(0)
                    return
            if time.monotonic() - last >= .25:
                publish(run, observations(root, run_id, app=app, context=context))
                last = time.monotonic()
    except asyncio.CancelledError:
        pass
    except Exception:
        try:
            facts = dict(run_id=run_id, pid=os.getpid(), observed_at=time.time(), stage_ready=False,
                         service_ready=False, gateway_ready=False, media_ready=False, connected=False,
                         failed=True, timeline_playing=False, service_state="UNKNOWN")
            publish(run, facts)
            # Failure remains locally owned. The launcher can request graceful exit.
            deadline = time.monotonic() + 1200
            while time.monotonic() < deadline:
                await app.next_update_async()
                marker = run / "stop.json"
                if marker.exists() and json.loads(marker.read_text(encoding="utf-8")) == {"run_id": run_id, "pid": os.getpid()}:
                    app.post_quit(0); return
        except asyncio.CancelledError:
            pass
    finally:
        if shutdown_subscription is not None:
            shutdown_subscription.unsubscribe()


if os.environ.get("LLMPDA_XR_DEMO_RUN"):
    _task = asyncio.ensure_future(bootstrap())
