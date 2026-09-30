"""Strict operator configuration, secret boundary, and bounded JSON HTTP transport."""
from __future__ import annotations

from dataclasses import dataclass, field
import http.client
import json
import os
import socket
import ssl
import threading
from typing import Any, Mapping
from urllib.parse import urlsplit

from .external_llm_contracts import ConnectorResult, canonical_digest, canonical_json_bytes


CONFIG_SCHEMA = "llm_pda_llm_provider_config_v1"
_CONFIG_KEYS = frozenset({
    "schema", "provider_id", "connector_id", "endpoint", "model", "timeout_s",
    "minimum_interval_s", "max_request_bytes", "max_response_bytes", "credential_ref",
})


@dataclass(frozen=True)
class ProviderConfig:
    provider_id: str
    connector_id: str
    endpoint: str = field(repr=False)
    model: str
    timeout_s: float
    minimum_interval_s: float
    max_request_bytes: int
    max_response_bytes: int
    credential_ref: str = field(repr=False)
    config_digest: str

    def __repr__(self) -> str:
        return (
            "ProviderConfig(provider_id={!r}, connector_id={!r}, model={!r}, "
            "timeout_s={!r}, minimum_interval_s={!r}, config_digest={!r})"
        ).format(
            self.provider_id, self.connector_id, self.model, self.timeout_s,
            self.minimum_interval_s, self.config_digest,
        )

    def redacted_dict(self) -> dict[str, Any]:
        return {
            "schema": CONFIG_SCHEMA, "provider_id": self.provider_id,
            "connector_id": self.connector_id, "model": self.model,
            "timeout_s": self.timeout_s, "minimum_interval_s": self.minimum_interval_s,
            "max_request_bytes": self.max_request_bytes,
            "max_response_bytes": self.max_response_bytes,
            "config_digest": self.config_digest,
        }


def parse_provider_config(raw: Mapping[str, Any]) -> ProviderConfig:
    if not isinstance(raw, Mapping) or set(raw) != _CONFIG_KEYS:
        raise ValueError("Provider config must contain exactly the v1 operator keys.")
    if raw.get("schema") != CONFIG_SCHEMA:
        raise ValueError("Provider config schema is invalid.")
    provider_id = str(raw.get("provider_id", "")).strip()
    connector_id = str(raw.get("connector_id", "")).strip()
    endpoint = str(raw.get("endpoint", "")).strip()
    model = str(raw.get("model", "")).strip()
    credential_ref = str(raw.get("credential_ref", "")).strip()
    if not all((provider_id, connector_id, endpoint, model, credential_ref)):
        raise ValueError("Provider, connector, endpoint, model, and credential reference are required.")
    if any(len(value) > 256 for value in (provider_id, connector_id, model, credential_ref)) or len(endpoint) > 2048:
        raise ValueError("Provider configuration string exceeds its bounded size.")
    if provider_id == "fixed":
        raise ValueError("External provider ID cannot be 'fixed'.")
    if any(marker in key.lower() for key in raw for marker in ("password", "api_key", "token", "secret")):
        raise ValueError("Embedded credential fields are forbidden in operator configuration.")
    parsed = urlsplit(endpoint)
    host = parsed.hostname
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Endpoint user-info, query, and fragment are forbidden.")
    if not host or parsed.path in ("", None):
        raise ValueError("Endpoint must include a host and explicit request path.")
    loopback = host.lower() in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
        raise ValueError("HTTPS is required except for literal loopback QA endpoints.")
    try:
        if any(isinstance(raw[name], bool) for name in (
            "timeout_s", "minimum_interval_s", "max_request_bytes", "max_response_bytes"
        )):
            raise ValueError("Boolean numeric bounds are invalid.")
        timeout_s = float(raw["timeout_s"])
        minimum_interval_s = float(raw["minimum_interval_s"])
        max_request_bytes = int(raw["max_request_bytes"])
        max_response_bytes = int(raw["max_response_bytes"])
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Provider numeric bounds are invalid.") from exc
    if not (0.05 <= timeout_s <= 30.0):
        raise ValueError("Provider timeout must be between 0.05 and 30 seconds.")
    if not (0.001 <= minimum_interval_s <= 3600.0):
        raise ValueError("Minimum request interval must be between 0.001 and 3600 seconds.")
    if not (256 <= max_request_bytes <= 1_000_000):
        raise ValueError("Maximum request size must be between 256 and 1000000 bytes.")
    if not (256 <= max_response_bytes <= 4_000_000):
        raise ValueError("Maximum response size must be between 256 and 4000000 bytes.")
    canonical = {
        "schema": CONFIG_SCHEMA, "provider_id": provider_id, "connector_id": connector_id,
        "endpoint": endpoint, "model": model, "timeout_s": timeout_s,
        "minimum_interval_s": minimum_interval_s, "max_request_bytes": max_request_bytes,
        "max_response_bytes": max_response_bytes, "credential_ref": credential_ref,
    }
    return ProviderConfig(
        provider_id, connector_id, endpoint, model, timeout_s, minimum_interval_s,
        max_request_bytes, max_response_bytes, credential_ref, canonical_digest(canonical),
    )


