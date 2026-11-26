"""Allow running the package as: python -m prompt_switcher"""
from __future__ import annotations

import sys

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
