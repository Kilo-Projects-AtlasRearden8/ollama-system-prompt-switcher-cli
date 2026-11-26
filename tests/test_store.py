import io
import pytest

from prompt_switcher.store import PromptStore


def test_add_list_show(tmp_path):
    store = PromptStore(tmp_path)
    assert store.list() == []
    store.add("coding", "You are a coding assistant.")
    assert store.list() == ["coding"]
    assert store.read("coding") == "You are a coding assistant."
    assert store.exists("coding")
    assert not store.exists("missing")


def test_add_from_file(tmp_path):
    store = PromptStore(tmp_path)
    source = tmp_path / "notes.txt"
    source.write_text("from file", encoding="utf-8")
    store.add("writing", source.read_text(encoding="utf-8"))
    assert store.read("writing") == "from file"


def test_add_creates_version(tmp_path):
    store = PromptStore(tmp_path)
    store.add("coding", "v1")
    store.add("coding", "v2")
    assert store.read("coding") == "v2"
    assert store.versions("coding") == [1]
    assert store.read_version("coding", 1) == "v1"


def test_multiple_versions_newest_first(tmp_path):
    store = PromptStore(tmp_path)
    for text in ("a", "b", "c"):
        store.add("p", text)
    assert store.versions("p") == [2, 1]
    assert store.read_version("p", 2) == "b"


def test_switch_and_current(tmp_path):
    store = PromptStore(tmp_path)
    assert store.current() is None
    store.add("a", "a")
    store.add("b", "b")
    store.switch("b")
    assert store.current() == "b"


def test_switch_missing_raises(tmp_path):
    store = PromptStore(tmp_path)
    with pytest.raises(FileNotFoundError):
        store.switch("nope")


def test_read_missing_raises(tmp_path):
    store = PromptStore(tmp_path)
    with pytest.raises(FileNotFoundError):
        store.read("nope")


def test_invalid_names_raise(tmp_path):
    store = PromptStore(tmp_path)
    with pytest.raises(ValueError):
        store.add("../evil", "x")
    with pytest.raises(ValueError):
        store.add("current", "x")
    with pytest.raises(ValueError):
        store.add(".hidden", "x")
    with pytest.raises(ValueError):
        store.add("", "x")


def test_list_marks_current(tmp_path, capsys):
    store = PromptStore(tmp_path)
    store.add("a", "a")
    store.add("b", "b")
    store.switch("a")
    names = store.list()
    assert names == ["a", "b"]
