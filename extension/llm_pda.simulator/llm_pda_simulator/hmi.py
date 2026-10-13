import copy
import math
import struct
import wave

import omni.ui as ui

from .paths import HMI_DIR
from .warning_stimuli import StimulusError, verify_packaged_audio


class VisualTextModality:
    """Participant-facing visual warning window."""

    def __init__(self):
        self.window = ui.Window(
            "LLM-PDA Participant Warning",
            width=700,
            height=170,
            visible=False,
        )
        self.label = None
        with self.window.frame:
            with ui.VStack(spacing=12, height=0):
                ui.Spacer(height=18)
                self.label = ui.Label("", word_wrap=True, height=105)
        self.window.visible = False
        self.hide_at_s = None

    def present(self, message, simulation_time_s, duration_s):
        self.label.text = str(message or "")
        self.window.visible = True
        duration = max(0.0, float(duration_s))
        self.hide_at_s = float(simulation_time_s) + duration if duration > 0.0 else None
        return True

    def update(self, simulation_time_s):
        if self.hide_at_s is not None and float(simulation_time_s) >= self.hide_at_s:
            self.clear()

    def clear(self):
        self.hide_at_s = None
        if self.window is not None:
            self.window.visible = False

    def shutdown(self):
        self.clear()
        self.label = None
        self.window = None


class AuditoryToneModality:
    """Deterministic asynchronous tone backend with normalized intensity."""

    SAMPLE_RATE = 44100

    def __init__(self):
        HMI_DIR.mkdir(parents=True, exist_ok=True)
        self.last_error = None

    @staticmethod
    def _bounded_frequency(value):
        return min(5000.0, max(100.0, float(value)))

    @staticmethod
    def _bounded_duration(value):
        return min(5000, max(30, int(value)))

    @staticmethod
    def _bounded_intensity(value):
        return min(1.0, max(0.0, float(value)))

    def _tone_path(self, frequency_hz, duration_ms, intensity):
        f = int(round(self._bounded_frequency(frequency_hz)))
        d = self._bounded_duration(duration_ms)
        level = int(round(self._bounded_intensity(intensity) * 100.0))
        return HMI_DIR / f"tone_{f}Hz_{d}ms_{level}pct.wav"

    def _ensure_wave(self, path, frequency_hz, duration_ms, intensity):
        if path.exists():
            return
        frequency = self._bounded_frequency(frequency_hz)
        duration = self._bounded_duration(duration_ms) / 1000.0
        intensity = self._bounded_intensity(intensity)
        n = max(1, int(self.SAMPLE_RATE * duration))
        amplitude = 0.30 * intensity * 32767.0
        frames = bytearray()
        ramp_n = max(1, int(self.SAMPLE_RATE * 0.005))
        for i in range(n):
            ramp = min(1.0, i / ramp_n, (n - 1 - i) / ramp_n)
            ramp = max(0.0, ramp)
            sample = int(amplitude * ramp * math.sin(2.0 * math.pi * frequency * i / self.SAMPLE_RATE))
            frames.extend(struct.pack('<h', sample))
        with wave.open(str(path), 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.SAMPLE_RATE)
            wf.writeframes(bytes(frames))

    def present(self, frequency_hz, duration_ms, intensity=1.0):
        try:
            import winsound
            path = self._tone_path(frequency_hz, duration_ms, intensity)
            self._ensure_wave(path, frequency_hz, duration_ms, intensity)
            winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            self.last_error = None
            return True
        except Exception as exc:
            self.last_error = str(exc)
            print(f"[LLM-PDA M8] Auditory tone unavailable: {exc}")
            return False

    def present_approved(self, path, sha256):
        """Execute one already resolved packaged waveform; no sound fallback."""
        try:
            verify_packaged_audio(path, sha256)
        except (StimulusError, OSError, ValueError) as exc:
            self.last_error = str(exc)
            return False, "asset_verification_failed"
        try:
            import winsound
            winsound.PlaySound(
                path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT
            )
        except Exception as exc:
            self.last_error = str(exc)
            return False, "playback_call_failed"
        self.last_error = None
        return True, None

    def clear(self):
        try:
            import winsound
            winsound.PlaySound(None, 0)
        except Exception:
            pass

    def shutdown(self):
        self.clear()


class TactileModality:
    """Hardware-neutral tactile adapter boundary."""

    def __init__(self):
        self.backend_connected = False
        self.last_request = None

    def present(self, intensity, duration_ms, pattern):
        self.last_request = {
            "intensity": min(1.0, max(0.0, float(intensity))),
            "duration_ms": max(0, int(duration_ms)),
            "pattern": str(pattern or "single"),
        }
        if not self.backend_connected:
            print(
                "[LLM-PDA M8] Tactile warning requested "
                f"{self.last_request}; no hardware backend connected yet."
            )
            return False
        return True

    def clear(self):
        pass

    def shutdown(self):
        self.clear()


