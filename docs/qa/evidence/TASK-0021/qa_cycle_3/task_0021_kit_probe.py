"""QA-only explicit warning-library runtime probe using an isolated synthetic ZIP."""
from __future__ import annotations

import asyncio
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import traceback
import wave
import zipfile

import carb
import carb.settings
import omni.kit.app
import omni.usd


def now():
    return datetime.now(timezone.utc).isoformat()


def record(evidence, name, condition, expected, observed):
    evidence["checks"].append({"name": name, "status": "PASS" if condition else "FAIL",
                               "expected": expected, "observed": observed, "utc": now()})
    if not condition:
        raise AssertionError(f"{name}: expected {expected!r}; observed {observed!r}")


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def base_plan():
    return {"schema": "llm_pda_warning_plan_v1", "condition_id": "qa_synthetic",
            "source": "qa_explicit_api", "created_utc": now(), "simulation_time_s": 1.0,
            "enabled": True, "message": {"enabled": True, "text": "base"},
            "modalities": {"visual_text": {"enabled": False}, "auditory_tone": {"enabled": False},
                           "tactile": {"enabled": False}},
            "provenance": {"decision_provider": "fixed", "correlation_id": "qa_keep"}}


async def run():
    settings = carb.settings.get_settings()
    run_id = settings.get_as_string("/llmPdaTask21/runId")
    evidence_path = Path(settings.get_as_string("/llmPdaTask21/evidencePath"))
    package_root = Path(settings.get_as_string("/llmPdaTask21/packageRoot")).resolve()
    zip_path = Path(settings.get_as_string("/llmPdaTask21/zipPath")).resolve()
    scene_path = Path(settings.get_as_string("/llmPdaTask21/scenePath")).resolve()
    evidence = {"schema": "llm_pda_task_0021_kit_probe_v1", "run_id": run_id,
                "started_utc": now(), "status": "RUNNING", "checks": [],
                "synthetic_fixture_only": True, "scene": str(scene_path),
                "package_root": str(package_root), "zip": str(zip_path)}
    app = omni.kit.app.get_app()
    context = omni.usd.get_context()
    manager = None
    logger = None
    logs = None
    prior_log_root = None
    exit_code = 1
    carb.log_info(f"LLM_PDA_TASK0021 RUN_START run_id={run_id}")
    try:
        opened = await context.open_stage_async(str(scene_path))
        if isinstance(opened, tuple):
            opened = opened[0]
        for _ in range(3):
            await app.next_update_async()
        stage = context.get_stage()
        record(evidence, "scene_loaded", bool(opened) and stage is not None,
               "saved scene loaded", {"opened": opened, "stage": bool(stage)})

        from llm_pda_simulator import warning_stimuli as ws
        from llm_pda_simulator.hmi import HMIManager
        from llm_pda_simulator import experiment_logger as logs
        record(evidence, "isolated_package_selected",
               Path(ws.__file__).resolve().is_relative_to(package_root),
               "module from isolated ZIP extraction", str(Path(ws.__file__).resolve()))
        with zipfile.ZipFile(zip_path) as zf:
            for source in (package_root / "stimuli" / "qa_fixture").rglob("*"):
                if source.is_file():
                    record(evidence, "zip_byte_identity_" + source.name,
                           zf.read(source.relative_to(package_root).as_posix()) == source.read_bytes(),
                           "packaged byte identity", source.name)
        snapshot = ws.load_warning_stimulus_library("qa_fixture")
        record(evidence, "library_snapshot", snapshot.version == "QA-only-1" and len(snapshot.document["deliveries"]) == 4,
               "QA-only loaded snapshot with four deliveries", {"version": snapshot.version,
                                                              "digest": snapshot.digest})
        manager = HMIManager()
        prior_log_root = logs.EXPERIMENT_DIR
        logs.EXPERIMENT_DIR = evidence_path.parent / "trial_data"
        logger = logs.ExperimentLogger()
        scenario = {"scenario_name": "qa_explicit_library", "events": []}
        condition = {"schema": "llm_pda_condition_v1", "condition_id": "qa_synthetic",
                     "warning": {"enabled": True}, "factor_tags": {}}
        contexts = []
        for index, mode in enumerate(("visual", "tone", "speech", "composite"), 1):
            original = base_plan()
            original_copy = copy.deepcopy(original)
            plan = ws.resolve_stimuli_to_plan(snapshot, original, "qa_message", mode,
                                              "qa_message_caller", "qa_delivery_caller", snapshot.digest)
            audio = plan["modalities"]["approved_audio"]
            record(evidence, mode + "_pure_resolution",
                   original == original_copy and plan["provenance"]["correlation_id"] == "qa_keep"
                   and plan["provenance"]["message_source"] == "qa_message_caller"
                   and plan["provenance"]["delivery_source"] == "qa_delivery_caller"
                   and plan["provenance"]["stimulus_library_digest"] == snapshot.digest,
                   "base unchanged; IDs and independent sources preserved", plan["provenance"])
            logger.start_trial({"participant_id": "QA_SYNTHETIC", "session_id": run_id,
                                "condition_id": "qa_synthetic", "trial_number": index},
                               scenario, condition, str(scene_path))
            actual = manager.present_warning_plan(plan, float(index))
            logger.record_warning_plan(float(index), plan, actual)
            result = logger.finalize("COMPLETE", "qa_explicit_probe", float(index) + 0.1)
            payload = json.loads(result["events_path"].read_text(encoding="utf-8"))
            event = next(item for item in payload["events"] if item["event_type"] == "warning_plan")
            saved = event["details"]
            record(evidence, mode + "_log_exact_plan_and_result",
                   saved["warning_plan"] == plan and saved["hmi_execution"] == actual,
                   "exact resolved plan and actual HMI result logged", str(result["events_path"]))
            expected_visual = mode == "visual"
            expected_audio = mode != "visual"
            record(evidence, mode + "_hmi_status",
                   actual["message_text_rendered"] == expected_visual
                   and bool(manager.visual.window.visible) == expected_visual
                   and actual["approved_audio_playback_call_succeeded"] == (True if expected_audio else None)
                   and actual["audio_failure_category"] is None
                   and audio["enabled"] == expected_audio,
                   "exact visual status and audio call outcome", {"actual": actual,
                                                                "visual_visible": bool(manager.visual.window.visible)})
            if expected_audio:
                record(evidence, mode + "_wav_identity",
                       actual["selected_audio_sha256"] == audio["sha256"]
                       and hashlib.sha256(Path(audio["path"]).read_bytes()).hexdigest() == audio["sha256"],
                       "selected packaged waveform hash", audio["sha256"])
            contexts.append(str(result["events_path"]))
            manager.reset()
            record(evidence, mode + "_reset_clears_visual", not manager.visual.window.visible,
                   "visual hidden after reset", bool(manager.visual.window.visible))
            await app.next_update_async()
        record(evidence, "unique_nonoverwriting_logs", len(contexts) == len(set(contexts)),
               "one unique log per explicit plan", contexts)
        import winsound
        real_play_sound = winsound.PlaySound
        calls = []
        def observed_play_sound(sound, flags):
            calls.append({"sound": sound, "flags": flags, "utc": now()})
            return real_play_sound(sound, flags)
        winsound.PlaySound = observed_play_sound
        try:
            for cycle in range(3):
                plan = ws.resolve_stimuli_to_plan(snapshot, base_plan(), "qa_message", "speech",
                                                  "qa_message_caller", "qa_delivery_caller", snapshot.digest)
                result = manager.present_warning_plan(plan, 10.0 + cycle)
                start_count = len(calls)
                manager.clear_active_outputs()  # abort
                manager.reset()  # deterministic trial reset
                manager.shutdown()  # disable/re-enable boundary
                stopped = sum(call["sound"] is None for call in calls[start_count:])
                record(evidence, f"cycle_{cycle + 1}_abort_reset_disable",
                       result["approved_audio_playback_call_succeeded"] is True
                       and stopped >= 3 and manager.status()["history_count"] == 0,
                       "speech call accepted; abort/reset/disable each stop active sound; history cleared",
                       {"stops": stopped, "history": manager.status()["history_count"]})
                manager = HMIManager()
            record(evidence, "no_stale_replay_after_three_cycles",
                   len(calls) == 12, "3 playback calls and 9 stop calls", calls)
        finally:
            winsound.PlaySound = real_play_sound

        plan = ws.resolve_stimuli_to_plan(snapshot, base_plan(), "qa_message", "speech",
                                          "qa_message_caller", "qa_delivery_caller", snapshot.digest)
        audio_path = Path(plan["modalities"]["approved_audio"]["path"])
        original_bytes = audio_path.read_bytes()
        try:
            audio_path.write_bytes(original_bytes[:-1] + bytes([original_bytes[-1] ^ 1]))
            rejected = False
            try:
                ws.resolve_stimuli_to_plan(snapshot, base_plan(), "qa_message", "speech",
                                           "qa_message_caller", "qa_delivery_caller", snapshot.digest)
            except ws.StimulusError:
                rejected = True
            failed = manager.present_warning_plan(plan, 20.0)
            record(evidence, "tampered_waveform_fail_closed",
                   rejected and failed["approved_audio_playback_call_succeeded"] is False
                   and failed["audio_failure_category"] == "asset_verification_failed"
                   and failed["presented"] is False,
                   "resolver rejects altered WAV and HMI logs incomplete delivery without fallback",
                   {"resolver_rejected": rejected, "hmi": failed})
        finally:
            audio_path.write_bytes(original_bytes)
            record(evidence, "qa_fixture_restored",
                   hashlib.sha256(audio_path.read_bytes()).hexdigest() == plan["modalities"]["approved_audio"]["sha256"],
                   "synthetic fixture restored byte-identically", str(audio_path))
        manager.reset()
        # Tier 4: verify the approved composite is one frozen waveform with an
        # exact sample-level order/gap, rather than two overlapping async calls.
        assets = package_root / "stimuli" / "qa_fixture" / "assets"
        def frames(name):
            with wave.open(str(assets / name), "rb") as wav:
                return wav.getframerate(), wav.readframes(wav.getnframes())
        tone_rate, tone_frames = frames("tone.wav")
        speech_rate, speech_frames = frames("speech.wav")
        composite_rate, composite_frames = frames("composite.wav")
        expected_composite = tone_frames + bytes(2 * round(tone_rate * 0.1)) + speech_frames
        record(evidence, "composite_exact_pcm_order_gap",
               tone_rate == speech_rate == composite_rate == 16000
               and composite_frames == expected_composite,
               "one PCM WAV: tone, 100 ms silence, then synthetic speech",
               {"rate": composite_rate, "tone_bytes": len(tone_frames),
                "gap_bytes": 3200, "speech_bytes": len(speech_frames),
                "composite_bytes": len(composite_frames)})

        before_history = manager.status()["history_count"]
        invalid_results = []
        for mid, did, digest in (("unknown", "visual", snapshot.digest),
                                 ("qa_message", "unknown", snapshot.digest),
                                 ("qa_message", "visual", "0" * 64)):
            trial_base = base_plan()
            saved_base = copy.deepcopy(trial_base)
            try:
                ws.resolve_stimuli_to_plan(snapshot, trial_base, mid, did, "msg", "delivery", digest)
                invalid_results.append(False)
            except ws.StimulusError:
                invalid_results.append(trial_base == saved_base)
        record(evidence, "unknown_or_stale_selection_no_hmi_mutation",
               all(invalid_results) and manager.status()["history_count"] == before_history,
               "unknown message/delivery and stale digest fail before HMI without base mutation",
               {"rejections": invalid_results, "history": manager.status()["history_count"]})

        scratch_root = evidence_path.parent / "modified_library"
        scratch = scratch_root / "qa_fixture"
        shutil.copytree(package_root / "stimuli" / "qa_fixture", scratch)
        scratch_doc_path = scratch / "library.json"
        scratch_doc = json.loads(scratch_doc_path.read_text(encoding="utf-8"))
        scratch_doc["messages"][0]["approval_state"] = "draft"
        scratch_doc_path.write_text(json.dumps(scratch_doc, indent=2), encoding="utf-8")
        draft = ws._load_library_from_root("qa_fixture", scratch_root)
        draft_rejected = False
        try:
            ws.resolve_stimuli_to_plan(draft, base_plan(), "qa_message", "visual", "msg", "delivery", draft.digest)
        except ws.StimulusError:
            draft_rejected = True
        record(evidence, "unapproved_selection_rejected",
               draft_rejected and snapshot.document["messages"][0]["approval_state"] == "approved",
               "draft message rejected; original snapshot remains approved and immutable",
               {"draft_digest": draft.digest, "original_digest": snapshot.digest})
        scratch_doc["messages"][0]["approval_state"] = "approved"
        scratch_doc["messages"][0]["text"] = "Changed synthetic QA cue."
        scratch_doc_path.write_text(json.dumps(scratch_doc, indent=2), encoding="utf-8")
        changed = ws._load_library_from_root("qa_fixture", scratch_root)
        old = ws.resolve_stimuli_to_plan(snapshot, base_plan(), "qa_message", "visual", "msg", "delivery", snapshot.digest)
        new = ws.resolve_stimuli_to_plan(changed, base_plan(), "qa_message", "visual", "msg", "delivery", changed.digest)
        record(evidence, "same_version_new_digest_retained_snapshot",
               changed.version == snapshot.version and changed.digest != snapshot.digest
               and old["message"]["text"] == "Synthetic warning test cue."
               and new["message"]["text"] == "Changed synthetic QA cue.",
               "same version change yields new digest; retained snapshot does not hot reload",
               {"old_digest": snapshot.digest, "new_digest": changed.digest})

        speech_plan = ws.resolve_stimuli_to_plan(snapshot, base_plan(), "qa_message", "speech",
                                                  "msg", "delivery", snapshot.digest)
        speech_path = Path(speech_plan["modalities"]["approved_audio"]["path"])
        missing_path = speech_path.with_suffix(".temporarily_missing")
        speech_path.rename(missing_path)
        try:
            missing_rejected = False
            try:
                ws.resolve_stimuli_to_plan(snapshot, base_plan(), "qa_message", "speech",
                                           "msg", "delivery", snapshot.digest)
            except ws.StimulusError:
                missing_rejected = True
            missing_result = manager.present_warning_plan(speech_plan, 30.0)
            record(evidence, "missing_waveform_incomplete_no_fallback",
                   missing_rejected and missing_result["presented"] is False
                   and missing_result["audio_failure_category"] == "asset_verification_failed"
                   and missing_result["approved_audio_playback_call_succeeded"] is False,
                   "no substitute tone/speech for missing approved WAV",
                   {"resolver_rejected": missing_rejected, "hmi": missing_result})
        finally:
            missing_path.rename(speech_path)
        manager.reset()

        real_play_sound = winsound.PlaySound
        playback_calls = []
        def unavailable(sound, flags):
            playback_calls.append({"sound": sound, "flags": flags})
            if sound is not None:
                raise RuntimeError("QA simulated unavailable audio output")
            return real_play_sound(sound, flags)
        winsound.PlaySound = unavailable
        try:
            failed_output = manager.present_warning_plan(speech_plan, 31.0)
            logger.start_trial({"participant_id": "QA_SYNTHETIC", "session_id": run_id,
                                "condition_id": "qa_synthetic", "trial_number": 99},
                               scenario, condition, str(scene_path))
            logger.record_warning_plan(31.0, speech_plan, failed_output)
            logged = logger.finalize("ABORTED", "qa_unavailable_audio", 31.1)
            payload = json.loads(logged["events_path"].read_text(encoding="utf-8"))
            event = next(x for x in payload["events"] if x["event_type"] == "warning_plan")
            saved_failure = event["details"]["hmi_execution"]
            record(evidence, "unavailable_audio_truthtful_logged_failure",
                   failed_output["presented"] is False
                   and failed_output["approved_audio_playback_call_succeeded"] is False
                   and failed_output["audio_failure_category"] == "playback_call_failed"
                   and manager.audio.last_error == "QA simulated unavailable audio output"
                   and saved_failure == failed_output
                   and len([x for x in playback_calls if x["sound"] is not None]) == 1,
                   "one failed file playback call; incomplete delivery logged, no substitute",
                   {"hmi": failed_output, "events_path": str(logged["events_path"]),
                    "playback_calls": playback_calls})
        finally:
            winsound.PlaySound = real_play_sound
            manager.reset()

        evidence["audio_limitation"] = "Async PlaySound call acceptance was observed; audibility, exact spoken pronunciation, onset, duration, and acoustic level were not independently measured."
        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_TASK0021 PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        if logger is not None and logger.active:
            try:
                logger.finalize("ABORTED", "qa_exception", 0.0)
            except Exception:
                pass
        if prior_log_root is not None and logs is not None:
            logs.EXPERIMENT_DIR = prior_log_root
        if manager is not None:
            manager.shutdown()
        try:
            if context.get_stage() is not None:
                await context.close_stage_async()
        except Exception:
            pass
        evidence["finished_utc"] = now()
        save(evidence_path, evidence)
        carb.log_info(f"LLM_PDA_TASK0021 RUN_END run_id={run_id} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


asyncio.ensure_future(run())
