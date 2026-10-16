"""Bounded operational command journal owned by the existing logging architecture.

Only the writer touches files. Durability means successful flush and OS fsync,
not a guarantee about storage hardware. This journal contains no study identity.
"""
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import queue
import re
import threading
import time
import uuid

SCHEMA = "llmpda_xr_command_audit_v1"
COMMANDS = frozenset({"START", "RESET", "ABORT"})
STATES = frozenset({"IDLE", "READY", "RUNNING", "COMPLETED", "ABORTED", "FAULTED", "UNAVAILABLE"})
REASONS = frozenset({"none", "invalid", "unauthorized", "unavailable", "expired", "replay", "busy",
                     "limit", "stale", "not_ready", "rejected", "internal", "unknown_selection",
                     "invalid_state", "load_failed", "cancelled", "audit_unavailable", "audit_failed"})
HEX = re.compile(r"[0-9a-f]{32}\Z")
DECIMAL = re.compile(r"[0-9]{1,20}\Z")


class AuditUnavailable(RuntimeError):
    def __init__(self): super().__init__("audit_unavailable")


class AuditBusy(RuntimeError):
    def __init__(self): super().__init__("busy")


@dataclass(frozen=True)
class CommandRecord:
    journal_id: str
    audit_sequence: int
    phase: str
    xr_session_id: str
    command: str
    request_id: str
    request_sequence: int
    server_receive_monotonic_ns: str
    server_receive_utc_ns: str
    accepted: bool | None
    resulting_state: str | None
    reason: str
    schema: str = SCHEMA

    def encoded(self):
        if self.schema != SCHEMA or any(type(value) is not str or not HEX.fullmatch(value)
                                       for value in (self.journal_id, self.xr_session_id, self.request_id)):
            raise ValueError("invalid")
        if (type(self.audit_sequence) is not int or not 1 <= self.audit_sequence <= 1024 or
                type(self.request_sequence) is not int or not 1 <= self.request_sequence <= 2**53-1 or
                self.command not in COMMANDS or any(type(value) is not str or not DECIMAL.fullmatch(value)
                for value in (self.server_receive_monotonic_ns, self.server_receive_utc_ns))):
            raise ValueError("invalid")
        if self.phase == "intent":
            valid = self.accepted is None and self.resulting_state is None and self.reason == "pending"
        else:
            valid = (self.phase == "outcome" and type(self.accepted) is bool and
                     self.resulting_state in STATES and self.reason in REASONS and
                     (self.accepted or self.reason != "none"))
        if not valid: raise ValueError("invalid")
        raw = json.dumps(asdict(self), separators=(",", ":"), ensure_ascii=True).encode("utf-8") + b"\n"
        if len(raw) > 1024: raise ValueError("limit")
        return raw