class EnvironmentSecretProvider:
    """Resolve only explicit environment references; values never appear in errors/repr."""

    def resolve(self, credential_ref: str) -> str:
        reference = str(credential_ref or "").strip()
        name = reference[4:] if reference.startswith("env:") else reference
        if not name or any(char not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_" for char in name):
            raise RuntimeError("Credential reference is invalid.")
        value = os.environ.get(name)
        if not value:
            raise RuntimeError("Credential is unavailable.")
        return value


class JsonHttpConnector:
    """One-request-per-connection stdlib transport with no redirect or retry."""

    CONNECTOR_ID = "json-http-v1"

    def __init__(self, config: ProviderConfig, *, ssl_context=None) -> None:
        self._config = config
        self._ssl_context = ssl_context or ssl.create_default_context()
        self._closed = False
        self._lock = threading.Lock()

    def __repr__(self) -> str:
        return f"JsonHttpConnector(connector_id={self._config.connector_id!r}, closed={self._closed!r})"

    def request(self, request_bytes, *, credential, timeout_s, max_response_bytes):
        with self._lock:
            if self._closed:
                return ConnectorResult(False, error_category="connector_closed")
        payload = bytes(request_bytes)
        if len(payload) > self._config.max_request_bytes:
            return ConnectorResult(False, error_category="request_too_large")
        parsed = urlsplit(self._config.endpoint)
        connection = None
        try:
            if parsed.scheme == "https":
                connection = http.client.HTTPSConnection(
                    parsed.hostname, parsed.port or 443, timeout=float(timeout_s),
                    context=self._ssl_context,
                )
            else:
                connection = http.client.HTTPConnection(
                    parsed.hostname, parsed.port or 80, timeout=float(timeout_s)
                )
            path = parsed.path
            connection.request(
                "POST", path, body=payload,
                headers={
                    "Authorization": "Bearer " + str(credential),
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Content-Length": str(len(payload)),
                },
            )
            response = connection.getresponse()
            if not (200 <= int(response.status) < 300):
                response.read(min(int(max_response_bytes), 4096) + 1)
                category = "redirect_rejected" if 300 <= int(response.status) < 400 else "http_status"
                return ConnectorResult(False, status_code=int(response.status), error_category=category)
            content_type = str(response.getheader("Content-Type") or "").split(";", 1)[0].strip().lower()
            if content_type != "application/json":
                return ConnectorResult(False, status_code=int(response.status), error_category="content_type")
            body = response.read(int(max_response_bytes) + 1)
            if len(body) > int(max_response_bytes):
                return ConnectorResult(False, status_code=int(response.status), error_category="response_too_large")
            try:
                body.decode("utf-8")
            except UnicodeDecodeError:
                return ConnectorResult(False, status_code=int(response.status), error_category="response_utf8")
            return ConnectorResult(True, body, status_code=int(response.status))
        except (TimeoutError, socket.timeout):
            return ConnectorResult(False, error_category="transport_timeout")
        except (OSError, ssl.SSLError, http.client.HTTPException):
            return ConnectorResult(False, error_category="transport_error")
        finally:
            if connection is not None:
                try:
                    connection.close()
                except Exception:
                    pass

    def close(self) -> None:
        with self._lock:
            self._closed = True


def decode_json_object(payload: bytes) -> dict[str, Any]:
    try:
        value = json.loads(
            payload.decode("utf-8"), object_pairs_hook=_reject_duplicate_pairs,
            parse_constant=lambda _value: (_ for _ in ()).throw(ValueError("Non-finite JSON number.")),
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError) as exc:
        raise ValueError("Response is not strict UTF-8 JSON.") from exc
    if not isinstance(value, dict):
        raise ValueError("Response JSON root must be an object.")
    canonical_json_bytes(value)
    return value


def _reject_duplicate_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key.")
        result[key] = value
    return result


__all__ = [
    "CONFIG_SCHEMA", "EnvironmentSecretProvider", "JsonHttpConnector", "ProviderConfig",
    "decode_json_object", "parse_provider_config",
]
