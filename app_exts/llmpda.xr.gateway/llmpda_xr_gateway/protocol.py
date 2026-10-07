"""Transport-neutral, bounded v1 messages. No business object is accepted here."""
from dataclasses import dataclass
import json
import math
import re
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
STATES = frozenset({"UNAVAILABLE", "EMPTY", "LOADED", "VALIDATED", "PREFLIGHTED",
                    "RESOLVED", "ARMED", "RUNNING", "FINALIZED", "ABORTED", "FAULTED"})


class ProtocolError(ValueError):
    def __init__(self, code="invalid"):
        self.code = code if code in CODES else "invalid"
        super().__init__(self.code)


def integer(value, low=0, high=MAX_SEQUENCE):
    return type(value) is int and low <= value <= high


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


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


def _payload(kind, payload, server):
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
    elif kind in MUTATIONS:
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


def decode(raw, *, server=False):
    try:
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
        if type(value["version"]) is not int or value["version"] != 1:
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
        _payload(kind, payload, server)
        if "timestamp" in value:
            stamp = value["timestamp"]
            exact(stamp, {"clock_domain", "value"})
            number = stamp["value"]
            if stamp["clock_domain"] != "browser_monotonic_ms" or type(number) not in (int, float) or not math.isfinite(number) or number < 0:
                raise ProtocolError()
        return Message(kind, value["client_id"], value["session_id"], value["request_id"],
                       value["sequence"], MappingProxyType(payload))
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        raise ProtocolError() from None


def encode(kind, client_id, session_id, request_id, sequence, payload):
    raw = compact(dict(version=1, type=kind, client_id=client_id, session_id=session_id,
                       request_id=request_id, sequence=sequence, payload=payload))
    decode(raw, server=True)
    return raw
