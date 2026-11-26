# STATUS

## What was built

`prompt-switcher` — a small, local-first Python CLI to store, switch, and version system prompts for local LLMs. It talks to any OpenAI-compatible chat endpoint (default Ollama at `http://localhost:11434/v1`) and keeps all prompts on disk as plain text files. No accounts, no cloud, no API keys.

Built for Dylan Asdale / Asdale Dynamics, LLC — beginner-friendly AI education and practical local-first tools.

Package layout:

- `pyproject.toml` — project metadata, `prompt-switcher` console script entry point
- `prompt_switcher/config.py` — config (`config.json`) plus `PROMPT_SWITCHER_HOME`, `PROMPT_SWITCHER_ENDPOINT`, `PROMPT_SWITCHER_MODEL` env overrides
- `prompt_switcher/store.py` — `PromptStore`: named prompts, versioned archives (`name.v1.txt`...), active-prompt tracking (`current`)
- `prompt_switcher/client.py` — `chat()`: stdlib `urllib` client for `/chat/completions`, error handling
- `prompt_switcher/cli.py` — argparse CLI: `add`, `list`, `show`, `versions`, `switch`, `current`, `apply`, `endpoint`, `model`, `run`
- `prompt_switcher/__main__.py` — `python -m prompt_switcher` support
- `tests/` — 26 tests (store, client with mock HTTP server, CLI) using only stdlib + pytest
- `README.md` — usage with copy-paste commands, beginner-friendly walkthrough, credit to Asdale Dynamics, LLC
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `idea.md` — problem statement and VERDICT: BUILD
- `STATUS.md` — this file

## How to run

```bash
pip install -e .

prompt-switcher endpoint http://localhost:11434/v1
prompt-switcher model llama3.2
echo "You are a helpful coding assistant. Keep answers short." > coding.txt
prompt-switcher add coding-assistant coding.txt
prompt-switcher list
prompt-switcher switch coding-assistant
prompt-switcher run --prompt coding-assistant "Explain Python decorators in plain English."
prompt-switcher versions coding-assistant
python -m prompt_switcher list
```

Override endpoint/model per call:

```bash
prompt-switcher run --endpoint http://localhost:11434/v1 --model llama3.2 --prompt coding-assistant "Hi"
```

## Verification results

- `pytest`: 26 passed (store, client against a mock HTTP endpoint, CLI output/exit codes). No keys, no network, runs offline.
- End-to-end smoke test against a mock `chat/completions` server: add (stdin + file), list, show, current, switch, apply, versions, endpoint/model, run, invalid-name error, unreachable-endpoint error all behave correctly.
- `pip install -e .` entry point `prompt-switcher` works (`--break-system-packages` needed in this PEP 668 environment).
- `python -m prompt_switcher` works.
- No stubs, TODOs, placeholder content, secrets, or API keys in any file. No `.github/workflows`.

## Known gaps

- No Ollama instance was available in this environment, so the Ollama path was validated via a mock endpoint with the same `/v1/chat/completions` shape Ollama exposes.
- Stored prompts are plain text at rest (no encryption).
- Single-user local file storage; no sync or multi-user features.
- `add` on the CLI reads the prompt from a file or stdin (not from a raw argument).
- Reading a specific archived version is available via the Python API (`read_version`) but not yet a CLI command.
