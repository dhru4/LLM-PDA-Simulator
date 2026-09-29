import socket
import unittest
from unittest.mock import patch

from _bootstrap import import_pure

m = import_pure("external_llm_connector")


def config(**updates):
    value = {
        "schema": m.CONFIG_SCHEMA, "provider_id": "external.test", "connector_id": "json-http-v1",
        "endpoint": "https://gateway.invalid/v1/decision", "model": "approved-fixture",
        "timeout_s": 0.2, "minimum_interval_s": 0.001,
        "max_request_bytes": 4096, "max_response_bytes": 4096,
        "credential_ref": "env:LLM_PDA_TEST_KEY",
    }
    value.update(updates)
    return value


class FakeResponse:
    def __init__(self, status=200, body=b"{}", content_type="application/json"):
        self.status = status
        self._body = body
        self._content_type = content_type

    def getheader(self, name):
        return self._content_type if name == "Content-Type" else None

    def read(self, _size=-1):
        return self._body


class FakeConnection:
    response = FakeResponse()
    raise_on_request = None
    last_headers = None
    close_count = 0

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs

    def request(self, method, path, body=None, headers=None):
        type(self).last_headers = dict(headers or {})
        if type(self).raise_on_request:
            raise type(self).raise_on_request

    def getresponse(self):
        return type(self).response

    def close(self):
        type(self).close_count += 1


class ExternalLLMConnectorTests(unittest.TestCase):
    def setUp(self):
        FakeConnection.response = FakeResponse()
        FakeConnection.raise_on_request = None
        FakeConnection.last_headers = None
        FakeConnection.close_count = 0

    def test_config_rejects_credentialed_query_remote_http_and_invalid_bounds(self):
        for endpoint in (
            "https://user:pass@gateway.invalid/v1", "https://gateway.invalid/v1?q=x",
            "http://gateway.invalid/v1",
        ):
            with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                m.parse_provider_config(config(endpoint=endpoint))
        with self.assertRaises(ValueError):
            m.parse_provider_config(config(timeout_s=0))
        with self.assertRaises(ValueError):
            m.parse_provider_config({**config(), "api_key": "CANARY"})
        loopback = m.parse_provider_config(config(endpoint="http://127.0.0.1:8080/decision"))
        self.assertEqual(loopback.provider_id, "external.test")

    def test_config_and_connector_repr_do_not_expose_endpoint_or_reference(self):
        parsed = m.parse_provider_config(config())
        connector = m.JsonHttpConnector(parsed)
        for text in (repr(parsed), repr(connector), str(parsed.redacted_dict())):
            self.assertNotIn("gateway.invalid", text)
            self.assertNotIn("LLM_PDA_TEST_KEY", text)
        connector.close()

    @patch.object(m.http.client, "HTTPSConnection", FakeConnection)
    def test_success_uses_credential_only_in_header_and_closes(self):
        parsed = m.parse_provider_config(config())
        connector = m.JsonHttpConnector(parsed)
        result = connector.request(b"{}", credential="CANARY-SECRET", timeout_s=0.2, max_response_bytes=4096)
        self.assertTrue(result.ok)
        self.assertEqual(FakeConnection.last_headers["Authorization"], "Bearer CANARY-SECRET")
        self.assertNotIn(b"CANARY-SECRET", result.response_bytes)
        self.assertEqual(FakeConnection.close_count, 1)
        connector.close()
        closed = connector.request(b"{}", credential="CANARY-SECRET", timeout_s=0.2, max_response_bytes=4096)
        self.assertEqual(closed.error_category, "connector_closed")

    @patch.object(m.http.client, "HTTPSConnection", FakeConnection)
    def test_status_content_size_utf8_and_timeout_are_sanitized(self):
        parsed = m.parse_provider_config(config())
        connector = m.JsonHttpConnector(parsed)
        cases = (
            (FakeResponse(302), None, "redirect_rejected"),
            (FakeResponse(500), None, "http_status"),
            (FakeResponse(200, b"x", "text/plain"), None, "content_type"),
            (FakeResponse(200, b"x" * 20), None, "response_too_large"),
            (FakeResponse(200, b"\xff"), None, "response_utf8"),
            (FakeResponse(), socket.timeout("CANARY-SECRET"), "transport_timeout"),
        )
        for response, raised, expected in cases:
            FakeConnection.response = response
            FakeConnection.raise_on_request = raised
            result = connector.request(b"{}", credential="CANARY-SECRET", timeout_s=0.2, max_response_bytes=8)
            self.assertFalse(result.ok)
            self.assertEqual(result.error_category, expected)
            self.assertNotIn("CANARY", repr(result))
        connector.close()

    def test_environment_resolver_errors_are_secret_safe(self):
        resolver = m.EnvironmentSecretProvider()
        with self.assertRaisesRegex(RuntimeError, "unavailable") as caught:
            resolver.resolve("env:LLM_PDA_DEFINITELY_MISSING")
        self.assertNotIn("LLM_PDA_DEFINITELY_MISSING", str(caught.exception))

    def test_json_decoder_rejects_malformed_duplicate_nonfinite_and_deep_content(self):
        deep = "0"
        for _ in range(20):
            deep = '{"x":' + deep + "}"
        for payload in (
            b'{"x":', b'{"x":1,"x":2}', b'{"x":NaN}', deep.encode("utf-8"),
        ):
            with self.subTest(payload=payload[:30]), self.assertRaises(ValueError):
                m.decode_json_object(payload)


if __name__ == "__main__":
    unittest.main()
