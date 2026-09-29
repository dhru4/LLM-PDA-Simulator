#!/usr/bin/env python3
"""Offline PCM asset authoring. All values are explicit; output requires review.

No command marks a library entry approved. Speech is rendered by the companion
Windows PowerShell script. Composite input WAVs must share PCM format.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import math
from pathlib import Path
import struct
import sys
import types
import wave

ROOT = Path(__file__).resolve().parents[1]
pkg = types.ModuleType("llm_pda_simulator")
pkg.__path__ = [str(ROOT / "extension" / "llm_pda.simulator" / "llm_pda_simulator")]
sys.modules.setdefault("llm_pda_simulator", pkg)
verify_packaged_audio = importlib.import_module("llm_pda_simulator.warning_stimuli").verify_packaged_audio


def _read_pcm(path: Path):
    with wave.open(str(path), "rb") as wav:
        params = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate())
        if params[0] != 1 or params[1] != 2 or params[2] not in (16000, 44100):
            raise ValueError("Only mono 16-bit PCM at 16000 or 44100 Hz is supported")
        return params, wav.readframes(wav.getnframes())


def _write_pcm(path: Path, rate: int, frames: bytes):
    if path.exists():
        raise FileExistsError("Refusing to overwrite an existing waveform")
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(frames)


def tone(path: Path, frequency_hz: float, duration_ms: int, intensity: float, sample_rate_hz: int):
    if not all(math.isfinite(x) for x in (frequency_hz, intensity)) or not 100 <= frequency_hz <= 5000 or not 30 <= duration_ms <= 5000 or not 0 <= intensity <= 1 or sample_rate_hz not in (16000, 44100):
        raise ValueError("Tone parameters exceed executable bounds")
    n = round(sample_rate_hz * duration_ms / 1000)
    ramp_n = max(1, round(sample_rate_hz * .005))
    samples = bytearray()
    for i in range(n):
        ramp = max(0.0, min(1.0, i / ramp_n, (n - 1 - i) / ramp_n))
        value = int(.30 * intensity * 32767 * ramp * math.sin(2 * math.pi * frequency_hz * i / sample_rate_hz))
        samples += struct.pack("<h", value)
    _write_pcm(path, sample_rate_hz, bytes(samples))


def composite(path: Path, tone_path: Path, speech_path: Path, order: str, gap_ms: int):
    tone_params, tone_frames = _read_pcm(tone_path)
    speech_params, speech_frames = _read_pcm(speech_path)
    if tone_params != speech_params or order not in ("tone_then_speech", "speech_then_tone") or not 0 <= gap_ms <= 5000:
        raise ValueError("Composite format, order or gap is invalid")
    silence = bytes(2 * round(tone_params[2] * gap_ms / 1000))
    frames = (tone_frames + silence + speech_frames if order == "tone_then_speech" else
              speech_frames + silence + tone_frames)
    _write_pcm(path, tone_params[2], frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    t = sub.add_parser("tone")
    t.add_argument("output", type=Path)
    t.add_argument("--frequency-hz", type=float, required=True)
    t.add_argument("--duration-ms", type=int, required=True)
    t.add_argument("--intensity", type=float, required=True)
    t.add_argument("--sample-rate-hz", type=int, required=True)
    c = sub.add_parser("composite")
    c.add_argument("output", type=Path)
    c.add_argument("--tone", type=Path, required=True)
    c.add_argument("--speech", type=Path, required=True)
    c.add_argument("--order", choices=("tone_then_speech", "speech_then_tone"), required=True)
    c.add_argument("--gap-ms", type=int, required=True)
    v = sub.add_parser("validate")
    v.add_argument("path", type=Path)
    v.add_argument("--sha256", required=True)
    args = parser.parse_args()
    if args.action == "tone":
        tone(args.output, args.frequency_hz, args.duration_ms, args.intensity, args.sample_rate_hz)
        target = args.output
    elif args.action == "composite":
        composite(args.output, args.tone, args.speech, args.order, args.gap_ms)
        target = args.output
    else:
        verify_packaged_audio(str(args.path.resolve()), args.sha256)
        target = args.path
    print(hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
