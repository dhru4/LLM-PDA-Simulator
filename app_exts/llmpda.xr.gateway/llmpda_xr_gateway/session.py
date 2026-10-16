"""Bounded enrollment and replay ownership; contains no runtime references."""
import hmac
import secrets
import threading
import time
from dataclasses import dataclass, field
from .protocol import COMMANDS, GRANT, ID, ProtocolError, matches, encode, profile, commands_for


class Bucket:
    def __init__(self, rate, burst, now):
        self.rate, self.burst, self.tokens, self.at = rate, burst, float(burst), now

    def take(self, count, now):
        self.tokens = min(self.burst, self.tokens + max(0, now - self.at) * self.rate)
        self.at = now
        if count > self.tokens:
            return False
        self.tokens -= count
        return True


@dataclass
class Enrollment:
    session_id: str
    generation: int
    born: float
    sequence: int = 1
    host_sequence: int = 0
    ids: set = field(default_factory=set)
    protocol_version: int = 1


class Sessions:
    def __init__(self, grant, client_id, permissions, *, clock=time.monotonic, protocol_version=1):
        self.protocol_version = profile(protocol_version)
        if not matches(GRANT, grant) or not matches(ID, client_id) or not set(permissions) <= commands_for(self.protocol_version):
            raise ProtocolError()
        self.clock, self.grant, self.client_id = clock, grant, client_id
        self.permissions = frozenset(permissions)
        self.born = clock()
        self.generation = 0
        self.current = None
        self.nonces = set()
        self.lock = threading.RLock()

    def enroll(self, message, upgraded_at):
        with self.lock:
            now = self.clock()
            if message.version != self.protocol_version:
                raise ProtocolError()
            if now - upgraded_at >= 3 or now - self.born >= 900 or not self.grant:
                raise ProtocolError("expired")
            if message.type != "hello" or message.client_id != self.client_id or not hmac.compare_digest(message.payload["grant"], self.grant):
                raise ProtocolError("unauthorized")
            if self.current is not None:
                raise ProtocolError("busy")
            nonce = message.payload["client_nonce"]
            if nonce in self.nonces:
                raise ProtocolError("replay")
            if len(self.nonces) >= 32:
                raise ProtocolError("limit")
            self.nonces.add(nonce)
            self.generation += 1
            self.current = Enrollment(secrets.token_hex(16), self.generation, now,
                                      ids={message.request_id}, protocol_version=self.protocol_version)
            return self.current

    def valid(self, generation):
        with self.lock:
            return (self.current is not None and self.current.generation == generation and
                    self.clock() - self.current.born < 900 and self.clock() - self.born < 900)

    def trusted_session(self, generation):
        """Connection enrollment provenance, never a browser-claimed identity."""
        with self.lock:
            return self.current.session_id if self.current is not None and self.current.generation == generation else None

    def accept(self, message, generation):
        with self.lock:
            if not self.valid(generation):
                raise ProtocolError("expired")
            session = self.current
            if message.version != self.protocol_version or session.protocol_version != self.protocol_version:
                raise ProtocolError()
            if message.client_id != self.client_id or message.session_id != session.session_id:
                raise ProtocolError("unauthorized")
            if message.type == "hello" or message.sequence <= session.sequence or message.request_id in session.ids:
                raise ProtocolError("replay")
            if len(session.ids) >= 256:
                raise ProtocolError("limit")
            session.ids.add(message.request_id)
            session.sequence = message.sequence
            if message.type not in self.permissions:
                raise ProtocolError("unauthorized")

    def reply(self, message, generation, payload, *, error=False):
        with self.lock:
            if not self.valid(generation):
                raise ProtocolError("expired")
            if message.version != self.protocol_version:
                raise ProtocolError()
            self.current.host_sequence += 1
            return encode("error" if error else "result", self.client_id, self.current.session_id,
                          message.request_id, self.current.host_sequence, payload, version=self.protocol_version)

    def retire(self, generation=None):
        with self.lock:
            if generation is None or (self.current and self.current.generation == generation):
                self.current = None
                self.generation += 1

    def close(self):
        with self.lock:
            self.retire()
            self.grant = ""
            self.nonces.clear()
