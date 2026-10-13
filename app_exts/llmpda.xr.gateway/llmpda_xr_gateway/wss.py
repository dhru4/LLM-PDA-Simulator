"""Pinned public websockets Sans-I/O over bounded stdlib TLS workers."""
import logging
import queue
import socket
import ssl
import threading
import time
from urllib.parse import urlsplit
from .protocol import ProtocolError, profile
from .session import Bucket

SUBPROTOCOL = "llmpda.xr.control.v1"


def subprotocol(version=1):
    return "llmpda.xr.control.v" + str(profile(version))


def quiet_logger():
    # Dedicated unattached logger: even DEBUG cannot expose frames, headers or grants.
    logger = logging.Logger("llmpda.xr.gateway.silent", level=logging.CRITICAL + 1)
    logger.addHandler(logging.NullHandler())
    logger.propagate = False
    return logger


def server_protocol(origins, version=1):
    import websockets
    if websockets.__version__ != "12.0":
        raise ProtocolError("unavailable")
    from websockets.server import ServerProtocol
    return ServerProtocol(origins=list(origins), subprotocols=[subprotocol(version)],
                          extensions=[], max_size=2048, logger=quiet_logger())


class HeaderGuard:
    def __init__(self):
        self.data = bytearray()

    def feed(self, chunk):
        self.data.extend(chunk)
        end = self.data.find(b"\r\n\r\n")
        head = self.data if end < 0 else self.data[:end + 4]
        lines = head.split(b"\r\n")
        if len(head) > 8192 or any(len(line) > 4096 for line in lines) or len(lines) > 35:
            raise ProtocolError("limit")
        if end < 0:
            return None
        if len(lines[1:-2]) > 32:
            raise ProtocolError("limit")
        result = bytes(self.data)
        self.data.clear()
        return result


def validate_upgrade(request, authority, origins, version=1):
    if request.path != "/xr-control":
        raise ProtocolError()
    for name, allowed in (("Host", {authority}), ("Origin", set(origins)),
                          ("Sec-WebSocket-Protocol", {subprotocol(version)})):
        values = request.headers.get_all(name)
        if len(values) != 1 or values[0] not in allowed:
            raise ProtocolError("unauthorized")
    # The browser offers this by default. V4 may decline this exact offer;
    # server_protocol always uses extensions=[], never enabling compression.
    offered = request.headers.get_all("Sec-WebSocket-Extensions")
    if offered and not (version == 4 and offered == ["permessage-deflate; client_max_window_bits"]):
        raise ProtocolError()


