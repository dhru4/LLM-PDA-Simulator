"""Optional composition. The editor retains sole ownership of its StudyService."""
import json
import math
import os
from pathlib import Path
import time
import omni.ext
from .dispatcher import Dispatcher
from .host import Bundle, Host
from .protocol import ProtocolError, profile
from .participant import validate_catalog
from .session import Sessions
from .wss import WssServer
from llm_pda_simulator.xr_command_audit import xr_audit_owner_store

_active = None


def load_config(path, *, now=time.time, expected_version=None):
    config_path = Path(path).resolve()
    repo = Path(__file__).resolve().parents[3]
    if config_path.is_relative_to(repo) or config_path.stat().st_size > 1024 * 1024:
        raise ProtocolError()
    value = json.loads(config_path.read_text(encoding="utf-8"))
    required = {"address", "port", "authority", "origins", "certificate", "private_key",
                "client_id", "permissions", "grant", "grant_expires_at", "catalog", "lan_approved"}
    if type(value) is not dict or set(value) not in (required, required | {"protocol_version"}):
        raise ProtocolError()
    version = profile(value.get("protocol_version", 1))
    if expected_version is None:
        if version not in (1, 2): raise ProtocolError()
    elif type(expected_version) is not int or expected_version not in (3, 4) or version != expected_version:
        raise ProtocolError()
    expiry = value["grant_expires_at"]
    if type(expiry) not in (float, int) or not math.isfinite(expiry) or not 0 < expiry - now() <= 900:
        raise ProtocolError("expired")
    if type(value["port"]) is not int or not 1 <= value["port"] <= 65535 or type(value["lan_approved"]) is not bool:
        raise ProtocolError()
    if type(value["catalog"]) is not list or len(value["catalog"]) > 64:
        raise ProtocolError()
    for name in ("certificate", "private_key"):
        local = Path(value[name]).resolve()
        if not local.is_absolute() or local.is_relative_to(repo) or not local.is_file():
            raise ProtocolError()
    return value


class GatewayOwner:
    """Injectable local lifecycle owner; only update() may observe the simulator."""
    def __init__(self, config, accessor, subscribe, *, server_factory=WssServer, audit_factory=None,
                 ownership_store=None):
        self.subscription = self.server = None
        self.closed = False
        self.dispatcher = self.journal = None
        self._claim = None
        self._cleanup_failed = False
        self.ownership_store = ownership_store if ownership_store is not None else xr_audit_owner_store()
        if self.ownership_store.status().busy:
            raise ProtocolError("busy")
        version = profile(config.get("protocol_version", 1))
        self.host = Host(accessor, protocol_version=version)
        self.catalog = tuple(Bundle.from_local(x) for x in config["catalog"])
        if version >= 2:
            validate_catalog(self.catalog)
        self.permissions = frozenset(config["permissions"])
        self.sessions = Sessions(config["grant"], config["client_id"], self.permissions, protocol_version=version)
        # Convert the absolute private-config deadline to this process's monotonic clock.
        self.sessions.born -= max(0, 900 - (config["grant_expires_at"] - time.time()))
        try:
            if version >= 3:
                self._claim = self.ownership_store.claim(self)
                if audit_factory is None:
                    from llm_pda_simulator.study_service import StudyService
                    audit_factory = StudyService.open_xr_command_audit
                try:
                    self.journal = audit_factory(schema="llmpda_xr_command_audit_v2") if version == 4 else audit_factory()
                except Exception:
                    # A failed factory cannot prove it returned all its resources.
                    self._cleanup_failed = True
                    raise
            self.dispatcher = Dispatcher(self.host, self.sessions, journal=self.journal)
            self.server = server_factory(self.dispatcher, protocol_version=version, **{name: config[name] for name in
                ("address", "port", "authority", "origins", "certificate", "private_key", "lan_approved")})
            self.server.start()
            self.subscription = subscribe(self.update)
            if self.subscription is None:
                raise ProtocolError("unavailable")
        except Exception:
            try:
                self.shutdown()
            except Exception:
                global _active
                _active = self
                raise ProtocolError("busy") from None
            raise ProtocolError("unavailable") from None

    def update(self, *_):
        if self.closed:
            return
        try:
            service, stage = self.host.accessor()
            if service is not None and stage is not None and (service is not self.host.service or stage is not self.host.stage):
                self.dispatcher.invalidate()
                self.host.bind_host(service, stage, self.catalog,
                                    lambda bundle: json.loads(bundle.context_json),
                                    lambda: self.permissions)
            self.dispatcher.update()
        except Exception:
            self.dispatcher.invalidate()

    def shutdown(self):
        self.closed = True
        failure = self._cleanup_failed
        try:
            if self.subscription is not None:
                self.subscription.unsubscribe()
                self.subscription = None
        except Exception:
            failure = True
        if self.dispatcher is not None and self.dispatcher.lifecycle is not None:
            with self.dispatcher.lock: self.dispatcher.lifecycle.stopping = True
        try:
            if self.server is not None: self.server.shutdown()
        except Exception:
            failure = True
        finally:
            self.sessions.close()
            try:
                if self.dispatcher is not None:
                    if self.dispatcher.shutdown_audit(5) != "clean": failure = True
                elif self.journal is not None:
                    if self.journal.close(5) != "clean": failure = True
                if self.journal is not None:
                    status = self.journal.status()
                    if status["failed"] or status["writer_alive"] or status["pending_tickets"]:
                        failure = True
            except Exception:
                failure = True
        if self._claim is not None:
            if self.ownership_store.complete(self, self._claim, clean=not failure):
                self._claim = None
            else:
                failure = True
        self._cleanup_failed = failure
        if failure: raise ProtocolError("busy")


class GatewayExtension(omni.ext.IExt):
    def on_startup(self, ext_id):
        global _active
        self.owner = None
        self.failure_code = None
        if _active is not None:
            self.failure_code = "busy"
            return
        private_path = os.environ.get("LLMPDA_XR_GATEWAY_CONFIG")
        if not private_path:
            return
        try:
            if xr_audit_owner_store().status().busy:
                raise ProtocolError("busy")
            import omni.kit.app
            from llm_pda_simulator.extension import get_existing_study_service
            marker = os.environ.get("LLMPDA_XR_CONTROL_VERSION")
            if marker is None:
                config = load_config(private_path)
            elif marker == "3":
                config = load_config(private_path, expected_version=3)
            elif marker == "4":
                config = load_config(private_path, expected_version=4)
            else:
                raise ProtocolError()
            # Mutate only after the manager's ordinary update callback. A RESET
            # here cannot be followed by another manager tick in the same frame
            # while Kit is still applying the deferred timeline stop.
            stream = omni.kit.app.get_app().get_post_update_event_stream()
            self.owner = GatewayOwner(config, get_existing_study_service,
                                      lambda callback: stream.create_subscription_to_pop(callback, name="llmpda.xr.gateway"))
            _active = self.owner
            config.clear()
        except ProtocolError as exc:
            self.failure_code = "busy" if exc.code == "busy" else "unavailable"
        except Exception:
            self.failure_code = "unavailable"

    def on_shutdown(self):
        global _active
        if self.owner is not None:
            try:
                self.owner.shutdown()
            except Exception:
                # Retain ownership to prevent replacement while resources survive.
                self.failure_code = "busy"
                return
            if _active is self.owner:
                _active = None
            self.owner = None
