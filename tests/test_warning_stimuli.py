import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock
import wave
import zipfile

from _bootstrap import import_pure

ws = import_pure("warning_stimuli")


def pcm(path, frames=b"\x00\x00" * 1600, rate=16000):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(frames)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def message(mid="m1", state="approved", text="Synthetic test cue"):
    return {"id": mid, "text": text, "approval_state": state}


def delivery(did="d1", visual=True, tone=False, speech=False, state="approved", order=None, gap=0):
    return {
        "id": did, "approval_state": state,
        "visual_text": {"enabled": visual, "duration_s": 2.0},
        "tone": {"enabled": tone, "frequency_hz": 700.0, "duration_ms": 100, "intensity": 0.5},
        "speech": {"enabled": speech, "voice": "Synthetic Voice" if speech else None,
                   "engine": "Test Engine 1" if speech else None, "rate": 0, "volume": 50},
        "audio_order": order, "gap_ms": gap,
    }


def library(messages=None, deliveries=None, assets=None):
    return {"schema": ws.SCHEMA, "library_id": "fixture", "version": "1",
            "messages": messages if messages is not None else [message()],
            "deliveries": deliveries if deliveries is not None else [delivery()],
            "assets": assets if assets is not None else []}


def asset(root, did="d1", mid=None, components=None, order=None, gap=0, name="sound.wav"):
    path = root / "fixture" / "assets" / name
    sha = pcm(path)
    return {"delivery_id": did, "message_id": mid, "path": "assets/" + name,
            "sha256": sha, "sample_rate_hz": 16000, "channels": 1,
            "sample_width_bytes": 2, "frame_count": 1600, "duration_ms": 100,
            "components": components or ["tone"], "order": order, "gap_ms": gap}


def write(root, doc, *, indent=2):
    path = root / "fixture" / "library.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=True, indent=indent), encoding="utf-8")
    return ws._load_library_from_root("fixture", root)


def plan():
    return {"schema": ws.PLAN_SCHEMA, "condition_id": "test", "source": "manual",
            "created_utc": "test", "simulation_time_s": 1.0, "enabled": True,
            "message": {"enabled": True, "text": "old"},
            "modalities": {"visual_text": {"enabled": False}, "auditory_tone": {"enabled": False},
                           "tactile": {"enabled": False}},
            "provenance": {"decision_provider": "fixed", "correlation_id": "keep"}}


class WarningStimulusTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_empty_installed_template_and_safe_id(self):
        write(self.root, library(messages=[], deliveries=[]))
        snapshot = ws._load_library_from_root("fixture", self.root)
        self.assertEqual(snapshot.library_id, "fixture")
        for invalid in ("../fixture", "file:///x", "", "a/b", "é"):
            with self.assertRaises(ws.StimulusError):
                ws.load_warning_stimulus_library(invalid)

    def test_visual_resolution_preserves_base_and_is_immutable(self):
        snap = write(self.root, library())
        base = plan()
        resolved = ws.resolve_stimuli_to_plan(snap, base, "m1", "d1", "human", "rule", snap.digest)
        self.assertEqual(base, plan())
        self.assertEqual(resolved["message"]["text"], "Synthetic test cue")
        self.assertEqual(resolved["provenance"]["correlation_id"], "keep")
        self.assertEqual(resolved["provenance"]["message_source"], "human")
        self.assertEqual(resolved["provenance"]["delivery_source"], "rule")
        self.assertFalse(resolved["modalities"]["approved_audio"]["enabled"])
        self.assertEqual(set(resolved["modalities"]), {"visual_text", "auditory_tone", "tactile", "approved_audio"})
        with self.assertRaises(TypeError):
            snap.document["messages"][0]["text"] = "changed"
        resolved["message"]["text"] = "edited copy"
        self.assertEqual(snap.document["messages"][0]["text"], "Synthetic test cue")

    def test_digest_stable_order_and_changes_for_semantics_and_wav(self):
        a1 = asset(self.root, did="d1", mid=None)
        doc = library(messages=[message("m2"), message("m1")],
                      deliveries=[delivery("d2"), delivery("d1", tone=True)], assets=[a1])
        first = write(self.root, doc)
        doc["messages"].reverse()
        doc["deliveries"].reverse()
        reordered = {key: doc[key] for key in reversed(list(doc))}
        self.assertEqual(first.digest, write(self.root, reordered, indent=None).digest)
        doc["version"] = "2"
        self.assertNotEqual(first.digest, write(self.root, doc).digest)
        doc["version"] = "1"
        doc["messages"][0]["text"] = "Changed synthetic cue"
        self.assertNotEqual(first.digest, write(self.root, doc).digest)
        doc["messages"][0]["text"] = "Synthetic test cue"
        path = self.root / "fixture" / "assets" / "sound.wav"
        pcm(path, frames=b"\x01\x00" * 1600)
        with self.assertRaises(ws.StimulusError):
            write(self.root, doc)
        doc["assets"][0]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertNotEqual(first.digest, write(self.root, doc).digest)

    def test_audio_modes_and_provenance(self):
        modes = [
            ("tone", delivery(tone=True, visual=False), None, ["tone"]),
            ("speech", delivery(speech=True, visual=False), "m1", ["speech"]),
            ("visual_speech", delivery(speech=True), "m1", ["speech"]),
            ("tone_speech", delivery(tone=True, speech=True, visual=False,
                                      order="tone_then_speech", gap=100), "m1", ["tone", "speech"]),
            ("speech_tone", delivery(tone=True, speech=True, visual=False,
                                      order="speech_then_tone", gap=200), "m1", ["tone", "speech"]),
        ]
        for label, d, mid, components in modes:
            with self.subTest(label=label):
                with tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    a = asset(root, mid=mid, components=components,
                              order=d["audio_order"], gap=d["gap_ms"])
                    snap = write(root, library(deliveries=[d], assets=[a]))
                    out = ws.resolve_stimuli_to_plan(snap, plan(), "m1", "d1", "msg", "del", snap.digest)
                    self.assertFalse(out["modalities"]["auditory_tone"]["enabled"])
                    self.assertEqual(out["modalities"]["approved_audio"]["sha256"], a["sha256"])
                    self.assertEqual(out["provenance"]["intended_audio_components"], components)
                    self.assertEqual(out["provenance"]["selected_wav_sha256"], a["sha256"])

    def test_fail_closed_text_json_and_schema(self):
        bad_texts = ["", "  ", "\u0301", "\u200b", "x\n", "x\ud800", "x" * 501]
        for text in bad_texts:
            with self.subTest(text=repr(text)):
                with self.assertRaises(ws.StimulusError):
                    write(self.root, library(messages=[message(text=text)]))
        for change in ({"unknown": 1}, {"schema": "bad"}, {"messages": [message(), message()]}):
            doc = library()
            doc.update(change)
            with self.assertRaises(ws.StimulusError):
                write(self.root, doc)
        path = self.root / "fixture" / "library.json"
        for raw in ('{"schema":1,"schema":2}', '{"x":NaN}', '{"x":-0}', '{'):
            path.write_text(raw, encoding="utf-8")
            with self.assertRaises(ws.StimulusError):
                ws._load_library_from_root("fixture", self.root)

    def test_bad_delivery_and_selection_fail_closed(self):
        variants = []
        d = delivery(); d["visual_text"]["duration_s"] = float("nan"); variants.append(d)
        d = delivery(); d["tone"]["intensity"] = True; variants.append(d)
        d = delivery(); d["visual_text"]["duration_s"] = -0.0; variants.append(d)
        d = delivery(); d["tactile"] = {}; variants.append(d)
        d = delivery(visual=False); variants.append(d)
        d = delivery(tone=True, speech=True); variants.append(d)
        d = delivery(); d["approval_state"] = "maybe"; variants.append(d)
        for d in variants:
            with self.subTest(d=d):
                with self.assertRaises(ws.StimulusError):
                    write(self.root, library(deliveries=[d]))
        snap = write(self.root, library())
        base = plan()
        base["modalities"]["unexpected"] = {"enabled": True}
        resolved = ws.resolve_stimuli_to_plan(snap, base, "m1", "d1", "m", "d", snap.digest)
        self.assertNotIn("unexpected", resolved["modalities"])
        base["modalities"].pop("unexpected")
        disabled = plan()
        disabled["enabled"] = False
        with self.assertRaises(ws.StimulusError):
            ws.resolve_stimuli_to_plan(snap, disabled, "m1", "d1", "m", "d", snap.digest)
        for mid, did, digest in (("missing", "d1", snap.digest), ("m1", "missing", snap.digest),
                                 ("m1", "d1", "0" * 64)):
            with self.assertRaises(ws.StimulusError):
                ws.resolve_stimuli_to_plan(snap, base, mid, did, "m", "d", digest)
        self.assertEqual(base, plan())
        draft = write(self.root, library(messages=[message(state="draft")]))
        with self.assertRaises(ws.StimulusError):
            ws.resolve_stimuli_to_plan(draft, base, "m1", "d1", "m", "d", draft.digest)
        draft_delivery = write(self.root, library(deliveries=[delivery(state="draft")]))
        with self.assertRaises(ws.StimulusError):
            ws.resolve_stimuli_to_plan(draft_delivery, base, "m1", "d1", "m", "d", draft_delivery.digest)

    def test_retained_snapshot_survives_manifest_edit_but_detects_asset_change(self):
        a = asset(self.root)
        doc = library(deliveries=[delivery(tone=True)], assets=[a])
        snap = write(self.root, doc)
        doc["messages"][0]["text"] = "New file text"
        write(self.root, doc)
        old = ws.resolve_stimuli_to_plan(snap, plan(), "m1", "d1", "m", "d", snap.digest)
        self.assertEqual(old["message"]["text"], "Synthetic test cue")
        wav = self.root / "fixture" / "assets" / "sound.wav"
        pcm(wav, frames=b"\x01\x00" * 1600)
        with self.assertRaises(ws.StimulusError):
            ws.resolve_stimuli_to_plan(snap, plan(), "m1", "d1", "m", "d", snap.digest)

    def test_missing_tampered_wrong_format_escaped_asset(self):
        a = asset(self.root)
        doc = library(deliveries=[delivery(tone=True)], assets=[a])
        write(self.root, doc)
        wav = self.root / "fixture" / "assets" / "sound.wav"
        wav.write_bytes(b"bad")
        with self.assertRaises(ws.StimulusError):
            write(self.root, doc)
        wav.unlink()
        with self.assertRaises(ws.StimulusError):
            write(self.root, doc)
        pcm(wav, rate=8000)
        doc["assets"][0]["sha256"] = hashlib.sha256(wav.read_bytes()).hexdigest()
        with self.assertRaises(ws.StimulusError):
            write(self.root, doc)
        doc["assets"][0]["path"] = "assets/../escape.wav"
        with self.assertRaises(ws.StimulusError):
            write(self.root, doc)

    def test_asset_boolean_numeric_and_overlong_wav_fail(self):
        a = asset(self.root)
        doc = library(deliveries=[delivery(tone=True)], assets=[a])
        doc["assets"][0]["channels"] = True
        with self.assertRaises(ws.StimulusError):
            write(self.root, doc)
        doc["assets"][0]["channels"] = 1
        wav = self.root / "fixture" / "assets" / "sound.wav"
        pcm(wav, frames=b"\x00\x00" * (16000 * 31))
        doc["assets"][0]["sha256"] = hashlib.sha256(wav.read_bytes()).hexdigest()
        with self.assertRaises(ws.StimulusError):
            write(self.root, doc)

    def test_offline_composite_exact_order_and_hash(self):
        module_path = Path(__file__).resolve().parents[1] / "tools" / "author_warning_audio.py"
        spec = importlib.util.spec_from_file_location("author_warning_audio", module_path)
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        tone = self.root / "tone.wav"
        speech = self.root / "speech.wav"
        tool.tone(tone, 700, 100, .5, 16000)
        pcm(speech, frames=b"\x01\x00" * 1600)
        for order in ("tone_then_speech", "speech_then_tone"):
            out = self.root / (order + ".wav")
            tool.composite(out, tone, speech, order, 50)
            with wave.open(str(out), "rb") as wav:
                frames = wav.readframes(wav.getnframes())
            with wave.open(str(tone), "rb") as wav:
                tone_frames = wav.readframes(wav.getnframes())
            with wave.open(str(speech), "rb") as wav:
                speech_frames = wav.readframes(wav.getnframes())
            expected = (tone_frames + bytes(1600) + speech_frames if order == "tone_then_speech" else
                        speech_frames + bytes(1600) + tone_frames)
            self.assertEqual(frames, expected)
            self.assertEqual(len(hashlib.sha256(out.read_bytes()).hexdigest()), 64)

    @unittest.skipUnless(os.name == "nt", "Windows System.Speech is required")
    def test_offline_speech_probe_is_pcm_and_not_approved(self):
        voice_query = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Add-Type -AssemblyName System.Speech; $s=[System.Speech.Synthesis.SpeechSynthesizer]::new(); try {$s.GetInstalledVoices() | Select-Object -First 1 | ForEach-Object {$_.VoiceInfo.Name}} finally {$s.Dispose()}"],
            capture_output=True, text=True, check=True)
        voice = voice_query.stdout.strip()
        if not voice:
            self.skipTest("No installed Windows speech voice")
        wav = self.root / "fixture" / "assets" / "speech.wav"
        wav.parent.mkdir(parents=True)
        script = Path(__file__).resolve().parents[1] / "tools" / "author_warning_speech.ps1"
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), "-Text", "Synthetic test probe",
             "-Voice", voice, "-Rate", "0", "-Volume", "50", "-Output", str(wav)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("voice=" + voice, result.stdout)
        sha = hashlib.sha256(wav.read_bytes()).hexdigest()
        metadata = ws.verify_packaged_audio(str(wav), sha, package_root=self.root)
        self.assertEqual(metadata["sample_rate_hz"], 16000)
        self.assertEqual(metadata["channels"], 1)
        self.assertEqual(metadata["sample_width_bytes"], 2)
        self.assertFalse((self.root / "fixture" / "library.json").exists())

    def test_packaging_is_reproducible_and_contains_template(self):
        module_path = Path(__file__).resolve().parents[1] / "tools" / "build_extension.py"
        spec = importlib.util.spec_from_file_location("build_extension_stimulus_test", module_path)
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        builder.validate_stimulus_libraries(builder.EXTENSION_SOURCE)
        first, second = self.root / "one.zip", self.root / "two.zip"
        builder.write_deterministic_zip(builder.EXTENSION_SOURCE, first)
        builder.write_deterministic_zip(builder.EXTENSION_SOURCE, second)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        with zipfile.ZipFile(first) as archive:
            name = "stimuli/template/library.json"
            self.assertEqual(archive.read(name), (builder.EXTENSION_SOURCE / name).read_bytes())

    def test_hmi_approved_audio_result_and_stop(self):
        omni = types.ModuleType("omni")
        ui = types.ModuleType("omni.ui")
        omni.ui = ui
        with mock.patch.dict(sys.modules, {"omni": omni, "omni.ui": ui}):
            hmi = import_pure("hmi")
        manager = hmi.HMIManager.__new__(hmi.HMIManager)
        manager.visual = mock.Mock()
        manager.visual.present.return_value = True
        manager.audio = hmi.AuditoryToneModality.__new__(hmi.AuditoryToneModality)
        manager.audio.last_error = None
        manager.tactile = mock.Mock()
        manager.history = []
        manager.last_warning = None
        fake_winsound = types.SimpleNamespace(SND_FILENAME=1, SND_ASYNC=2, SND_NODEFAULT=4,
                                               PlaySound=mock.Mock())
        resolved = plan()
        resolved["enabled"] = True
        resolved["modalities"]["visual_text"] = {"enabled": True, "duration_s": 2}
        resolved["modalities"]["approved_audio"] = {
            "enabled": True, "path": "C:/package/stimuli/fixture/assets/sound.wav",
            "sha256": "a" * 64, "components": ["speech"]}
        with mock.patch.dict(sys.modules, {"winsound": fake_winsound}), \
             mock.patch.object(hmi, "verify_packaged_audio", return_value={}):
            result = manager.present_warning_plan(resolved)
            self.assertTrue(result["presented"])
            self.assertTrue(result["message_text_rendered"])
            self.assertTrue(result["approved_audio_playback_call_succeeded"])
            self.assertEqual(result["selected_audio_sha256"], "a" * 64)
            fake_winsound.PlaySound.assert_called_with(
                resolved["modalities"]["approved_audio"]["path"], 7)
            manager.clear_active_outputs()
            fake_winsound.PlaySound.assert_called_with(None, 0)
            manager.reset()
            fake_winsound.PlaySound.assert_called_with(None, 0)
            manager.shutdown()
            fake_winsound.PlaySound.assert_called_with(None, 0)
            fake_winsound.PlaySound.side_effect = RuntimeError("device unavailable")
            failed = manager.present_warning_plan(resolved)
            self.assertFalse(failed["presented"])
            self.assertFalse(failed["approved_audio_playback_call_succeeded"])
            self.assertEqual(failed["audio_failure_category"], "playback_call_failed")
            with mock.patch.object(hmi, "verify_packaged_audio", side_effect=ws.StimulusError("digest mismatch")):
                rejected = manager.present_warning_plan(resolved)
            self.assertEqual(rejected["audio_failure_category"], "asset_verification_failed")
            fake_winsound.PlaySound.reset_mock()
            resolved["modalities"]["auditory_tone"] = {"enabled": True}
            conflict = manager.present_warning_plan(resolved)
            self.assertEqual(conflict["audio_failure_category"], "conflicting_audio_channels")
            fake_winsound.PlaySound.assert_not_called()
            resolved["modalities"]["auditory_tone"] = {"enabled": False}
            manager.visual.present.return_value = False
            no_visual = manager.present_warning_plan(resolved)
            self.assertFalse(no_visual["message_text_rendered"])

    def test_legacy_visual_tone_still_uses_generated_tone_path(self):
        omni = types.ModuleType("omni")
        ui = types.ModuleType("omni.ui")
        omni.ui = ui
        with mock.patch.dict(sys.modules, {"omni": omni, "omni.ui": ui}):
            hmi = import_pure("hmi")
        manager = hmi.HMIManager.__new__(hmi.HMIManager)
        manager.visual = mock.Mock()
        manager.visual.present.return_value = True
        manager.audio = mock.Mock()
        manager.audio.present.return_value = True
        manager.tactile = mock.Mock()
        manager.history = []
        manager.last_warning = None
        legacy = plan()
        legacy["modalities"]["visual_text"] = {"enabled": True, "duration_s": 3}
        legacy["modalities"]["auditory_tone"] = {
            "enabled": True, "frequency_hz": 700, "duration_ms": 100, "intensity": .5}
        result = manager.present_warning_plan(legacy)
        self.assertTrue(result["presented"])
        self.assertTrue(result["message_text_rendered"])
        self.assertIsNone(result["approved_audio_playback_call_succeeded"])
        manager.audio.present.assert_called_once_with(700.0, 100, .5)
        manager.audio.present_approved.assert_not_called()


if __name__ == "__main__":
    unittest.main()
