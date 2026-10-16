"""Transport-neutral, bounded pinned v1/v2 messages; no business inputs."""
from dataclasses import dataclass
import json
import math
import re
import unicodedata
from types import MappingProxyType

MAX_MESSAGE = 2048
MAX_PAYLOAD = 1024
MAX_SEQUENCE = 2**53 - 1
COMMANDS = frozenset({"status", "catalog", "select", "START", "RESET", "ABORT"})
MUTATIONS = frozenset({"select", "START", "RESET", "ABORT"})
ID = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,47}\Z", re.ASCII)
HEX = re.compile(r"[0-9a-f]{32}\Z", re.ASCII)
GRANT = re.compile(r"[A-Za-z0-9_-]{43}\Z", re.ASCII)
CODES = frozenset({"invalid", "unauthorized", "unavailable", "expired", "replay",
                   "busy", "limit", "stale", "not_ready", "rejected", "internal"})
V2_CODES = CODES | {"unknown_selection", "invalid_state", "load_failed"}
V3_CODES = V2_CODES | {"cancelled", "audit_unavailable", "audit_failed"}
LIFECYCLE_COMMANDS = frozenset({"START", "RESET", "ABORT"})
RESULT_STATES = frozenset({"IDLE", "READY", "RUNNING", "COMPLETED", "ABORTED", "FAULTED", "UNAVAILABLE"})
REASONS = frozenset({"none", "unavailable", "no_selection", "invalid_state", "not_prepared", "stale", "not_ready", "unauthorized"})
FLAGS = frozenset({"connected", "scenarioLoaded", "ready", "running", "completed", "aborted", "startAllowed", "resetAllowed"})
OUTCOMES = {"status": "status", "select": "selected", "START": "started", "RESET": "reset", "ABORT": "aborted"}
STATES = frozenset({"UNAVAILABLE", "EMPTY", "LOADED", "VALIDATED", "PREFLIGHTED",
                    "RESOLVED", "ARMED", "RUNNING", "FINALIZED", "ABORTED", "FAULTED"})


class ProtocolError(ValueError):
    def __init__(self, code="invalid"):
        self.code = code if code in V3_CODES else "invalid"
        super().__init__(self.code)


def integer(value, low=0, high=MAX_SEQUENCE):
    return type(value) is int and low <= value <= high


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def profile(version):
    if type(version) is not int or version not in (1, 2, 3, 4):
        raise ProtocolError()
    return version


def commands_for(version):
    return COMMANDS | {"PREPARE"} if profile(version) == 4 else COMMANDS


def mutations_for(version):
    return MUTATIONS | {"PREPARE"} if profile(version) == 4 else MUTATIONS


def lifecycle_commands_for(version):
    return LIFECYCLE_COMMANDS | {"PREPARE"} if profile(version) == 4 else LIFECYCLE_COMMANDS


def safe_text(value, maximum=80):
    if not isinstance(value, str) or not 1 <= len(value) <= maximum:
        raise ProtocolError()
    try:
        if len(value.encode("utf-8", "strict")) > 160:
            raise ProtocolError()
    except UnicodeError:
        raise ProtocolError() from None
    obvious_uri = re.search(
        r"(?<![A-Za-z0-9+.-])(?:file|data|javascript|http|https|ws|wss|mailto|urn|ftp|ftps|tel|sms|about|blob):",
        value, re.IGNORECASE | re.ASCII)
    if (any(unicodedata.category(c) in {"Cc", "Cf", "Cs"} for c in value) or
            any(c in value for c in "/\\<>") or "://" in value or obvious_uri or re.match(r"[A-Za-z]:", value)):
        raise ProtocolError()


def safe_status(value, version=2):
    flags = FLAGS | {"prepareAllowed", "preparing"} if version == 4 else FLAGS
    exact(value, flags | {"selected_id", "reason"})
    if any(type(value[name]) is not bool for name in flags):
        raise ProtocolError()
    if value["selected_id"] is not None and not matches(ID, value["selected_id"]):
        raise ProtocolError()
    if value["reason"] not in REASONS:
        raise ProtocolError()


