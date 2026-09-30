import json
import re


CONDITION_SCHEMA = "llm_pda_condition_v1"
SOFTWARE_VERSION = "0.8.0"

KNOWN_MODALITIES = ("visual_text", "auditory_tone", "tactile")

DEFAULT_CONDITION = {
    "schema": CONDITION_SCHEMA,
    "software_version": SOFTWARE_VERSION,
    "condition_id": "no_warning_control",
    "label": "No warning control",
    "description": "Control condition with warning presentation disabled.",
    # Arbitrary experiment factors make the condition layer useful across
    # studies without changing simulator code. Example: task=takeover; age=young.
    "factors": {},
    # Study-specific metadata may be stored here and is preserved/logged.
    "extensions": {},
    "decision": {
        # M8 ships only the fixed provider. M9 can register llm/rag providers.
        "provider_id": "fixed",
        "personalize_delivery": False,
        "personalize_message": False,
    },
    "warning": {
        "enabled": False,
        "message": {
            "enabled": True,
            "text": "TAKE OVER NOW",
        },
        "modalities": {
            "visual_text": {
                "enabled": False,
                "duration_s": 4.0,
            },
            "auditory_tone": {
                "enabled": False,
                "frequency_hz": 1000.0,
                "duration_ms": 500,
                "intensity": 1.0,
            },
            "tactile": {
                "enabled": False,
                "intensity": 1.0,
                "duration_ms": 500,
                "pattern": "single",
            },
        },
    },
}


def deep_copy_default_condition():
    return json.loads(json.dumps(DEFAULT_CONDITION))


def safe_condition_id(value):
    text = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value or "").strip())
    return text.strip("._") or "condition"


def normalize_condition(raw):
    condition = deep_copy_default_condition()
    if not isinstance(raw, dict):
        return condition

    for key in ("condition_id", "label", "description"):
        if key in raw:
            condition[key] = str(raw[key])

    if isinstance(raw.get("factors"), dict):
        condition["factors"] = json.loads(json.dumps(raw["factors"]))
    if isinstance(raw.get("extensions"), dict):
        condition["extensions"] = json.loads(json.dumps(raw["extensions"]))

    decision = raw.get("decision") if isinstance(raw.get("decision"), dict) else {}
    condition["decision"]["provider_id"] = str(decision.get("provider_id", "fixed"))
    condition["decision"]["personalize_delivery"] = bool(
        decision.get("personalize_delivery", False)
    )
    condition["decision"]["personalize_message"] = bool(
        decision.get("personalize_message", False)
    )

    warning = raw.get("warning") if isinstance(raw.get("warning"), dict) else {}
    condition["warning"]["enabled"] = bool(warning.get("enabled", False))

    message = warning.get("message") if isinstance(warning.get("message"), dict) else {}
    condition["warning"]["message"]["enabled"] = bool(message.get("enabled", True))
    condition["warning"]["message"]["text"] = str(message.get("text", "TAKE OVER NOW"))

    modalities = warning.get("modalities") if isinstance(warning.get("modalities"), dict) else {}
    for name, incoming in modalities.items():
        if not isinstance(incoming, dict):
            continue
        if name not in condition["warning"]["modalities"]:
            # Preserve future/custom modality configs even though M8 HMI will
            # only execute known modalities.
            condition["warning"]["modalities"][name] = json.loads(json.dumps(incoming))
        else:
            condition["warning"]["modalities"][name].update(incoming)

    condition["schema"] = CONDITION_SCHEMA
    condition["software_version"] = SOFTWARE_VERSION
    condition["condition_id"] = safe_condition_id(condition.get("condition_id"))
    return condition


def parse_factor_tags(text):
    """Parse a compact 'key=value; key2=value2' string into a dictionary."""
    result = {}
    for item in str(text or "").split(";"):
        item = item.strip()
        if not item:
            continue
        if "=" not in item:
            result[item] = True
            continue
        key, value = item.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key:
            result[key] = value
    return result


def format_factor_tags(factors):
    if not isinstance(factors, dict):
        return ""
    parts = []
    for key, value in factors.items():
        if value is True:
            parts.append(str(key))
        else:
            parts.append(f"{key}={value}")
    return "; ".join(parts)


def validate_condition(raw, available_provider_ids=None):
    condition = normalize_condition(raw)
    available = set(available_provider_ids or {"fixed"})
    errors = []
    warnings = []

    if not str(condition.get("condition_id", "")).strip():
        errors.append("Condition ID is required.")

    decision = condition["decision"]
    provider_id = str(decision.get("provider_id", "fixed")).strip() or "fixed"
    personalize_delivery = bool(decision.get("personalize_delivery", False))
    personalize_message = bool(decision.get("personalize_message", False))

    if personalize_delivery or personalize_message:
        if provider_id == "fixed":
            errors.append(
                "Personalization is enabled but provider_id is 'fixed'. "
                "Select/register an external decision provider first."
            )
        elif provider_id not in available:
            errors.append(
                f"Decision provider '{provider_id}' is not registered in this simulator build."
            )

    warning = condition["warning"]
    if bool(warning.get("enabled", False)):
        modalities = warning.get("modalities", {})
        enabled_known = [
            name for name in KNOWN_MODALITIES
            if bool((modalities.get(name) or {}).get("enabled", False))
        ]
        if not enabled_known:
            warnings.append("Warning is enabled but no supported HMI modality is enabled.")

        message = warning.get("message", {})
        visual = modalities.get("visual_text", {})
        if bool(visual.get("enabled", False)) and not bool(message.get("enabled", True)):
            warnings.append("Visual text is enabled but Message enabled is off; no visual text will be shown.")
        if bool(visual.get("enabled", False)) and bool(message.get("enabled", True)):
            if not str(message.get("text", "")).strip() and not personalize_message:
                errors.append("Visual text is enabled but the fixed warning message is empty.")

        try:
            if float(visual.get("duration_s", 4.0)) < 0:
                errors.append("Visual duration cannot be negative.")
            audio = modalities.get("auditory_tone", {})
            freq = float(audio.get("frequency_hz", 1000.0))
            if bool(audio.get("enabled", False)) and not (100.0 <= freq <= 5000.0):
                errors.append("Auditory tone frequency must be between 100 and 5000 Hz.")
            if int(audio.get("duration_ms", 500)) < 30:
                errors.append("Auditory tone duration must be at least 30 ms.")
            a_intensity = float(audio.get("intensity", 1.0))
            if not (0.0 <= a_intensity <= 1.0):
                errors.append("Auditory intensity must be between 0 and 1.")
            tactile = modalities.get("tactile", {})
            t_intensity = float(tactile.get("intensity", 1.0))
            if not (0.0 <= t_intensity <= 1.0):
                errors.append("Tactile intensity must be between 0 and 1.")
            if int(tactile.get("duration_ms", 500)) < 0:
                errors.append("Tactile duration cannot be negative.")
        except Exception:
            errors.append("One or more warning parameters are invalid.")

        unknown_enabled = [
            name for name, cfg in modalities.items()
            if name not in KNOWN_MODALITIES
            and isinstance(cfg, dict)
            and bool(cfg.get("enabled", False))
        ]
        if unknown_enabled:
            warnings.append(
                "These enabled modalities are preserved but not executable in M8: "
                + ", ".join(sorted(unknown_enabled))
            )

    return errors, warnings, condition
