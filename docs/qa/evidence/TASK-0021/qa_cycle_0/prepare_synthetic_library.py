"""Build an isolated QA-only stimulus fixture from the validated extension ZIP."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import wave
import zipfile


HERE = Path(__file__).resolve().parent
PACKAGE = HERE / "synthetic_package"
ROOT = PACKAGE / "stimuli" / "qa_fixture"
ASSETS = ROOT / "assets"
MESSAGE = "Synthetic warning test cue."


def asset(delivery_id: str, filename: str, message_id: str | None, components: list[str],
          order: str | None = None, gap_ms: int = 0) -> dict:
    path = ASSETS / filename
    with wave.open(str(path), "rb") as wav:
        rate = wav.getframerate()
        frames = wav.getnframes()
        channels = wav.getnchannels()
        width = wav.getsampwidth()
    return {
        "delivery_id": delivery_id, "message_id": message_id,
        "path": "assets/" + filename, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "sample_rate_hz": rate, "channels": channels, "sample_width_bytes": width,
        "frame_count": frames, "duration_ms": round(1000 * frames / rate),
        "components": components, "order": order, "gap_ms": gap_ms,
    }


def delivery(identifier: str, *, visual: bool, tone: bool, speech: bool,
             order: str | None = None, gap_ms: int = 0) -> dict:
    return {
        "id": identifier, "approval_state": "approved", "description": "QA synthetic fixture only",
        "visual_text": {"enabled": visual, "duration_s": 2.0},
        "tone": {"enabled": tone, "frequency_hz": 700.0, "duration_ms": 100, "intensity": 0.5},
        "speech": {"enabled": speech, "voice": "Microsoft Zira Desktop" if speech else None,
                   "engine": "System.Speech host QA fixture" if speech else None,
                   "rate": 0, "volume": 50},
        "audio_order": order, "gap_ms": gap_ms,
    }


doc = {
    "schema": "llm_pda_warning_stimulus_library_v1", "library_id": "qa_fixture", "version": "QA-only-1",
    "messages": [{"id": "qa_message", "text": MESSAGE, "approval_state": "approved",
                  "description": "Synthetic QA text; never participant-approved"}],
    "deliveries": [
        delivery("visual", visual=True, tone=False, speech=False),
        delivery("tone", visual=False, tone=True, speech=False),
        delivery("speech", visual=False, tone=False, speech=True),
        delivery("composite", visual=False, tone=True, speech=True,
                 order="tone_then_speech", gap_ms=100),
    ],
    "assets": [
        asset("tone", "tone.wav", None, ["tone"]),
        asset("speech", "speech.wav", "qa_message", ["speech"]),
        asset("composite", "composite.wav", "qa_message", ["tone", "speech"],
              "tone_then_speech", 100),
    ],
}
ROOT.joinpath("library.json").write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")

zip_path = HERE / "synthetic_qa_extension.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for path in sorted(PACKAGE.rglob("*")):
        if path.is_file():
            zf.write(path, path.relative_to(PACKAGE).as_posix())
with zipfile.ZipFile(zip_path) as zf:
    for path in [ROOT / "library.json", *ASSETS.glob("*.wav")]:
        assert zf.read(path.relative_to(PACKAGE).as_posix()) == path.read_bytes()
print(json.dumps({"zip": str(zip_path), "zip_sha256": hashlib.sha256(zip_path.read_bytes()).hexdigest(),
                  "assets": {x["delivery_id"]: x["sha256"] for x in doc["assets"]}}, sort_keys=True))