def catalog_entry(value):
    exact(value, {"id", "label", "description"} if "description" in value else {"id", "label"})
    if not matches(ID, value["id"]):
        raise ProtocolError()
    safe_text(value["label"])
    if "description" in value:
        safe_text(value["description"], 160)


def exact(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise ProtocolError()


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result or key in {"__proto__", "prototype", "constructor"}:
            raise ProtocolError()
        result[key] = value
    return result


def _tree(value, depth=0):
    if isinstance(value, (dict, list)):
        if depth > 3:
            raise ProtocolError()
        for child in (value.values() if isinstance(value, dict) else value):
            _tree(child, depth + 1)
    elif isinstance(value, float) and not math.isfinite(value):
        raise ProtocolError()
    elif isinstance(value, str):
        value.encode("utf-8", "strict")


def compact(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


@dataclass(frozen=True)
class Message:
    type: str
    client_id: str
    session_id: str | None
    request_id: str
    sequence: int
    payload: object
    version: int = 1


def _payload(kind, payload, server, version=1):
    if server and version >= 2:
        _v2_response(kind, payload, version)
        return
    if kind == "hello":
        exact(payload, {"grant", "client_nonce"})
        if not matches(GRANT, payload["grant"]) or not matches(HEX, payload["client_nonce"]):
            raise ProtocolError()
    elif kind == "status":
        exact(payload, set())
    elif kind == "catalog":
        exact(payload, {"cursor"})
        if not integer(payload["cursor"], 0, 63):
            raise ProtocolError()
    elif kind in mutations_for(version):
        exact(payload, {"selection_id", "host_revision"} if kind == "select" else {"host_revision"})
        if not integer(payload["host_revision"]):
            raise ProtocolError()
        if kind == "select" and not matches(ID, payload["selection_id"]):
            raise ProtocolError()
    elif server and kind in {"result", "error"}:
        if kind == "error":
            exact(payload, {"code", "host_revision", "state"})
            if payload["code"] not in CODES:
                raise ProtocolError()
        elif "commands" in payload:
            exact(payload, {"version", "commands", "host_revision"})
            if type(payload["version"]) is not int or payload["version"] != 1:
                raise ProtocolError()
            if (type(payload["commands"]) is not list or len(payload["commands"]) > 6 or
                    any(x not in COMMANDS for x in payload["commands"]) or
                    len(set(payload["commands"])) != len(payload["commands"])):
                raise ProtocolError()
        elif "entries" in payload:
            exact(payload, {"entries", "next_cursor", "host_revision"})
            if type(payload["entries"]) is not list or len(payload["entries"]) > 2:
                raise ProtocolError()
            for entry in payload["entries"]:
                exact(entry, {"id", "label"})
                if not matches(ID, entry["id"]) or not isinstance(entry["label"], str) or not 1 <= len(entry["label"]) <= 80:
                    raise ProtocolError()
            if payload["next_cursor"] is not None and not integer(payload["next_cursor"], 0, 63):
                raise ProtocolError()
        else:
            exact(payload, {"host_revision", "state", "epoch", "selected_id", "ready"})
            if not integer(payload["epoch"]) or type(payload["ready"]) is not bool:
                raise ProtocolError()
            if payload["selected_id"] is not None and not matches(ID, payload["selected_id"]):
                raise ProtocolError()
        if not integer(payload["host_revision"]):
            raise ProtocolError()
        if "state" in payload and payload["state"] not in STATES:
            raise ProtocolError()
    else:
        raise ProtocolError()


def _v2_response(kind, payload, version=2):
    if kind == "error":
        exact(payload, {"code", "host_revision", "status"})
        if payload["code"] not in (V3_CODES if version >= 3 else V2_CODES):
            raise ProtocolError()
        safe_status(payload["status"], version)
    elif kind == "result" and "commands" in payload:
        exact(payload, {"version", "commands", "host_revision"} | ({"status"} if version == 4 else set()))
        if type(payload["version"]) is not int or payload["version"] != version:
            raise ProtocolError()
        commands = payload["commands"]
        if type(commands) is not list or len(commands) > len(commands_for(version)) or any(x not in commands_for(version) for x in commands) or len(set(commands)) != len(commands):
            raise ProtocolError()
        if version == 4:
            safe_status(payload["status"], version)
    elif kind == "result" and "entries" in payload:
        exact(payload, {"entries", "next_cursor", "host_revision"})
        if type(payload["entries"]) is not list or len(payload["entries"]) > 2:
            raise ProtocolError()
        for entry in payload["entries"]:
            catalog_entry(entry)
        if payload["next_cursor"] is not None and not integer(payload["next_cursor"], 0, 63):
            raise ProtocolError()
    elif kind == "result" and version >= 3 and "command" in payload:
        exact(payload, {"command", "accepted", "resulting_state", "reason", "audit", "host_revision", "status"})
        if (payload["command"] not in lifecycle_commands_for(version) or type(payload["accepted"]) is not bool or
                payload["resulting_state"] not in RESULT_STATES or payload["audit"] not in {"durable", "failed"} or
                payload["reason"] not in V3_CODES | {"none"}):
            raise ProtocolError()
        if payload["accepted"]:
            if payload["reason"] != ("none" if payload["audit"] == "durable" else "audit_failed"):
                raise ProtocolError()
        elif payload["reason"] == "none":
            raise ProtocolError()
        safe_status(payload["status"], version)
    elif kind == "result":
        exact(payload, {"outcome", "host_revision", "status"})
        if payload["outcome"] not in ({"status", "selected"} if version >= 3 else OUTCOMES.values()):
            raise ProtocolError()
        safe_status(payload["status"], version)
    else:
        raise ProtocolError()
    if not integer(payload["host_revision"]):
        raise ProtocolError()


def decode(raw, *, server=False, version=1):
    try:
        profile(version)
        if isinstance(raw, str):
            raw = raw.encode("utf-8", "strict")
        if type(raw) is not bytes or len(raw) > MAX_MESSAGE:
            raise ProtocolError()
        text = raw.decode("utf-8", "strict")
        value = json.loads(text, object_pairs_hook=_pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(ProtocolError()))
        _tree(value)
        keys = {"version", "type", "client_id", "session_id", "request_id", "sequence", "payload"}
        if type(value) is not dict or set(value) not in (keys, keys | {"timestamp"}):
            raise ProtocolError()
        if type(value["version"]) is not int or value["version"] != version:
            raise ProtocolError()
        if not matches(ID, value["client_id"]) or not matches(HEX, value["request_id"]):
            raise ProtocolError()
        if not integer(value["sequence"], 1):
            raise ProtocolError()
        kind = value["type"]
        if not isinstance(kind, str):
            raise ProtocolError()
        if kind == "hello" and not server:
            if value["session_id"] is not None or value["sequence"] != 1:
                raise ProtocolError()
        elif not matches(HEX, value["session_id"]):
            raise ProtocolError()
        if server and kind not in {"result", "error"}:
            raise ProtocolError()
        payload = value["payload"]
        if len(compact(payload).encode("utf-8")) > MAX_PAYLOAD:
            raise ProtocolError()
        _payload(kind, payload, server, version)
        if "timestamp" in value:
            stamp = value["timestamp"]
            exact(stamp, {"clock_domain", "value"})
            number = stamp["value"]
            if stamp["clock_domain"] != "browser_monotonic_ms" or type(number) not in (int, float) or not math.isfinite(number) or number < 0:
                raise ProtocolError()
        return Message(kind, value["client_id"], value["session_id"], value["request_id"],
                       value["sequence"], MappingProxyType(payload), version)
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        raise ProtocolError() from None


def encode(kind, client_id, session_id, request_id, sequence, payload, *, version=1):
    raw = compact(dict(version=profile(version), type=kind, client_id=client_id, session_id=session_id,
                       request_id=request_id, sequence=sequence, payload=payload))
    decode(raw, server=True, version=version)
    return raw
