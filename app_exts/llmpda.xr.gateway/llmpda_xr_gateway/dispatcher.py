"""Two bounded queues separating network IO from the authoritative Kit owner."""
from dataclasses import dataclass
import queue
import threading
import time
from .protocol import MUTATIONS, ProtocolError, decode
from .session import Bucket
from .participant import project


@dataclass(frozen=True)
class Work:
    message: object
    generation: int
    received: float
    revision: int


@dataclass(frozen=True)
class Reply:
    generation: int
    wire: str
    close: bool = False


class Dispatcher:
    def __init__(self, host, sessions, *, clock=time.monotonic, journal=None):
        self.host, self.sessions, self.clock = host, sessions, clock
        if host.protocol_version != sessions.protocol_version:
            raise ProtocolError()
        self.incoming, self.outgoing = queue.Queue(32), queue.Queue(32)
        self.lock = threading.RLock()
        self.snapshot = dict(host.snapshot)
        self.participant_observation = host.participant_observation
        self.rate = Bucket(16, 8, clock())
        self.pending = None
        self.closing_generation = None
        self.lifecycle = None
        if sessions.protocol_version >= 3:
            if journal is None: raise ProtocolError("audit_unavailable")
            from .lifecycle import LifecyclePipeline
            self.lifecycle = LifecyclePipeline(self,journal)

    def invalidate(self):
        with self.lock:
            if self.lifecycle is not None:
                self.lifecycle.cancel()
                self.lifecycle.force_close.clear()
            self.sessions.retire()
            self.pending = None
            self.closing_generation = None
            for channel in (self.incoming, self.outgoing):
                for _ in range(32):
                    try:
                        channel.get_nowait()
                    except queue.Empty:
                        break

    def _reply(self, message, generation, payload, *, error=False, close=False):
        try:
            wire = self.sessions.reply(message, generation, payload, error=error)
            self.outgoing.put_nowait(Reply(generation, wire, close))
        except (queue.Full, ProtocolError):
            self.invalidate()
            raise ProtocolError("limit") from None

    def _error(self, message, generation, code):
        if self.sessions.protocol_version >= 2:
            status = project(self.participant_observation, connected=self.sessions.valid(generation),
                             permissions=self.sessions.permissions, version=self.sessions.protocol_version)
            if self.lifecycle is not None and (not self.host.audit_ready or self.host.audit_failed):
                status["startAllowed"] = status["resetAllowed"] = False
                if self.sessions.protocol_version == 4: status["prepareAllowed"] = False
                if status["connected"]: status["reason"] = "not_ready"
            self._reply(message, generation, dict(code=code, host_revision=self.snapshot["host_revision"],
                                                 status=status), error=True)
            return
        self._reply(message, generation, dict(code=code, host_revision=self.snapshot["host_revision"],
                                             state=self.snapshot["state"]), error=True)

    def receive(self, raw, generation=None, *, upgraded_at=None, receive_clock=None):
        message = decode(raw, version=self.sessions.protocol_version)
        with self.lock:
            now = self.clock()
            if generation is not None and generation == self.closing_generation:
                return generation  # The worker must deliver the queued final result, then close.
            if generation is None:
                enrolled = self.sessions.enroll(message, upgraded_at)
                generation = enrolled.generation
                self.rate = Bucket(16, 8, now)
                self.rate.take(1, now)
                payload = dict(version=self.sessions.protocol_version, commands=sorted(self.sessions.permissions),
                               host_revision=self.snapshot["host_revision"])
                if self.sessions.protocol_version == 4:
                    payload["status"] = project(self.participant_observation, connected=True,
                                                permissions=self.sessions.permissions, version=4)
                    if not self.host.audit_ready or self.host.audit_failed:
                        payload["status"].update(startAllowed=False, resetAllowed=False, prepareAllowed=False, reason="not_ready")
                self._reply(message, generation, payload)
                return generation
            if self.lifecycle is not None:
                return self.lifecycle.receive(message,generation,receive_clock)
            if not self.rate.take(1, now):
                self.invalidate()
                raise ProtocolError("limit")
            try:
                self.sessions.accept(message, generation)
            except ProtocolError as exc:
                if exc.code == "unauthorized" and self.sessions.valid(generation):
                    self._error(message, generation, exc.code)
                    return generation
                raise
            try:
                if self.incoming.qsize() + int(self.pending is not None) >= 32:
                    raise queue.Full
                self.incoming.put_nowait(Work(message, generation, now, self.snapshot["host_revision"]))
            except queue.Full:
                self.invalidate()
                raise ProtocolError("limit") from None
            return generation

    def update(self):
        with self.lock:
            if self.lifecycle is not None:
                if self.host.observe(): self.invalidate()
                self.snapshot=dict(self.host.snapshot)
                self.participant_observation=self.host.participant_observation
                self.lifecycle.update()
                return
            if self.closing_generation is not None:
                return
            if self.host.observe():
                self.invalidate()
            self.snapshot = dict(self.host.snapshot)
            self.participant_observation = self.host.participant_observation
            mutations = reads = 0
            for _ in range(5):
                # Inspect only the queue head; preserve request ordering.
                if self.pending is None:
                    try:
                        self.pending = self.incoming.get_nowait()
                    except queue.Empty:
                        pass
                head = self.pending
                if head is None:
                    break
                mutation = head.message.type in MUTATIONS
                if (mutation and mutations == 1) or (not mutation and reads == 4):
                    break
                work, self.pending = self.pending, None
                if not self.sessions.valid(work.generation):
                    continue
                if self.host.observe():
                    self.invalidate()
                    break
                self.snapshot = dict(self.host.snapshot)
                self.participant_observation = self.host.participant_observation
                try:
                    if self.clock() - work.received >= 2:
                        raise ProtocolError("expired")
                    if work.revision != self.host.revision:
                        raise ProtocolError("stale")
                    result = self.host.execute(work.message, session_valid=self.sessions.valid(work.generation),
                                               session_permissions=self.sessions.permissions)
                    self.snapshot = dict(self.host.snapshot)
                    self.participant_observation = self.host.participant_observation
                    close = work.message.type in {"RESET", "ABORT"}
                    self._reply(work.message, work.generation, result, close=close)
                    if close:
                        self.closing_generation = work.generation
                        # Worker sends this correlated result before retiring its session.
                        for _ in range(32):
                            try:
                                self.incoming.get_nowait()
                            except queue.Empty:
                                break
                        break
                except ProtocolError as exc:
                    self.snapshot = dict(self.host.snapshot)
                    self.participant_observation = self.host.participant_observation
                    self._error(work.message, work.generation, exc.code)
                mutations += int(mutation)
                reads += int(not mutation)

    def take_reply(self, generation):
        with self.lock:
            try:
                reply = self.outgoing.get_nowait()
            except queue.Empty:
                return None
            return reply if reply.generation == generation else None

    def must_close(self,generation):
        with self.lock:
            return self.lifecycle is not None and generation in self.lifecycle.force_close

    def shutdown_audit(self, timeout=5):
        with self.lock:
            if self.lifecycle is None: return "clean"
            self.host.observe()
            self.snapshot=dict(self.host.snapshot)
            self.participant_observation=self.host.participant_observation
            return self.lifecycle.shutdown(timeout)
