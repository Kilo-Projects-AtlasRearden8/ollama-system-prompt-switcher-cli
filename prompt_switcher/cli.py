"""Command line interface for prompt-switcher."""
from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from .client import LLMError, chat
from .config import get_endpoint, get_model, set_endpoint, set_model
from .store import PromptStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prompt-switcher",
        description="Store, switch, and version system prompts for local LLMs.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Save a system prompt from a file or stdin")
    p_add.add_argument("name", help="Prompt name (e.g. coding-assistant)")
    p_add.add_argument("path", nargs="?", help="File to read; defaults to stdin")

    sub.add_parser("list", help="List stored prompts")

    p_show = sub.add_parser("show", help="Print a stored prompt")
    p_show.add_argument("name")

    p_versions = sub.add_parser("versions", help="List saved versions of a prompt")
    p_versions.add_argument("name")

    p_switch = sub.add_parser("switch", help="Make a prompt the active one")
    p_switch.add_argument("name")

    sub.add_parser("current", help="Print the active prompt name")

    p_apply = sub.add_parser("apply", help="Print the active (or named) prompt content")
    p_apply.add_argument("name", nargs="?")

    p_endpoint = sub.add_parser("endpoint", help="View or set the API endpoint")
    p_endpoint.add_argument("url", nargs="?")

    p_model = sub.add_parser("model", help="View or set the default model")
    p_model.add_argument("name", nargs="?")

    p_run = sub.add_parser(
        "run", help="Send a message using a prompt as the system prompt"
    )
    p_run.add_argument("message", help="User message to send")
    p_run.add_argument("--prompt", dest="name", help="Prompt name; defaults to current")
    p_run.add_argument("--endpoint", help="Override endpoint for this call")
    p_run.add_argument("--model", help="Override model for this call")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = PromptStore()

    try:
        if args.command == "add":
            content = _read_input(args.path)
            store.add(args.name, content)
            print(f"saved prompt {args.name!r}")
        elif args.command == "list":
            for name in store.list():
                marker = " *" if name == store.current() else ""
                print(f"{name}{marker}")
        elif args.command == "show":
            print(store.read(args.name))
        elif args.command == "versions":
            for version in store.versions(args.name):
                print(version)
        elif args.command == "switch":
            store.switch(args.name)
            print(f"switched to {args.name!r}")
        elif args.command == "current":
            name = store.current()
            if name is None:
                print("no current prompt", file=sys.stderr)
                return 1
            print(name)
        elif args.command == "apply":
            name = args.name or store.current()
            if name is None:
                print("no current prompt", file=sys.stderr)
                return 1
            print(store.read(name))
        elif args.command == "endpoint":
            if args.url is None:
                print(get_endpoint())
            else:
                set_endpoint(args.url)
                print(f"endpoint set to {args.url}")
        elif args.command == "model":
            if args.name is None:
                print(get_model())
            else:
                set_model(args.name)
                print(f"model set to {args.name}")
        elif args.command == "run":
            name = args.name or store.current()
            if name is None:
                print("no current prompt", file=sys.stderr)
                return 1
            system_prompt = store.read(name)
            response = chat(
                args.endpoint or get_endpoint(),
                args.model or get_model(),
                system_prompt,
                args.message,
            )
            print(response.content)
    except (FileNotFoundError, LLMError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def _read_input(path: Optional[str]) -> str:
    if path:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    return sys.stdin.read()
