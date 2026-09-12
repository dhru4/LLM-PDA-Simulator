"""Local U2 application operations. No simulation, authentication or replay playback."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from types import MappingProxyType
import tempfile
import re
import importlib
from . import platform_contracts as c
from . import device_contracts as d

SOURCE_TYPES = {
    "study": c.StudyDefinition, "scenario": c.ScenarioDefinition,
    "condition": c.ConditionDefinition, "lab_profile": c.LabProfile,
    "scene_manifest": c.SceneInterfaceManifest,
}
BUNDLE_SCHEMA = "llm_pda_study_bundle_v1"

def _json(data):
    value = json.loads(data.decode("utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("Source must be a JSON object.")
    return value

def _device(cls, raw):
    value = dict(raw)
    schema = value.pop("schema", d.DEVICE_CONTRACT_SCHEMA)
    if schema != d.DEVICE_CONTRACT_SCHEMA:
        raise ValueError("Unsupported device contract schema.")
    if "channels" in value:
        value["channels"] = tuple(_device(d.ChannelDescriptor, x) for x in value["channels"])
    if value.get("calibration") is not None:
        value["calibration"] = _device(d.CalibrationReference, value["calibration"])
    if "identity" in value:
        value["identity"] = _device(d.DeviceIdentity, value["identity"])
    if "descriptor" in value:
        value["descriptor"] = _device(d.DeviceDescriptor, value["descriptor"])
    return cls(**value)

def parse_source(name, data):
    raw = _json(data)
    cls = SOURCE_TYPES[name]
    if name == "lab_profile" and raw.get("schema") == c.LAB_PROFILE_V2_SCHEMA:
        return c.LabProfileV2(raw["profile_id"],
            tuple(_device(d.CapabilityRequirement, x) for x in raw["requirements"]),
            tuple(_device(d.ExplicitBinding, x) for x in raw["bindings"]))
    if raw.get("schema") != cls.SCHEMA:
        raise ValueError(f"Explicit supported {name} schema required.")
    return cls.from_mapping(raw)

def probe_location(location):
    """Create and delete only our exclusive temporary probe; never alter user files."""
    try:
        path = Path(location)
        if not path.is_dir():
            raise ValueError("Configured location must be an existing directory.")
        with tempfile.NamedTemporaryFile(prefix=".u2-probe-", dir=path, delete=True) as probe:
            probe.write(b"U2 local writable probe")
            probe.flush()
        return {"status": "ready", "path": str(path.resolve())}
    except (OSError, ValueError) as exc:
        return {"status": "failed", "error": str(exc)}

class StudyWorkflow:
    """One application client of the existing authoritative service."""
    def __init__(self, service, *, role="researcher", draft_location=None, output_location=None):
        if role not in ("researcher", "participant", "observer"):
            raise ValueError("Unknown application view.")
        self.service = service
        self.role = role
        self.sources = {}
        self.provenance = {}
        self.plan = None
        self.draft_location = draft_location
        self.output_location = output_location

    def require_researcher(self):
        if self.role != "researcher":
            raise PermissionError("Read-only application view.")

    @property
    def frozen(self):
        return self.service.status().state.value in ("resolved", "armed", "running")

    def require_authoring(self):
        self.require_researcher()
        if self.frozen:
            raise RuntimeError("Study plan is frozen. Abort before authoring; reset preserves the plan.")

    def select_sources(self, paths):
        self.require_authoring()
        if set(paths) != set(SOURCE_TYPES):
            raise ValueError("Exactly five explicit sources required.")
        sources = {name: Path(path).read_bytes() for name, path in paths.items()}
        definitions = tuple(parse_source(name, sources[name]) for name in SOURCE_TYPES)
        # Validation is transactional: bad input never replaces the selected bundle.
        from .study_service import StudyService
        checker = StudyService()
        checker.load(*definitions)
        if not checker.validate().ok or not checker.preflight().ok:
            raise ValueError("Incompatible study sources or bindings.")
        self.sources = MappingProxyType(sources)
        self.provenance = {name: {"path": str(Path(paths[name]).resolve()),
            "sha256": hashlib.sha256(data).hexdigest()} for name, data in sources.items()}
        self.plan = None

    def save_bundle(self, path):
        self.require_authoring()
        if not self.sources:
            raise RuntimeError("Select sources first.")
        payload = {"schema": BUNDLE_SCHEMA, "sources": {
            name: {"raw_utf8": data.decode("utf-8-sig"), **self.provenance[name],
                   "raw_hex": data.hex()} for name, data in self.sources.items()}}
        # Exclusive creation also protects against concurrent writers.
        with Path(path).open("x", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def load_bundle(self, path):
        self.require_authoring()
        payload = _json(Path(path).read_bytes())
        if payload.get("schema") != BUNDLE_SCHEMA or set(payload.get("sources", {})) != set(SOURCE_TYPES):
            raise ValueError("Invalid study bundle.")
        sources, provenance = {}, {}
        for name, item in payload["sources"].items():
            data = bytes.fromhex(item["raw_hex"])
            if hashlib.sha256(data).hexdigest() != item["sha256"]:
                raise ValueError("Source digest mismatch.")
            sources[name] = data
            provenance[name] = {"path": item["path"], "sha256": item["sha256"]}
        definitions = tuple(parse_source(name, sources[name]) for name in SOURCE_TYPES)
        from .study_service import StudyService
        checker = StudyService()
        checker.load(*definitions)
        if not checker.validate().ok or not checker.preflight().ok:
            raise ValueError("Incompatible bundle.")
        self.sources, self.provenance, self.plan = MappingProxyType(sources), provenance, None

    def _checker(self):
        from .study_service import StudyService
        checker = StudyService()
        checker.load(*(parse_source(name, self.sources[name]) for name in SOURCE_TYPES))
        return checker

    def validate(self):
        self.require_researcher()
        return self._checker().validate().to_dict()

    def preflight(self):
        self.require_researcher()
        checker = self._checker()
        checker.validate()
        definition = checker.preflight().to_dict()
        live = self.service.observe_readiness(tuple(parse_source(name, self.sources[name]) for name in SOURCE_TYPES))
        live["draft_storage"] = probe_location(self.draft_location) if self.draft_location else {"status": "unavailable"}
        live["output_storage"] = probe_location(self.output_location) if self.output_location else {"status": "unavailable"}
        configured_output = self.service.configured_output_location()
        if self.output_location and Path(self.output_location).resolve() != Path(configured_output).resolve():
            live["output_storage"] = {"status": "failed", "error": "Configured logger output location differs from requested probe.",
                                      "configured_path": str(configured_output)}
        return {"definition": definition, "live": live, "run_ready":
            definition["ok"] and all(item["status"] == "ready" for item in live.values()),
            "limitations": "Local observations only; no lab, hardware or clean-machine acceptance."}

    def resolve(self, *, mode, seed, plan_id):
        self.require_authoring()
        mode = c.RuntimeMode.parse(mode)
        if not self.validate()["ok"]:
            raise ValueError("Definition validation failed.")
        # Validate resolution arguments on a pure candidate before changing live lifecycle.
        checker = self._checker()
        checker.validate()
        checker.preflight()
        checker.select_runtime_mode(mode)
        checker.resolve(seed=seed, plan_id=plan_id)
        self.service.load(*(parse_source(name, self.sources[name]) for name in SOURCE_TYPES))
        self.service.validate()
        if not self.service.preflight().ok:
            raise ValueError("Definition preflight failed.")
        self.service.select_runtime_mode(mode)
        self.plan = self.service.resolve(seed=seed, plan_id=plan_id)
        return self.plan

    def arm(self):
        self.require_researcher()
        if self.plan is None:
            raise RuntimeError("Resolve first.")
        if not self.preflight()["run_ready"]:
            raise RuntimeError("Live run prerequisites failed or unavailable.")
        return self.service.arm(self.plan.content_digest)

    def start(self, context=None):
        self.require_researcher()
        if not self.preflight()["run_ready"]:
            raise RuntimeError("Live run prerequisites failed or unavailable.")
        return self.service.start(context)

    def reset(self):
        self.require_researcher()
        result = self.service.reset()
        return result

    def abort(self):
        self.require_researcher()
        # Existing compatibility abort recovers RESOLVED; typed abort excludes it.
        result = (self.service.abort_trial() if self.service.status().state.value == "resolved"
                  else self.service.abort())
        self.plan = None
        return result

    def projection(self):
        # Deliberately no participant wording or HMI content: HMI remains its existing owner.
        status = self.service.status()
        if self.role == "researcher":
            return status.to_dict()
        if self.role == "participant":
            return {"view": "participant"}
        return {"view": "observer", "state": status.state.value}

def inspect_recording(path):
    """Inspect actual logger JSON envelope read-only; never infer control reproduction."""
    source = Path(path)
    data = source.read_bytes()
    result = {"source": str(source.resolve()), "sha256": hashlib.sha256(data).hexdigest(),
        "limitations": "Recorded evidence inspection only. No playback, PhysX reproduction or equivalence claim.",
        "ok": False}
    try:
        payload = _json(data)
        if payload.get("schema") not in ("llmpda_trial_events_v1", "llmpda_session_metadata_v1"):
            raise ValueError("Unsupported recording envelope.")
        events = payload.get("events", [])
        if not isinstance(events, list) or any(not isinstance(e, dict) for e in events):
            raise ValueError("Malformed recorded events.")
        result.update(ok=True, schema=payload["schema"], metadata={
            key: value for key, value in payload.items() if key != "events"}, events=events,
            complete=bool(payload["schema"] == "llmpda_trial_events_v1" and payload.get("ended_utc") and payload.get("final_state")),
            plan_digest=payload.get("plan_digest"), control_reconstruction="unavailable",
            recording_kind="trial_events" if payload["schema"] == "llmpda_trial_events_v1" else "session_inventory")
    except (ValueError, KeyError, TypeError) as exc:
        result["error"] = str(exc)
    return result

def package_version(path):
    text = Path(path).read_text(encoding="utf-8")
    match = re.search(r"(?ms)^\[package\]\s*\n(.*?)(?=^\[|\Z)", text)
    version = re.search(r'^version\s*=\s*"([^"]+)"\s*$', match.group(1), re.M) if match else None
    if version is None:
        raise ValueError("Package version unavailable.")
    return version.group(1)

def deployment_report(package, scene, manifest, draft_location, output_location, expected_version):
    checks = {}
    try:
        root = Path(package)
        version = package_version(root / "config/extension.toml")
        checks["package"] = {"status": "ready" if version == expected_version
            and (root / "llm_pda_simulator/extension.py").is_file() else "failed"}
    except (OSError, ValueError, KeyError) as exc:
        checks["package"] = {"status": "failed", "error": str(exc)}
    try:
        raw_manifest = _json(Path(manifest).read_bytes())
        if raw_manifest.get("schema") != c.SCENE_INTERFACE_MANIFEST_SCHEMA:
            raise ValueError("Unsupported scene interface schema.")
        roles = raw_manifest.get("role_paths")
        if roles is None:
            roles = {x["role_id"]: x["path"] for x in raw_manifest["roles"] if x.get("required")}
        if not roles or any(not isinstance(x, str) or not x.startswith("/") for x in roles.values()):
            raise ValueError("Required saved scene interfaces must have explicit absolute paths.")
        scene_path = Path(scene)
        if not scene_path.is_file():
            raise ValueError("Configured saved scene not found.")
        try:
            usd = importlib.import_module("pxr.Usd")
        except ImportError:
            text = scene_path.read_text(encoding="utf-8")
            declared = set(re.findall(r'\b(?:def|over|class)\s+(?:\w+\s+)?"([^"]+)"', text))
            missing = [path for path in roles.values() if any(
                part not in declared for part in path.strip("/").split("/"))]
            checks["saved_scene"] = {"status": "failed" if missing else "unavailable",
                "missing": missing, "kind": "named declarations only; exact composition unavailable"}
        else:
            stage = usd.Stage.Open(str(scene_path))
            if stage is None:
                raise ValueError("Saved stage cannot be opened.")
            missing = [path for path in roles.values() if not stage.GetPrimAtPath(path).IsValid()]
            checks["saved_scene"] = {"status": "failed" if missing else "ready",
                "missing": missing, "kind": "read-only composed path inspection"}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError) as exc:
        checks["saved_scene"] = {"status": "failed", "error": str(exc)}
    checks["draft_storage"] = probe_location(draft_location)
    checks["output_storage"] = probe_location(output_location)
    return {"ok": all(x["status"] == "ready" for x in checks.values()), "checks": checks,
        "limitations": "Bounded local package/static scene/storage checks; not installation, live physics, hardware or lab certification."}
