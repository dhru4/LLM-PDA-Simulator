import json
import re

VEHICLE_LENGTH_M = 4.2

TRAFFIC_PATHS = {
    "CenterFrontVehicle": "/World/DrivingDemo/CenterFrontVehicle",
    "CenterRearVehicle": "/World/DrivingDemo/CenterRearVehicle",
    "LeftFrontVehicle": "/World/DrivingDemo/LeftFrontVehicle",
    "LeftRearVehicle": "/World/DrivingDemo/LeftRearVehicle",
    "RightFrontVehicle": "/World/DrivingDemo/RightFrontVehicle",
    "RightRearVehicle": "/World/DrivingDemo/RightRearVehicle",
}

LANES = ["left", "center", "right"]
LANE_X_M = {"left": -3.5, "center": 0.0, "right": 3.5}
RELATIONS = ["front", "rear"]
PLACEMENT_MODES = ["Gap", "TTC", "Absolute Z"]
TRIGGER_TYPES = ["time", "front_ttc_below", "after_event"]

DEFAULT_EGO = {
    "automated_on_run": True,
    "target_lane": "center",
    "start_z_m": 0.0,
    "target_speed_mps": 12.0,
    "lane_hold_enabled": True,
    "speed_deadband_mps": 0.20,
    "speed_kp_throttle": 0.06,
    "speed_kp_brake": 0.12,
    "speed_feedforward": 0.12,
    "max_throttle": 0.65,
    "max_brake": 0.60,
    "lane_kp": 0.12,
    "heading_kp": 0.75,
    "max_steer": 0.22,
    "positive_steer_world_x_sign": 1.0,
}

DEFAULT_EVENTS = [
    {
        "id": "lead_brake",
        "enabled": True,
        "trigger": {"type": "time", "value": 8.0},
        "action": {
            "type": "traffic_speed_change",
            "target": "CenterFrontVehicle",
            "target_speed_mps": 1.0,
            "rate_mps2": 4.0,
        },
    },
    {
        "id": "tor",
        "enabled": True,
        "trigger": {"type": "front_ttc_below", "value": 5.0},
        "action": {"type": "tor", "release_automation": True},
    },
    {
        "id": "trial_end",
        "enabled": True,
        "trigger": {"type": "after_event", "event_id": "tor", "value": 12.0},
        "action": {"type": "end_trial", "stop_timeline": True},
    },
]

DEFAULTS = {
    "schema": "llm_pda_scenario_v2",
    "software_version": "0.8.0",
    "scenario_name": "baseline_highway",
    "random_seed": 1001,
    "ego_reference_speed_mps": 12.0,
    "vehicle_length_m": VEHICLE_LENGTH_M,
    "ego": dict(DEFAULT_EGO),
    "traffic": {
        "CenterFrontVehicle": {
            "enabled": True, "lane": "center", "relation": "front",
            "placement_mode": "Gap", "placement_value": 19.8, "speed_mps": 8.0,
        },
        "CenterRearVehicle": {
            "enabled": True, "lane": "center", "relation": "rear",
            "placement_mode": "Gap", "placement_value": 19.8, "speed_mps": 8.0,
        },
        "LeftFrontVehicle": {
            "enabled": True, "lane": "left", "relation": "front",
            "placement_mode": "Gap", "placement_value": 29.8, "speed_mps": 10.0,
        },
        "LeftRearVehicle": {
            "enabled": True, "lane": "left", "relation": "rear",
            "placement_mode": "Gap", "placement_value": 29.8, "speed_mps": 10.0,
        },
        "RightFrontVehicle": {
            "enabled": True, "lane": "right", "relation": "front",
            "placement_mode": "Gap", "placement_value": 33.8, "speed_mps": 10.0,
        },
        "RightRearVehicle": {
            "enabled": True, "lane": "right", "relation": "rear",
            "placement_mode": "Gap", "placement_value": 35.8, "speed_mps": 10.0,
        },
    },
    "events": json.loads(json.dumps(DEFAULT_EVENTS)),
}


def deep_copy_defaults():
    return json.loads(json.dumps(DEFAULTS))


def normalize_scenario(raw):
    """Upgrade prior scenario JSON into the M8 scenario-only schema.

    HMI settings from M7 and earlier are intentionally NOT part of the M8
    scenario. They remain in the original file but are ignored at runtime;
    warning presentation belongs to a separately selected Condition.
    """
    scenario = deep_copy_defaults()
    if not isinstance(raw, dict):
        return scenario

    for key in ("scenario_name", "random_seed", "vehicle_length_m"):
        if key in raw:
            scenario[key] = raw[key]

    old_speed = raw.get(
        "ego_reference_speed_mps",
        raw.get("ego", {}).get("target_speed_mps", DEFAULT_EGO["target_speed_mps"]),
    )
    ego_raw = raw.get("ego", {}) if isinstance(raw.get("ego", {}), dict) else {}
    for key, default in DEFAULT_EGO.items():
        scenario["ego"][key] = ego_raw.get(key, default)
    scenario["ego"]["target_speed_mps"] = float(ego_raw.get("target_speed_mps", old_speed))
    scenario["ego_reference_speed_mps"] = scenario["ego"]["target_speed_mps"]

    traffic_raw = raw.get("traffic", {}) if isinstance(raw.get("traffic", {}), dict) else {}
    for name in TRAFFIC_PATHS:
        cfg = traffic_raw.get(name)
        if not isinstance(cfg, dict):
            # The in-code baseline explicitly enables newly introduced actors,
            # but pre-feature scenario JSON must retain its former traffic set.
            if name == "CenterRearVehicle":
                scenario["traffic"][name]["enabled"] = False
            continue
        for key in ("enabled", "lane", "relation", "placement_mode", "placement_value", "speed_mps"):
            if key in cfg:
                scenario["traffic"][name][key] = cfg[key]

    if isinstance(raw.get("events"), list):
        scenario["events"] = json.loads(json.dumps(raw["events"]))
    else:
        # As in M5-M7, loading an old scene/scenario never silently creates
        # active hazards or TOR events.
        for event in scenario["events"]:
            event["enabled"] = False

    scenario["schema"] = "llm_pda_scenario_v2"
    scenario["software_version"] = "0.8.0"
    return scenario


def get_event(scenario, event_id, fallback=None):
    for event in scenario.get("events", []):
        if str(event.get("id")) == str(event_id):
            return event
    return fallback


def safe_filename(name: str) -> str:
    text = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(name).strip())
    return text.strip("._") or "scenario"
