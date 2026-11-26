import io
import sys

import pytest

from prompt_switcher import cli
from prompt_switcher.client import ChatResponse


def _install_store(tmp_path, monkeypatch):
    from prompt_switcher.store import PromptStore

    store = PromptStore(tmp_path)
    monkeypatch.setattr(cli, "PromptStore", lambda: store)
    return store


def test_add_from_stdin(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    monkeypatch.setattr(sys, "stdin", io.StringIO("system prompt text"))
    assert cli.main(["add", "coding"]) == 0
    assert "saved prompt 'coding'" in capsys.readouterr().out
    assert store.read("coding") == "system prompt text"


def test_add_from_file(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    source = tmp_path / "notes.txt"
    source.write_text("from file", encoding="utf-8")
    assert cli.main(["add", "writing", str(source)]) == 0
    assert store.read("writing") == "from file"


def test_list_show_switch_current(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    store.add("a", "alpha")
    store.add("b", "beta")

    assert cli.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "a" in out and "b" in out

    assert cli.main(["show", "a"]) == 0
    assert capsys.readouterr().out == "alpha\n"

    assert cli.main(["switch", "b"]) == 0
    capsys.readouterr()
    assert store.current() == "b"

    assert cli.main(["current"]) == 0
    assert capsys.readouterr().out.strip() == "b"


def test_list_marks_current_in_output(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    store.add("a", "alpha")
    store.add("b", "beta")
    store.switch("a")

    assert cli.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "a" in out and "b" in out
    # the current prompt is marked with a trailing " *"
    assert "a *" in out


def test_versions(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    store.add("p", "one")
    store.add("p", "two")

    assert cli.main(["versions", "p"]) == 0
    out = capsys.readouterr().out
    assert "1" in out


def test_apply_uses_current(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    store.add("a", "alpha")
    store.switch("a")

    assert cli.main(["apply"]) == 0
    assert capsys.readouterr().out == "alpha\n"

    assert cli.main(["apply", "a"]) == 0
    assert capsys.readouterr().out == "alpha\n"


def test_apply_no_current(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    assert cli.main(["apply"]) == 1
    assert "no current prompt" in capsys.readouterr().err


def test_endpoint_and_model(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    monkeypatch.setattr(cli, "get_endpoint", lambda: "http://old.example/v1")
    monkeypatch.setattr(cli, "set_endpoint", lambda url: None)
    monkeypatch.setattr(cli, "get_model", lambda: "old-model")
    monkeypatch.setattr(cli, "set_model", lambda model: None)

    assert cli.main(["endpoint"]) == 0
    assert capsys.readouterr().out.strip() == "http://old.example/v1"

    assert cli.main(["endpoint", "http://new.example/v1"]) == 0
    assert capsys.readouterr().out.strip() == "endpoint set to http://new.example/v1"

    assert cli.main(["model"]) == 0
    assert capsys.readouterr().out.strip() == "old-model"

    assert cli.main(["model", "mistral"]) == 0
    assert capsys.readouterr().out.strip() == "model set to mistral"


def test_run_uses_mock_endpoint(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    store.add("coding", "You are a coding assistant.")
    store.switch("coding")

    captured = {}

    def fake_chat(endpoint, model, system_prompt, user_message, timeout=60.0):
        captured["endpoint"] = endpoint
        captured["model"] = model
        captured["system"] = system_prompt
        captured["user"] = user_message
        return ChatResponse(content="decorators wrap functions", model=model, raw={})

    monkeypatch.setattr(cli, "chat", fake_chat)
    monkeypatch.setattr(cli, "get_endpoint", lambda: "http://localhost:11434/v1")
    monkeypatch.setattr(cli, "get_model", lambda: "llama3.2")

    assert cli.main(["run", "--prompt", "coding", "Explain decorators."]) == 0
    assert capsys.readouterr().out == "decorators wrap functions\n"
    assert captured["endpoint"] == "http://localhost:11434/v1"
    assert captured["model"] == "llama3.2"
    assert captured["system"] == "You are a coding assistant."
    assert captured["user"] == "Explain decorators."


def test_run_overrides(tmp_path, monkeypatch):
    store = _install_store(tmp_path, monkeypatch)
    store.add("coding", "system")

    def fake_chat(endpoint, model, system_prompt, user_message, timeout=60.0):
        return ChatResponse(content="ok", model=model, raw={})

    monkeypatch.setattr(cli, "chat", fake_chat)
    monkeypatch.setattr(cli, "get_endpoint", lambda: "http://localhost:11434/v1")
    monkeypatch.setattr(cli, "get_model", lambda: "llama3.2")

    assert cli.main(["run", "--prompt", "coding", "--endpoint", "http://other:1/v1", "--model", "mistral", "hi"]) == 0


def test_run_no_current(tmp_path, monkeypatch, capsys):
    store = _install_store(tmp_path, monkeypatch)
    assert cli.main(["run", "hi"]) == 1
    assert "no current prompt" in capsys.readouterr().err


def test_missing_command_exits_nonzero(tmp_path, monkeypatch):
    _install_store(tmp_path, monkeypatch)
    with pytest.raises(SystemExit) as exc:
        cli.main([])
    assert exc.value.code == 2
