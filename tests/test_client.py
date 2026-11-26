import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from prompt_switcher.client import ChatResponse, LLMError, chat


class _Handler(BaseHTTPRequestHandler):
    server: "ThreadingHTTPServer"

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.server.received = self.rfile.read(length)
        if self.server.fail:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"server error")
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(
            json.dumps(
                {
                    "model": "llama3.2",
                    "choices": [
                        {"message": {"role": "assistant", "content": "hello there"}}
                    ],
                }
            ).encode()
        )

    def log_message(self, *args):
        pass


class _Fixture:
    url: str
    server: ThreadingHTTPServer


@pytest.fixture
def endpoint():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    server.received = None
    server.fail = False
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    fake = _Fixture()
    fake.url = f"http://127.0.0.1:{server.server_address[1]}"
    fake.server = server
    try:
        yield fake
    finally:
        server.shutdown()
        server.server_close()


def test_chat_sends_system_and_user(endpoint):
    response = chat(endpoint.url, "llama3.2", "system instructions", "say hi")
    assert response.content == "hello there"
    assert response.model == "llama3.2"
    payload = json.loads(endpoint.server.received)
    assert payload["model"] == "llama3.2"
    assert payload["messages"] == [
        {"role": "system", "content": "system instructions"},
        {"role": "user", "content": "say hi"},
    ]


def test_chat_http_error(endpoint):
    endpoint.server.fail = True
    with pytest.raises(LLMError) as exc:
        chat(endpoint.url, "llama3.2", "s", "m")
    assert "HTTP 500" in str(exc.value)


def test_chat_unreachable_endpoint():
    with pytest.raises(LLMError):
        chat("http://127.0.0.1:1", "llama3.2", "s", "m", timeout=2.0)


def test_chat_invalid_json(endpoint, monkeypatch):
    import urllib.request

    real_open = urllib.request.urlopen

    def fake_open(request, timeout=None):
        class FakeResp:
            def read(self):
                return b"{not json"
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
        return FakeResp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_open)
    with pytest.raises(LLMError):
        chat(endpoint.url, "llama3.2", "s", "m")


def test_chat_bad_shape(endpoint, monkeypatch):
    import urllib.request

    def fake_open(request, timeout=None):
        class FakeResp:
            def read(self):
                return b'{"ok": true}'
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
        return FakeResp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_open)
    with pytest.raises(LLMError):
        chat(endpoint.url, "llama3.2", "s", "m")
