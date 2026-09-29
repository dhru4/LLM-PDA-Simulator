"""Strict, standalone warning-stimulus library and WarningPlan resolver.

No study entries are bundled. A caller explicitly loads an installed library,
retains its immutable snapshot, and supplies both selections and their sources.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata
from types import MappingProxyType
import wave


SCHEMA = "llm_pda_warning_stimulus_library_v1"
PLAN_SCHEMA = "llm_pda_warning_plan_v1"
ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}\Z")
SHA_RE = re.compile(r"[0-9a-f]{64}\Z")
MAX_TEXT_CHARS = 500
MAX_WAV_BYTES = 3_000_000
MAX_AUDIO_MS = 30_000
PACKAGE_STIMULI_ROOT = Path(__file__).resolve().parents[1] / "stimuli"


class StimulusError(ValueError):
    """A library, selection, or packaged waveform failed closed."""


def _keys(value, required, optional=()):
    if not isinstance(value, dict) or set(value) != set(required) | (set(value) & set(optional)):
        raise StimulusError("Invalid or unknown object keys")
    if not set(required) <= set(value):
        raise StimulusError("Missing required object key")


def _id(value):
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise StimulusError("Invalid stimulus ID")
    return value


def _text(value, *, max_chars=MAX_TEXT_CHARS):
    if not isinstance(value, str) or not value.strip() or len(value) > max_chars:
        raise StimulusError("Invalid or empty stimulus text")
    for char in value:
        if unicodedata.category(char) in {"Cc", "Cs", "Cf"}:
            raise StimulusError("Control or malformed Unicode in stimulus text")
    if not any(unicodedata.category(char)[0] in {"L", "N", "P", "S"} for char in value):
        raise StimulusError("Visually empty stimulus text")
    return value


def _number(value, low, high, *, integer=False):
    if isinstance(value, bool) or not isinstance(value, int if integer else (int, float)):
        raise StimulusError("Invalid numeric type")
    if not integer and (not math.isfinite(value) or (value == 0 and math.copysign(1, value) < 0)):
        raise StimulusError("Non-finite or negative-zero number")
    if not low <= value <= high:
        raise StimulusError("Number outside executable range")
    return value


def _bool(value):
    if type(value) is not bool:
        raise StimulusError("Expected boolean")
    return value


def _approval(value):
    if value not in ("draft", "approved") or type(value) is not str:
        raise StimulusError("Invalid approval state")
    return value


def _pairs_hook(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise StimulusError("Duplicate JSON key")
        result[key] = value
    return result


def _constant(value):
    raise StimulusError("Non-finite JSON number: " + value)


def _parse_int(value):
    if value == "-0":
        raise StimulusError("Negative zero is not allowed")
    return int(value)


def _asset_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not re.fullmatch(r"assets/[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\.wav", relative):
        raise StimulusError("Asset path must be a confined assets/*.wav name")
    path = root / relative
    assets = root / "assets"
    if root.is_symlink() or assets.is_symlink() or path.is_symlink():
        raise StimulusError("Symlinked stimulus path")
    if path.resolve().parent != assets.resolve():
        raise StimulusError("Stimulus asset escaped package")
    return path


def verify_packaged_audio(path: str, sha256: str, *, package_root: Path = PACKAGE_STIMULI_ROOT) -> dict:
    """Verify a plan WAV under the installed package root, including PCM metadata."""
    if not isinstance(path, str) or not isinstance(sha256, str) or not SHA_RE.fullmatch(sha256):
        raise StimulusError("Invalid approved-audio path or digest")
    candidate = Path(path)
    if not candidate.is_absolute() or candidate.is_symlink():
        raise StimulusError("Approved-audio path must be an absolute packaged file")
    root = package_root.resolve()
    try:
        relative = candidate.relative_to(root)
    except ValueError as exc:
        raise StimulusError("Approved audio outside package") from exc
    if len(relative.parts) != 3 or relative.parts[1] != "assets":
        raise StimulusError("Approved audio outside a library assets directory")
    _id(relative.parts[0])
    library_root = root / relative.parts[0]
    if library_root.is_symlink():
        raise StimulusError("Symlinked library root")
    checked = _asset_path(library_root, "assets/" + relative.parts[2])
    if checked.resolve() != candidate.resolve() or not checked.is_file():
        raise StimulusError("Missing approved waveform")
    size = checked.stat().st_size
    if size < 44 or size > MAX_WAV_BYTES:
        raise StimulusError("WAV size outside supported bounds")
    data = checked.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise StimulusError("Approved waveform digest mismatch")
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise StimulusError("Invalid RIFF/WAVE header")
    try:
        with wave.open(str(checked), "rb") as wav:
            if wav.getcomptype() != "NONE" or wav.getnchannels() != 1 or wav.getsampwidth() != 2:
                raise StimulusError("Only mono 16-bit PCM WAV is supported")
            rate = wav.getframerate()
            frames = wav.getnframes()
            if rate not in (16000, 44100) or frames < 1:
                raise StimulusError("Unsupported WAV sample rate or frames")
            duration_ms = round(1000 * frames / rate)
            if duration_ms > MAX_AUDIO_MS:
                raise StimulusError("WAV exceeds duration ceiling")
            if len(wav.readframes(frames)) != frames * 2:
                raise StimulusError("Incomplete WAV frames")
    except (EOFError, wave.Error) as exc:
        raise StimulusError("Malformed PCM WAV") from exc
    return {"sample_rate_hz": rate, "channels": 1, "sample_width_bytes": 2,
            "frame_count": frames, "duration_ms": duration_ms}


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    return value


def _thaw(value):
    if isinstance(value, MappingProxyType):
        return {key: _thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    return value


@dataclass(frozen=True)
class WarningStimulusSnapshot:
    library_id: str
    version: str
    digest: str
    document: object
    package_root: Path


def _validate_document(document: dict, library_root: Path, package_root: Path) -> dict:
    _keys(document, ("schema", "library_id", "version", "messages", "deliveries", "assets"))
    if document["schema"] != SCHEMA:
        raise StimulusError("Unsupported library schema")
    library_id = _id(document["library_id"])
    if library_root.name != library_id:
        raise StimulusError("Library ID differs from installed directory")
    _text(document["version"], max_chars=64)
    if not isinstance(document["messages"], list) or not isinstance(document["deliveries"], list) or not isinstance(document["assets"], list):
        raise StimulusError("Entries must be arrays")
    messages = {}
    for item in document["messages"]:
        _keys(item, ("id", "text", "approval_state"), ("description", "category", "entry_version", "intended_use"))
        mid = _id(item["id"])
        if mid in messages:
            raise StimulusError("Duplicate message ID")
        _text(item["text"])
        _approval(item["approval_state"])
        for key in ("description", "category", "entry_version", "intended_use"):
            if key in item:
                _text(item[key], max_chars=200)
        messages[mid] = item
    deliveries = {}
    for item in document["deliveries"]:
        _keys(item, ("id", "approval_state", "visual_text", "tone", "speech", "audio_order", "gap_ms"),
              ("description", "entry_version"))
        did = _id(item["id"])
        if did in deliveries:
            raise StimulusError("Duplicate delivery ID")
        _approval(item["approval_state"])
        for key in ("description", "entry_version"):
            if key in item:
                _text(item[key], max_chars=200)
        visual, tone, speech = item["visual_text"], item["tone"], item["speech"]
        _keys(visual, ("enabled", "duration_s"))
        _bool(visual["enabled"])
        _number(visual["duration_s"], 0, 30)
        _keys(tone, ("enabled", "frequency_hz", "duration_ms", "intensity"))
        _bool(tone["enabled"])
        _number(tone["frequency_hz"], 100, 5000)
        _number(tone["duration_ms"], 30, 5000, integer=True)
        _number(tone["intensity"], 0, 1)
        _keys(speech, ("enabled", "voice", "engine", "rate", "volume"))
        _bool(speech["enabled"])
        if speech["enabled"]:
            _text(speech["voice"], max_chars=200)
            _text(speech["engine"], max_chars=200)
        elif speech["voice"] is not None or speech["engine"] is not None:
            raise StimulusError("Disabled speech cannot declare a voice")
        _number(speech["rate"], -10, 10, integer=True)
        _number(speech["volume"], 0, 100, integer=True)
        if not any((visual["enabled"], tone["enabled"], speech["enabled"])):
            raise StimulusError("Delivery enables no capabilities")
        if tone["enabled"] and speech["enabled"]:
            if item["audio_order"] not in ("tone_then_speech", "speech_then_tone"):
                raise StimulusError("Composite requires explicit order")
            _number(item["gap_ms"], 0, 5000, integer=True)
        elif item["audio_order"] is not None or item["gap_ms"] != 0:
            raise StimulusError("Non-composite has no order or gap")
        deliveries[did] = item
    assets = set()
    asset_paths = set()
    for item in document["assets"]:
        _keys(item, ("delivery_id", "message_id", "path", "sha256", "sample_rate_hz", "channels",
                     "sample_width_bytes", "frame_count", "duration_ms", "components", "order", "gap_ms"))
        did, mid = _id(item["delivery_id"]), item["message_id"]
        if did not in deliveries:
            raise StimulusError("Asset refers to unknown delivery")
        delivery = deliveries[did]
        spoken = delivery["speech"]["enabled"]
        if spoken:
            _id(mid)
            if mid not in messages:
                raise StimulusError("Asset refers to unknown message")
        elif mid is not None:
            raise StimulusError("Tone asset must have null message ID")
        if not (spoken or delivery["tone"]["enabled"]):
            raise StimulusError("Visual-only delivery cannot declare audio")
        pair = (did, mid)
        if pair in assets:
            raise StimulusError("Duplicate asset binding")
        assets.add(pair)
        for key in ("sample_rate_hz", "channels", "sample_width_bytes", "frame_count", "duration_ms", "gap_ms"):
            if type(item[key]) is not int:
                raise StimulusError("Asset numeric metadata must be integers")
        if not isinstance(item["components"], list) or not all(type(part) is str for part in item["components"]):
            raise StimulusError("Invalid asset components")
        components = (["tone", "speech"] if spoken and delivery["tone"]["enabled"] else
                      ["speech"] if spoken else ["tone"])
        if item["components"] != components or item["order"] != delivery["audio_order"] or item["gap_ms"] != delivery["gap_ms"]:
            raise StimulusError("Asset components/order differ from delivery")
        path = _asset_path(library_root, item["path"])
        if item["path"] in asset_paths:
            raise StimulusError("Duplicate WAV path")
        asset_paths.add(item["path"])
        metadata = verify_packaged_audio(str(path.resolve()), item["sha256"], package_root=package_root)
        if any(item[key] != value for key, value in metadata.items()):
            raise StimulusError("WAV metadata differs from asset declaration")
    for did, delivery in deliveries.items():
        if delivery["approval_state"] != "approved":
            continue
        if delivery["tone"]["enabled"] and not delivery["speech"]["enabled"] and (did, None) not in assets:
            raise StimulusError("Tone delivery missing WAV")
        if delivery["speech"]["enabled"]:
            for mid, message in messages.items():
                if message["approval_state"] != "approved":
                    continue
                if (did, mid) not in assets:
                    raise StimulusError("Speech delivery missing message WAV")
    assets_dir = library_root / "assets"
    if assets_dir.exists():
        if assets_dir.is_symlink() or not assets_dir.is_dir():
            raise StimulusError("Invalid assets directory")
        for found in assets_dir.iterdir():
            if found.is_symlink() or not found.is_file() or "assets/" + found.name not in asset_paths:
                raise StimulusError("Unreferenced or non-file stimulus asset")
    normalized = copy.deepcopy(document)
    for key in ("messages", "deliveries", "assets"):
        normalized[key].sort(key=lambda item: (item.get("id", item.get("delivery_id")), item.get("message_id") or ""))
    return normalized


def load_warning_stimulus_library(library_id: str) -> WarningStimulusSnapshot:
    """Load only an installed package library by safe ID."""
    return _load_library_from_root(_id(library_id), PACKAGE_STIMULI_ROOT)


def _load_library_from_root(library_id: str, package_root: Path) -> WarningStimulusSnapshot:
    library_id = _id(library_id)
    root = package_root / library_id
    if root.is_symlink() or not root.is_dir():
        raise StimulusError("Installed library missing or symlinked")
    manifest = root / "library.json"
    if manifest.is_symlink() or not manifest.is_file():
        raise StimulusError("Installed library document missing or symlinked")
    try:
        document = json.loads(manifest.read_text(encoding="utf-8-sig"), object_pairs_hook=_pairs_hook,
                              parse_constant=_constant, parse_int=_parse_int)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise StimulusError("Invalid library JSON") from exc
    normalized = _validate_document(document, root, package_root)
    canonical = json.dumps(normalized, sort_keys=True, ensure_ascii=False, allow_nan=False,
                           separators=(",", ":")).encode("utf-8")
    return WarningStimulusSnapshot(library_id, normalized["version"],
                                   hashlib.sha256(canonical).hexdigest(), _freeze(normalized), package_root.resolve())


def resolve_stimuli_to_plan(library_snapshot: WarningStimulusSnapshot, base_plan: dict,
                            message_id: str, delivery_id: str, message_source: str,
                            delivery_source: str, expected_library_digest: str) -> dict:
    """Resolve explicit IDs into a fresh WarningPlan; never touch runtime state."""
    if not isinstance(library_snapshot, WarningStimulusSnapshot) or not isinstance(expected_library_digest, str) or not SHA_RE.fullmatch(expected_library_digest):
        raise StimulusError("Invalid library snapshot or expected digest")
    if library_snapshot.digest != expected_library_digest:
        raise StimulusError("Stale library digest")
    if not isinstance(base_plan, dict) or base_plan.get("schema") != PLAN_SCHEMA or not isinstance(base_plan.get("provenance"), dict) or not isinstance(base_plan.get("modalities"), dict):
        raise StimulusError("Invalid base WarningPlan")
    if base_plan.get("enabled") is not True:
        raise StimulusError("Disabled base WarningPlan cannot resolve a warning")
    message_id, delivery_id = _id(message_id), _id(delivery_id)
    for source in (message_source, delivery_source):
        _text(source, max_chars=200)
    doc = library_snapshot.document
    message = next((item for item in doc["messages"] if item["id"] == message_id), None)
    delivery = next((item for item in doc["deliveries"] if item["id"] == delivery_id), None)
    if message is None or delivery is None or message["approval_state"] != "approved" or delivery["approval_state"] != "approved":
        raise StimulusError("Unknown or unapproved stimulus selection")
    audio_on = delivery["tone"]["enabled"] or delivery["speech"]["enabled"]
    asset = None
    if audio_on:
        binding_mid = message_id if delivery["speech"]["enabled"] else None
        asset = next((item for item in doc["assets"] if item["delivery_id"] == delivery_id and item["message_id"] == binding_mid), None)
        if asset is None:
            raise StimulusError("Selected audio binding missing")
        path = _asset_path(library_snapshot.package_root / library_snapshot.library_id, asset["path"])
        verify_packaged_audio(str(path.resolve()), asset["sha256"], package_root=library_snapshot.package_root)
    plan = copy.deepcopy(base_plan)
    plan["message"] = {"enabled": True, "text": message["text"]}
    plan["modalities"] = {}
    modalities = plan["modalities"]
    modalities["visual_text"] = _thaw(delivery["visual_text"])
    modalities["auditory_tone"] = {"enabled": False, "frequency_hz": delivery["tone"]["frequency_hz"],
                                    "duration_ms": delivery["tone"]["duration_ms"], "intensity": delivery["tone"]["intensity"]}
    modalities["tactile"] = {"enabled": False, "intensity": 0.0, "duration_ms": 0, "pattern": "single"}
    modalities["approved_audio"] = ({"enabled": True, "path": str(path.resolve()), "sha256": asset["sha256"],
                                      "components": list(asset["components"]), "order": asset["order"],
                                      "gap_ms": asset["gap_ms"], "voice": delivery["speech"]["voice"],
                                      "engine": delivery["speech"]["engine"], "rate": delivery["speech"]["rate"],
                                      "volume": delivery["speech"]["volume"]} if asset else {"enabled": False})
    plan["provenance"].update({"message_stimulus_id": message_id, "delivery_stimulus_id": delivery_id,
                               "stimulus_library_id": library_snapshot.library_id,
                               "stimulus_library_version": library_snapshot.version,
                               "stimulus_library_digest": library_snapshot.digest,
                               "message_source": message_source, "delivery_source": delivery_source})
    if asset:
        plan["provenance"].update({"selected_wav_sha256": asset["sha256"],
                                   "intended_audio_components": list(asset["components"]),
                                   "intended_audio_order": asset["order"], "intended_audio_gap_ms": asset["gap_ms"]})
    return plan