class CommandAudit:
    """Eight total outstanding input/completion tickets, one lifetime writer."""
    def __init__(self, directory, *, software_version, opener=open, fsync=os.fsync,
                 id_factory=lambda: uuid.uuid4().hex, max_attempts=1024, max_bytes=4*1024*1024):
        self._directory = Path(directory)
        self._software_version = software_version
        self._opener, self._fsync, self._id_factory = opener, fsync, id_factory
        self._max_attempts, self._max_bytes = min(max_attempts,1024), min(max_bytes,4*1024*1024)
        self._lock = threading.RLock()
        self._queue = queue.Queue(8)
        self._wake = threading.Event()
        self._tickets = {}
        self._next_ticket = 0
        self._ready = self._failed = self._closing = False
        self._journal_id = self._path = None
        self._bytes = self._attempts = 0
        self._intents = {}
        self._thread = threading.Thread(target=self._run, name="llmpda-xr-command-audit", daemon=True)
        self._thread.start()

    @classmethod
    def for_tests(cls, directory, **kwargs):
        """Explicit offline/QA-only I/O injection; no remote/config path selection."""
        return cls(directory, software_version="test", **kwargs)

    def submit(self, record):
        if type(record) is not CommandRecord: raise ValueError("invalid")
        raw = record.encoded()
        with self._lock:
            if not self._ready or self._failed or self._closing or record.journal_id != self._journal_id:
                raise AuditUnavailable()
            if len(self._tickets) >= 8: raise AuditBusy()
            self._next_ticket += 1
            ticket = self._next_ticket
            self._tickets[ticket] = "pending"
            self._queue.put_nowait((ticket, record, raw))
            self._wake.set()
            return ticket

    def poll(self, ticket):
        with self._lock:
            if type(ticket) is not int or ticket not in self._tickets: raise ValueError("invalid")
            state = self._tickets[ticket]
            if state != "pending": del self._tickets[ticket]
            return state

    def status(self):
        with self._lock:
            return dict(ready=self._ready and not self._failed and not self._closing,
                        failed=self._failed, closing=self._closing, writer_alive=self._thread.is_alive(),
                        pending_tickets=len(self._tickets), journal_id=self._journal_id,
                        path=self._path, attempts=self._attempts, bytes=self._bytes,
                        capacity=self._attempts < self._max_attempts)

    def close(self, timeout=5):
        with self._lock:
            self._closing = True
            self._wake.set()
        self._thread.join(max(0,min(float(timeout),5)))
        with self._lock:
            if self._thread.is_alive(): self._failed = True
            return "failed" if self._failed else "clean"

    def _write(self, stream, raw):
        if self._bytes + len(raw) > self._max_bytes: raise AuditUnavailable()
        if stream.write(raw) != len(raw): raise AuditUnavailable()
        stream.flush()
        self._fsync(stream.fileno())
        with self._lock: self._bytes += len(raw)

    def _record(self, stream, record, raw):
        provenance = (record.xr_session_id, record.command, record.request_id, record.request_sequence,
                      record.server_receive_monotonic_ns, record.server_receive_utc_ns)
        number = record.audit_sequence
        if number == self._attempts + 1:
            if number > self._max_attempts: raise AuditUnavailable()
            if record.phase == "outcome" and record.accepted: raise AuditUnavailable()
            if record.phase == "intent":
                if len(self._intents) >= 34: raise AuditUnavailable()
                self._intents[number] = provenance
            with self._lock: self._attempts = number
        elif record.phase == "outcome" and self._intents.get(number) == provenance:
            del self._intents[number]
        else:
            raise AuditUnavailable()
        self._write(stream, raw)

    def _run(self):
        stream = None
        try:
            self._directory.mkdir(parents=True, exist_ok=True)
            for _ in range(8):
                identity = self._id_factory()
                if type(identity) is not str or not HEX.fullmatch(identity): raise AuditUnavailable()
                path = self._directory / (identity + ".ndjson")
                try: stream = self._opener(path, "xb")
                except FileExistsError: continue
                with self._lock: self._journal_id, self._path = identity, str(path)
                break
            if stream is None: raise AuditUnavailable()
            header = dict(schema=SCHEMA, journal_id=self._journal_id, software_version=self._software_version,
                          clock_domains=["server_monotonic_ns", "server_utc_unix_ns"])
            self._write(stream, json.dumps(header,separators=(",", ":")).encode()+b"\n")
            with self._lock: self._ready = True
            while True:
                try: ticket, record, raw = self._queue.get_nowait()
                except queue.Empty:
                    with self._lock:
                        if self._closing: break
                        self._wake.clear()
                    self._wake.wait(.1)
                    continue
                self._record(stream,record,raw)
                with self._lock: self._tickets[ticket] = "durable"
        except Exception:
            with self._lock: self._failed = True
        finally:
            if stream is not None:
                try: stream.close()
                except Exception:
                    with self._lock: self._failed = True
            with self._lock:
                self._ready = False
                for ticket, state in self._tickets.items():
                    if state == "pending": self._tickets[ticket] = "failed"


def open_command_audit(software_version):
    from .paths import DIAGNOSTIC_DIR
    return CommandAudit(DIAGNOSTIC_DIR / "xr_control", software_version=software_version)