class WssServer:
    def __init__(self, dispatcher, *, address="127.0.0.1", port, authority, origins,
                 certificate, private_key, lan_approved=False, clock=time.monotonic, protocol_version=1):
        self.protocol_version = profile(protocol_version)
        if dispatcher.sessions.protocol_version != self.protocol_version:
            raise ProtocolError()
        if address not in {"127.0.0.1", "::1"} and not lan_approved:
            raise ProtocolError("unauthorized")
        if not origins or len(origins) > 8:
            raise ProtocolError()
        for origin in origins:
            url = urlsplit(origin)
            if (url.scheme != "https" or not url.hostname or url.username or url.password or
                    url.path or url.query or url.fragment or "*" in origin):
                raise ProtocolError()
        self.dispatcher, self.clock = dispatcher, clock
        self.address, self.port, self.authority, self.origins = address, port, authority, tuple(origins)
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.context.minimum_version = ssl.TLSVersion.TLSv1_2
        self.context.load_cert_chain(certificate, private_key)
        server_protocol(self.origins, self.protocol_version)  # Fail before acquiring resources on dependency mismatch.
        self.stop = threading.Event()
        self.lock = threading.RLock()
        self.slots = threading.BoundedSemaphore(2)
        self.workers = set()
        self.sockets = set()
        self.listener = self.acceptor = None
        self.admission = Bucket(16, 4, clock())
        self.counts = {"accepted": 0, "rejected": 0, "closed": 0}
        self.socket_buffers = None

    def _count(self, key):
        with self.lock:
            self.counts[key] = min(2**53 - 1, self.counts[key] + 1)

    def start(self):
        if self.listener is not None or self.workers or self.stop.is_set():
            raise ProtocolError("busy")
        listener = socket.socket(socket.AF_INET6 if ":" in self.address else socket.AF_INET, socket.SOCK_STREAM)
        self.listener = listener
        try:
            # No reuse flags: a live previous owner must prevent replacement.
            listener.bind((self.address, self.port))
            self.port = listener.getsockname()[1]
            listener.listen(4)
            listener.settimeout(.1)
            self.acceptor = threading.Thread(target=self._accept, name="xr-wss-accept", daemon=True)
            self.acceptor.start()
        except Exception:
            self.shutdown()
            raise ProtocolError("unavailable") from None

    def _accept(self):
        while not self.stop.is_set():
            try:
                raw, _ = self.listener.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            if not self.admission.take(1, self.clock()) or not self.slots.acquire(blocking=False):
                self._count("rejected")
                raw.close()
                continue
            with self.lock:
                if self.stop.is_set():
                    raw.close()
                    self.slots.release()
                    break
                self.sockets.add(raw)
                worker = threading.Thread(target=self._worker, args=(raw,), name="xr-wss-client", daemon=True)
                self.workers.add(worker)
                worker.start()
            self._count("accepted")

    def _flush(self, sock, protocol):
        output = protocol.data_to_send()
        if len(output) > 10 or sum(map(len, output)) > 8192:
            raise ProtocolError("limit")
        sock.settimeout(1)
        for data in output:
            if data:
                sock.sendall(data)
        sock.settimeout(.1)

    def _worker(self, raw):
        from websockets.frames import Frame, OP_TEXT
        from websockets.http11 import Request
        from websockets.protocol import OPEN
        sock, generation = raw, None
        try:
            raw.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8192)
            raw.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 8192)
            self.socket_buffers = (raw.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF),
                                   raw.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF))
            raw.settimeout(3)
            sock = self.context.wrap_socket(raw, server_side=True, do_handshake_on_connect=False)
            with self.lock:
                self.sockets.discard(raw)
                self.sockets.add(sock)
            sock.do_handshake()  # Socket timeout bounds the entire stdlib handshake.
            tls_at = self.clock()
            sock.settimeout(.1)
            protocol = server_protocol(self.origins, self.protocol_version)
            guard, upgraded = HeaderGuard(), None
            frame_started = None
            pending_frame_bytes = 0
            last_receive = tls_at
            byte_rate, frame_rate = Bucket(16384, 8192, tls_at), Bucket(32, 8, tls_at)
            while not self.stop.is_set():
                now = self.clock()
                if ((upgraded is None and now - tls_at >= 3) or
                        (upgraded is not None and generation is None and now - upgraded >= 3) or
                        (frame_started is not None and now - frame_started >= 2) or now - last_receive >= 30):
                    raise ProtocolError("expired")
                if generation is not None:
                    if self.dispatcher.must_close(generation):
                        break
                    if not self.dispatcher.sessions.valid(generation):
                        break
                    # Bounded output work per receive iteration.
                    for _ in range(5):
                        reply = self.dispatcher.take_reply(generation)
                        if reply is None:
                            break
                        protocol.send_text(reply.wire.encode("utf-8"))
                        self._flush(sock, protocol)
                        if reply.close:
                            protocol.send_close(1000, "")
                            self._flush(sock, protocol)
                            return
                try:
                    chunk = sock.recv(2048)
                    received_ns = (str(time.monotonic_ns()),str(time.time_ns())) if self.protocol_version in (3,4) else None
                    # Sample the final chunk before parsing/session/queue work.
                    # Complete text frames in this chunk share this receive sample.
                    receive_clock = None
                    if self.protocol_version in (3,4):
                        from .lifecycle import ReceiveClock
                        receive_clock = ReceiveClock(*received_ns)
                except socket.timeout:
                    continue
                if not chunk:
                    protocol.receive_eof()
                    break
                now = self.clock()
                last_receive = now
                if not byte_rate.take(len(chunk), now):
                    raise ProtocolError("limit")
                if upgraded is None:
                    chunk = guard.feed(chunk)
                    if chunk is None:
                        continue
                    frame_bytes = len(chunk) - (chunk.find(b"\r\n\r\n") + 4)
                    pending_frame_bytes += frame_bytes
                    if frame_bytes:
                        frame_started = now
                elif frame_started is None:
                    frame_started = now
                    pending_frame_bytes += len(chunk)
                else:
                    pending_frame_bytes += len(chunk)
                protocol.receive_data(chunk)
                events = protocol.events_received()
                frames = [event for event in events if isinstance(event, Frame)]
                if len(frames) > 8 or not frame_rate.take(len(frames), now):
                    raise ProtocolError("limit")
                for event in events:
                    if isinstance(event, Request):
                        validate_upgrade(event, self.authority, self.origins, self.protocol_version)
                        response = protocol.accept(event)
                        protocol.send_response(response)
                        if response.status_code != 101:
                            raise ProtocolError()
                        upgraded = now
                    elif isinstance(event, Frame):
                        length = len(event.data)
                        pending_frame_bytes -= length + 6 + (2 if length >= 126 and length < 65536 else 8 if length >= 65536 else 0)
                        if pending_frame_bytes <= 0:
                            frame_started = None
                            pending_frame_bytes = 0
                        if not event.fin or event.opcode.value in {0, 2}:
                            raise ProtocolError()
                        if event.opcode == OP_TEXT:
                            generation = self.dispatcher.receive(bytes(event.data), generation,
                                                                 upgraded_at=upgraded,receive_clock=receive_clock)
                            if self.dispatcher.must_close(generation):
                                raise ProtocolError("rejected")
                self._flush(sock, protocol)
                if upgraded is not None and protocol.state != OPEN:
                    break
                # Conservatively start the assembly deadline after every read. A
                # complete frame clears it above; next partial data starts a new one.
                if pending_frame_bytes and upgraded is not None and frame_started is None:
                    frame_started = now
        except Exception:
            # No exception text/headers/frames/identities enter logs or telemetry.
            self._count("rejected")
        finally:
            if generation is not None:
                with self.dispatcher.lock:
                    current = self.dispatcher.sessions.current
                    if current is not None and current.generation == generation:
                        self.dispatcher.invalidate()
            try:
                sock.close()
            finally:
                raw.close()
                with self.lock:
                    self.sockets.discard(sock)
                    self.sockets.discard(raw)
                    self.workers.discard(threading.current_thread())
                self.slots.release()
                self._count("closed")

    def shutdown(self):
        self.stop.set()
        deadline = self.clock() + 5
        listener = self.listener
        if listener:
            listener.close()
        with self.lock:
            sockets = tuple(self.sockets)
        for sock in sockets:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            sock.close()
        for thread in ([self.acceptor] if self.acceptor else []) + list(self.workers):
            if thread is not threading.current_thread():
                thread.join(max(0, deadline - self.clock()))
        self.dispatcher.invalidate()
        self.dispatcher.sessions.close()
        if (self.acceptor and self.acceptor.is_alive()) or self.workers:
            raise ProtocolError("busy")
        self.listener = self.acceptor = None
