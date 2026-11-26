"""Local file storage for versioned system prompts."""
from __future__ import annotations

import os
import re
from pathlib import Path

from .config import prompts_dir

_VERSION_RE = re.compile(r"\.v(\d+)$")
_RESERVED_NAMES = {"current"}


class PromptStore:
    """Filesystem storage for named, versioned system prompts."""

    def __init__(self, directory: Path | None = None) -> None:
        self.directory = directory or prompts_dir()
        self.directory.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        return self.directory / f"{name}.txt"

    def _version_path(self, name: str, version: int) -> Path:
        return self.directory / f"{name}.v{version}.txt"

    def _current_file(self) -> Path:
        return self.directory / "current"

    @staticmethod
    def _safe_name(name: str) -> str:
        if os.path.basename(name) != name:
            return ""
        if not name or name in _RESERVED_NAMES or name.startswith("."):
            return ""
        return name

    def list(self) -> list[str]:
        """Return sorted prompt names stored locally."""
        names: set[str] = set()
        for path in self.directory.glob("*.txt"):
            stem = path.stem
            match = _VERSION_RE.search(stem)
            base = stem[: match.start()] if match else stem
            names.add(base)
        return sorted(names)

    def exists(self, name: str) -> bool:
        return self._path(name).exists()

    def read(self, name: str) -> str:
        return self._path(name).read_text(encoding="utf-8")

    def add(self, name: str, content: str) -> int:
        """Save a prompt, archiving any existing copy as the next version.

        Returns the version number written to the archive.
        """
        safe = self._safe_name(name)
        if not safe:
            raise ValueError(f"invalid prompt name: {name!r}")
        path = self._path(safe)
        version = 1
        if path.exists():
            existing = path.read_text(encoding="utf-8")
            version = self._next_version(safe) + 1
            self._version_path(safe, version).write_text(
                existing, encoding="utf-8"
            )
        path.write_text(content, encoding="utf-8")
        return version

    def _next_version(self, name: str) -> int:
        best = 0
        for path in self.directory.glob(f"{name}.v*.txt"):
            match = _VERSION_RE.search(path.stem)
            if match:
                best = max(best, int(match.group(1)))
        return best

    def versions(self, name: str) -> list[int]:
        """Return existing version numbers for a prompt, newest first."""
        numbers: list[int] = []
        for path in self.directory.glob(f"{name}.v*.txt"):
            match = _VERSION_RE.search(path.stem)
            if match:
                numbers.append(int(match.group(1)))
        return sorted(numbers, reverse=True)

    def read_version(self, name: str, version: int) -> str:
        return self._version_path(name, version).read_text(encoding="utf-8")

    def switch(self, name: str) -> None:
        if not self.exists(name):
            raise FileNotFoundError(f"prompt not found: {name}")
        self._current_file().write_text(name + "\n", encoding="utf-8")

    def current(self) -> str | None:
        path = self._current_file()
        if not path.exists():
            return None
        value = path.read_text(encoding="utf-8").strip()
        return value or None