class HMIManager:
    """Modality executor. It consumes WarningPlans and does not choose them."""

    def __init__(self):
        self.visual = VisualTextModality()
        self.audio = AuditoryToneModality()
        self.tactile = TactileModality()
        self.history = []
        self.last_warning = None

    def reset(self):
        self.visual.clear()
        self.audio.clear()
        self.tactile.clear()
        self.history = []
        self.last_warning = None

    def shutdown(self):
        self.visual.shutdown()
        self.audio.shutdown()
        self.tactile.shutdown()

    def present_warning_plan(self, warning_plan, simulation_time_s=None):
        plan = warning_plan if isinstance(warning_plan, dict) else {}
        time_s = float(
            plan.get("simulation_time_s", 0.0)
            if simulation_time_s is None else simulation_time_s
        )
        enabled = bool(plan.get("enabled", False))
        message_cfg = plan.get("message") if isinstance(plan.get("message"), dict) else {}
        message_enabled = bool(message_cfg.get("enabled", True))
        message = str(message_cfg.get("text", "TAKE OVER NOW")) if message_enabled else ""
        modalities_cfg = plan.get("modalities") if isinstance(plan.get("modalities"), dict) else {}

        modalities = []
        backend_status = {}
        message_text_rendered = False
        approved_audio_playback_call_succeeded = None
        audio_failure_category = None
        selected_audio_sha256 = None
        intended_audio_components = None
        approved_cfg = modalities_cfg.get("approved_audio", {})
        approved_requested = isinstance(approved_cfg, dict) and bool(approved_cfg.get("enabled", False))

        if enabled:
            visual_cfg = modalities_cfg.get("visual_text", {})
            if bool(visual_cfg.get("enabled", False)) and message_enabled:
                modalities.append("visual_text")
                if approved_requested:
                    try:
                        backend_status["visual_text"] = self.visual.present(
                            message, time_s, float(visual_cfg.get("duration_s", 4.0))
                        )
                    except Exception:
                        backend_status["visual_text"] = False
                else:
                    backend_status["visual_text"] = self.visual.present(
                        message, time_s, float(visual_cfg.get("duration_s", 4.0))
                    )
                message_text_rendered = bool(backend_status["visual_text"])

            audio_cfg = modalities_cfg.get("auditory_tone", {})
            if approved_requested:
                modalities.append("approved_audio")
                selected_audio_sha256 = approved_cfg.get("sha256")
                intended_audio_components = copy.deepcopy(approved_cfg.get("components"))
                if bool(audio_cfg.get("enabled", False)):
                    approved_audio_playback_call_succeeded = False
                    audio_failure_category = "conflicting_audio_channels"
                else:
                    approved_audio_playback_call_succeeded, audio_failure_category = self.audio.present_approved(
                        approved_cfg.get("path"), selected_audio_sha256
                    )
                backend_status["approved_audio"] = approved_audio_playback_call_succeeded
            elif bool(audio_cfg.get("enabled", False)):
                modalities.append("auditory_tone")
                backend_status["auditory_tone"] = self.audio.present(
                    float(audio_cfg.get("frequency_hz", 1000.0)),
                    int(audio_cfg.get("duration_ms", 500)),
                    float(audio_cfg.get("intensity", 1.0)),
                )

            tactile_cfg = modalities_cfg.get("tactile", {})
            if bool(tactile_cfg.get("enabled", False)):
                modalities.append("tactile")
                backend_status["tactile"] = self.tactile.present(
                    float(tactile_cfg.get("intensity", 1.0)),
                    int(tactile_cfg.get("duration_ms", 500)),
                    tactile_cfg.get("pattern", "single"),
                )

        record = {
            "time_s": round(time_s, 4),
            "source": str(plan.get("source", "warning_plan")),
            "condition_id": plan.get("condition_id"),
            "presented": bool(enabled and modalities and (not approved_requested or all(backend_status.values()))),
            "modalities": list(modalities),
            "message": message,
            "message_text_rendered": message_text_rendered,
            "approved_audio_playback_call_succeeded": approved_audio_playback_call_succeeded,
            "selected_audio_sha256": selected_audio_sha256,
            "intended_audio_components": intended_audio_components,
            "audio_failure_category": audio_failure_category,
            "backend_status": backend_status,
            "warning_plan": copy.deepcopy(plan),
        }
        self.last_warning = record
        self.history.append(record)
        print(
            "[LLM-PDA M8] HMI warning: "
            + (", ".join(modalities) if modalities else "no enabled modality")
            + f" | condition={plan.get('condition_id')} | message={message!r}"
        )
        return record

    def present_warning(self, hmi_config, simulation_time_s, source="legacy"):
        """Compatibility adapter for old callers; new runtime uses WarningPlan."""
        cfg = hmi_config if isinstance(hmi_config, dict) else {}
        plan = {
            "schema": "llm_pda_warning_plan_legacy_adapter",
            "condition_id": "legacy",
            "simulation_time_s": float(simulation_time_s),
            "source": str(source),
            "enabled": bool(cfg.get("enabled", False)),
            "message": {
                "enabled": True,
                "text": str(cfg.get("message", "TAKE OVER NOW")),
            },
            "modalities": {
                "visual_text": copy.deepcopy(cfg.get("visual_text", {})),
                "auditory_tone": copy.deepcopy(cfg.get("auditory_tone", {})),
                "tactile": copy.deepcopy(cfg.get("tactile", {})),
            },
            "provenance": {"decision_provider": "legacy_adapter"},
        }
        return self.present_warning_plan(plan, simulation_time_s)

    def update(self, simulation_time_s):
        self.visual.update(simulation_time_s)

    def clear_active_outputs(self):
        self.visual.clear()
        self.audio.clear()
        self.tactile.clear()

    def status(self):
        return {
            "last_warning": copy.deepcopy(self.last_warning) if self.last_warning else None,
            "history_count": len(self.history),
            "tactile_backend_connected": bool(self.tactile.backend_connected),
            "audio_last_error": self.audio.last_error,
        }

    def visual_presentation(self):
        """Copy the executed visual widget state; historical plans are not visibility."""
        window, label = self.visual.window, self.visual.label
        if window is None or label is None:
            return None
        return {"visible": bool(window.visible), "text": label.text}
