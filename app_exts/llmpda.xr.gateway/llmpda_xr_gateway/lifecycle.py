"""V3 audit bookkeeping around the existing service; no simulator lifecycle.

Network admission retains immutable provenance. Only owner updates observe or
execute the service. Disk tickets never authorize stale work by themselves.
"""
from collections import deque
from dataclasses import dataclass
import re
import time
from llm_pda_simulator.xr_command_audit import CommandRecord, AuditBusy, AuditUnavailable, SCHEMA, SCHEMA_V2
from .protocol import LIFECYCLE_COMMANDS, MUTATIONS, ProtocolError, lifecycle_commands_for, mutations_for


@dataclass(frozen=True)
class ReceiveClock:
    monotonic_ns: str
    utc_ns: str

    def __post_init__(self):
        if any(type(value) is not str or re.fullmatch(r"[0-9]{1,20}",value) is None
               for value in (self.monotonic_ns,self.utc_ns)):
            raise ProtocolError()

    @classmethod
    def sample(cls): return cls(str(time.monotonic_ns()),str(time.time_ns()))


def resulting_state(observation):
    if not observation.available: return "UNAVAILABLE"
    if observation.coherent:
        if observation.trial == "COMPLETE": return "COMPLETED"
        if observation.trial == "ABORTED": return "ABORTED"
        if observation.runtime == "RUNNING" and observation.logger_active: return "RUNNING"
    if observation.runtime == "FAULTED": return "FAULTED"
    if not observation.coherent: return "UNAVAILABLE"
    if observation.runtime == "ARMED" and observation.trial == "READY": return "READY"
    if observation.trial == "IDLE": return "IDLE"
    return "UNAVAILABLE"


@dataclass
class Attempt:
    message: object
    generation: int
    received: float
    revision: int
    session_id: str
    clocks: ReceiveClock
    number: int
    denial: str | None = None
    phase: str = "new"
    ticket: int | None = None
    receipt: dict | None = None
    reserved: bool = False


@dataclass(frozen=True)
class ReadWork:
    message: object
    generation: int
    received: float
    revision: int


