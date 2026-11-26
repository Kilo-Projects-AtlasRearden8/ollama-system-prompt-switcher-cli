# prompt-switcher

Store, switch, and version system prompts for local LLMs from the command line. Default endpoint is Ollama, but any OpenAI-compatible endpoint works. Prompts are saved locally as plain text files — no accounts, no cloud, no API keys.

Built and maintained by Asdale Dynamics, LLC. Licensed under the MIT License.

## Usage

Install from PyPI:

```bash
pip install prompt-switcher
```

Or install from source:

```bash
cd ollama-system-prompt-switcher-cli
pip install -e .
```

Configure the endpoint (defaults to Ollama at `http://localhost:11434/v1`) and model:

```bash
prompt-switcher endpoint http://localhost:11434/v1
prompt-switcher model llama3.2
```

Save a system prompt from a file:

```bash
echo "You are a helpful coding assistant. Keep answers short." > coding.txt
prompt-switcher add coding-assistant coding.txt
```

Or from stdin:

```bash
prompt-switcher add writing-assistant < notes.txt
```

List, inspect, and switch prompts:

```bash
prompt-switcher list
prompt-switcher show coding-assistant
prompt-switcher switch coding-assistant
prompt-switcher current
prompt-switcher apply
```

Each `add` for an existing name archives the previous content as a version:

```bash
prompt-switcher add coding-assistant coding-v2.txt
prompt-switcher versions coding-assistant
```

Run a chat using a stored prompt as the system prompt:

```bash
prompt-switcher run --prompt coding-assistant "Explain Python decorators in plain English."
prompt-switcher run "Write a README for this repo."
prompt-switcher run --model llama3.2 "Hi"
```

Override the endpoint for a single call:

```bash
prompt-switcher run --endpoint http://localhost:11434/v1 --model llama3.2 --prompt coding-assistant "Hi"
```

You can also run the module directly:

```bash
python -m prompt_switcher list
```

Environment overrides: `PROMPT_SWITCHER_HOME`, `PROMPT_SWITCHER_ENDPOINT`, `PROMPT_SWITCHER_MODEL`.

## Testing

```bash
pytest
```

Tests use a mock HTTP endpoint and require no keys or network access.

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Built by Asdale Dynamics, LLC (Indiana, formed October 2026) — beginner-friendly AI education, books, and practical local-first tools. Dylan Asdale is a registered nurse turned AI author; his book *The Massive AI Manual* and hub site dylanasdale.github.io explain AI "like a friend would": plain English, step by step, never condescending.