class LifecyclePipeline:
    def __init__(self, dispatcher, journal):
        self.schema = SCHEMA_V2 if dispatcher.sessions.protocol_version == 4 else SCHEMA
        if journal.schema != self.schema:
            raise ProtocolError("audit_unavailable")
        self.dispatcher, self.journal = dispatcher, journal
        self.queue = deque()
        self.attempts = 0
        self.reserved = 0
        self.force_close = set()
        self.failed_records = []  # Bounded by the admitted 34 retained attempts.
        self.failed = False
        self.stopping = False
        self.dropped = 0

    def resources(self):
        state = self.journal.status()
        if state["failed"]: self.failed = True
        host = self.dispatcher.host
        host.audit_failed = self.failed
        host.audit_ready = state["ready"] and state["capacity"] and not self.failed and not self.stopping
        return state

    def receive(self, message, generation, clocks):
        d = self.dispatcher
        if self.stopping or generation in self.force_close or d.closing_generation == generation:
            self.dropped = min(2**53-1,self.dropped+1)
            raise ProtocolError("expired")
        if message.type not in lifecycle_commands_for(d.sessions.protocol_version):
            if not d.rate.take(1,d.clock()):
                self.force_close.add(generation)
                raise ProtocolError("limit")
            try: d.sessions.accept(message,generation)
            except ProtocolError as exc:
                if exc.code=="unauthorized" and d.sessions.valid(generation) and message.session_id==d.sessions.trusted_session(generation) and message.client_id==d.sessions.client_id:
                    d._error(message,generation,exc.code)
                    return generation
                self.force_close.add(generation)
                raise
            if len(self.queue) >= 32:
                self.force_close.add(generation)
                raise ProtocolError("limit")
            self.queue.append(ReadWork(message,generation,d.clock(),d.snapshot["host_revision"]))
            return generation
        session_id = d.sessions.trusted_session(generation)
        if session_id is None: raise ProtocolError("expired")
        if not isinstance(clocks,ReceiveClock): raise ProtocolError()
        state = self.journal.status()
        if self.failed or state["failed"] or not state["capacity"] or self.attempts >= 1024:
            self.force_close.add(generation)
            self.dropped = min(2**53-1,self.dropped+1)
            raise ProtocolError("audit_failed" if self.failed or state["failed"] else "limit")
        overflow = len(self.queue) >= 32
        if overflow and self.reserved >= 2:
            self.force_close.add(generation)
            self.dropped = min(2**53-1,self.dropped+1)
            raise ProtocolError("limit")
        reason = "limit" if overflow else None
        if not d.rate.take(1,d.clock()): reason = reason or "limit"
        try: d.sessions.accept(message,generation)
        except ProtocolError as exc: reason = reason or exc.code
        self.attempts += 1
        work = Attempt(message,generation,int(clocks.monotonic_ns)/1_000_000_000,d.snapshot["host_revision"],session_id,clocks,
                       self.attempts,denial=reason,reserved=overflow)
        self.queue.append(work)
        self.reserved += int(overflow)
        if reason in {"limit","replay","expired"} or message.session_id != session_id or message.client_id != d.sessions.client_id:
            self.force_close.add(generation)
        return generation

    def cancel(self, generation=None, reason="cancelled"):
        retained = deque()
        for work in self.queue:
            if generation is not None and work.generation != generation:
                retained.append(work)
            elif isinstance(work,Attempt):
                if work.receipt is None: work.denial = work.denial or reason
                retained.append(work)
        self.queue = retained

    def _receipt(self, work, accepted, reason):
        d = self.dispatcher
        return dict(command=work.message.type,accepted=accepted,
                    resulting_state=resulting_state(d.host.participant_observation),reason=reason,audit="durable",
                    host_revision=d.host.revision,
                    status=d.host.participant_status(d.sessions.valid(work.generation),d.sessions.permissions))

    def _record(self, work, phase):
        state = self.journal.status()
        receipt = work.receipt
        return CommandRecord(state["journal_id"],work.number,phase,work.session_id,work.message.type,
                             work.message.request_id,work.message.sequence,work.clocks.monotonic_ns,work.clocks.utc_ns,
                             None if phase=="intent" else receipt["accepted"],
                             None if phase=="intent" else receipt["resulting_state"],
                             "pending" if phase=="intent" else receipt["reason"], schema=self.schema)

    def _failed(self, work):
        self.failed = True
        self.dispatcher.host.audit_failed = True
        self.dispatcher.host.audit_ready = False
        if work.receipt is None: work.receipt = self._receipt(work,False,"audit_failed")
        work.receipt = dict(work.receipt,audit="failed",reason="audit_failed")
        work.receipt["status"] = dict(work.receipt["status"],startAllowed=False,resetAllowed=False,reason="not_ready")
        if self.dispatcher.sessions.protocol_version == 4:
            work.receipt["status"]["prepareAllowed"] = False
        self.failed_records.append(work)
        self._deliver(work,close=True)
        # A live client must get the truthful final receipt before socket close.
        # The closing generation refuses additional frames while it is queued.
        if self.dispatcher.sessions.valid(work.generation):
            self.dispatcher.closing_generation = work.generation
        self.queue.popleft()
        self.reserved -= int(work.reserved)

    def _deliver(self, work, close=False):
        d = self.dispatcher
        if d.sessions.valid(work.generation):
            try: d._reply(work.message,work.generation,work.receipt,close=close)
            except ProtocolError: pass  # Outcome remains persisted/retained despite loss of reply.

    def _deny_now(self, work):
        d = self.dispatcher
        if work.denial: return work.denial
        if self.stopping: return "cancelled"
        if not d.sessions.valid(work.generation): return "cancelled"
        if d.clock()-work.received >= 2: return "expired"
        if work.revision != d.host.revision or work.message.payload["host_revision"] != d.host.revision: return "stale"
        if work.message.type not in d.sessions.permissions: return "unauthorized"
        if self.failed: return "audit_failed"
        # A durable intent has already reserved its journal attempt. Exhaustion
        # blocks new admission, not the completion of that last admitted attempt.
        resource_ready = self.journal.status()["ready"] if work.phase=="intent_durable" else d.host.audit_ready
        if not resource_ready: return "audit_unavailable"
        return None

    def update(self, *, draining=False):
        d = self.dispatcher
        self.resources()
        mutations = reads = 0
        for _ in range(34 if draining else 5):
            if not self.queue: break
            work = self.queue[0]
            if not isinstance(work,Attempt):
                if draining:
                    self.queue.popleft(); continue
                mutation = work.message.type in mutations_for(d.sessions.protocol_version)
                if (mutation and mutations) or (not mutation and reads>=4): break
                self.queue.popleft()
                if not d.sessions.valid(work.generation): continue
                try:
                    if d.clock()-work.received>=2: raise ProtocolError("expired")
                    if work.revision != d.host.revision: raise ProtocolError("stale")
                    result=d.host.execute(work.message,session_valid=True,session_permissions=d.sessions.permissions)
                    d.snapshot=dict(d.host.snapshot); d.participant_observation=d.host.participant_observation
                    d._reply(work.message,work.generation,result)
                except ProtocolError as exc: d._error(work.message,work.generation,exc.code)
                mutations+=int(mutation); reads+=int(not mutation)
                continue
            if self.failed:
                self._failed(work); continue
            if work.ticket is not None:
                result = self.journal.poll(work.ticket)
                if result=="pending": break
                work.ticket=None
                if result=="failed": self._failed(work); continue
                if work.phase=="outcome":
                    closing=work.receipt["accepted"] and work.message.type in {"RESET","ABORT"}
                    self._deliver(work,close=closing)
                    self.queue.popleft(); self.reserved-=int(work.reserved)
                    if closing:
                        d.closing_generation=work.generation
                        self.cancel(work.generation)
                    continue
                work.phase="intent_durable"
            if work.phase=="new":
                denial = "cancelled" if draining and work.denial is None else self._deny_now(work)
                if denial:
                    work.receipt=self._receipt(work,False,denial); work.phase="outcome"
                else: work.phase="intent"
            if work.phase=="intent_durable":
                if mutations and not draining: break
                denial = "cancelled" if draining and work.denial is None else self._deny_now(work)
                if denial: work.receipt=self._receipt(work,False,denial)
                else:
                    try:
                        d.host.audit_ready=True  # This attempt holds a durable reservation.
                        d.host.execute(work.message,session_valid=True,session_permissions=d.sessions.permissions,audit_permitted=True)
                        self.resources()
                        work.receipt=self._receipt(work,True,"none")
                    except ProtocolError as exc:
                        self.resources()
                        work.receipt=self._receipt(work,False,exc.code)
                    mutations+=1
                work.phase="outcome"
                d.snapshot=dict(d.host.snapshot); d.participant_observation=d.host.participant_observation
            try:
                state=self.journal.status()
                if not state["ready"]:
                    if state["failed"]: self._failed(work); continue
                    break
                work.ticket=self.journal.submit(self._record(work,work.phase))
            except AuditBusy: break
            except Exception: self._failed(work)
            # Never execute in the same update which submitted intent.
            break

    def shutdown(self, timeout=5):
        self.stopping=True
        self.cancel()
        deadline=time.monotonic()+max(0,min(timeout,5))
        while self.queue and time.monotonic()<deadline:
            self.update(draining=True)
            if self.queue: time.sleep(.005)
        closed=self.journal.close(max(0,deadline-time.monotonic()))
        return "clean" if closed=="clean" and not self.queue and not self.failed_records else "failed"
