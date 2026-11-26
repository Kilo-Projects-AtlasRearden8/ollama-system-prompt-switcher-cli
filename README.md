# prompt-switcher

Store, switch, and version system prompts for local LLMs from the command line. The default endpoint is Ollama, but any OpenAI-compatible endpoint works. Your prompts are saved locally as plain text files — no accounts, no cloud, no API keys, no data leaving your machine.

Built and maintained by Asdale Dynamics, LLC. Licensed under the MIT License.

## Who this is for

If you run a local LLM (like Ollama) and find yourself copy-pasting the same system prompts over and over — one prompt for writing patient-education drafts, another for coding help, another for summarizing notes — this tool is for you. It keeps your prompts in one place, lets you switch between them by name, and keeps a version history so you can see what changed and when.

No AI experience required. If you can type a command, you can use this.

## Install

This tool is not published to a package registry. Install it from source:

```bash
# Get the code (you already have it if you're in this folder)
cd ollama-system-prompt-switcher-cli

# Install it so the `prompt-switcher` command is available
pip install -e .
```

If `pip` complains about externally managed environments, add `--break-system-packages`:

```bash
pip install -e . --break-system-packages
```

After installing, verify the command is available:

```bash
prompt-switcher --help
```

## Configure

The tool defaults to Ollama at `http://localhost:11434/v1` with the model `llama3.2`. You can change either at any time:

```bash
prompt-switcher endpoint http://localhost:11434/v1
prompt-switcher model llama3.2
```

Check what's currently set:

```bash
prompt-switcher endpoint
prompt-switcher model
```

You can also override these with environment variables:

- `PROMPT_SWITCHER_HOME` — where prompts and config are stored (default: `~/.prompt-switcher`)
- `PROMPT_SWITCHER_ENDPOINT` — the API endpoint
- `PROMPT_SWITCHER_MODEL` — the default model

## Save your first prompt

Create a prompt file:

```bash
echo "You are a helpful coding assistant. Keep answers short and clear." > coding.txt
```

Save it under a name:

```bash
prompt-switcher add coding-assistant coding.txt
```

You can also read from standard input:

```bash
prompt-switcher add writing-assistant < notes.txt
```

Prompt names can contain letters, numbers, hyphens, and underscores. Avoid names like `current` or anything starting with a dot.

## List, view, and switch prompts

See all your saved prompts (the active one is marked with `*`):

```bash
prompt-switcher list
```

View a prompt's contents:

```bash
prompt-switcher show coding-assistant
```

Make a prompt the active one:

```bash
prompt-switcher switch coding-assistant
```

Check which prompt is active:

```bash
prompt-switcher current
```

Print the active prompt's contents:

```bash
prompt-switcher apply
```

You can also view a specific prompt by name:

```bash
prompt-switcher apply writing-assistant
```

## Version history

Every time you save over an existing prompt, the previous version is archived automatically:

```bash
echo "You are a senior coding assistant. Explain your reasoning." > coding-v2.txt
prompt-switcher add coding-assistant coding-v2.txt
```

See all saved versions of a prompt (newest first):

```bash
prompt-switcher versions coding-assistant
```

Read a specific archived version:

```bash
# This is done in Python; see the source for read_version()
```

## Run a chat

Send a message using a stored prompt as the system prompt:

```bash
prompt-switcher run --prompt coding-assistant "Explain Python decorators in plain English."
```

If you've already switched to a prompt, you can omit `--prompt`:

```bash
prompt-switcher switch coding-assistant
prompt-switcher run "Explain Python decorators in plain English."
```

Override the model or endpoint for a single call:

```bash
prompt-switcher run --model llama3.2 --prompt coding-assistant "Hi"
prompt-switcher run --endpoint http://localhost:11434/v1 --prompt coding-assistant "Hi"
```

You can also run the module directly:

```bash
python -m prompt_switcher list
```

## Testing

Run the test suite. It uses a mock HTTP endpoint and requires no keys or network access:

```bash
pytest
```

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Built by Asdale Dynamics, LLC (Indiana, formed October 2026) — beginner-friendly AI education, books, and practical local-first tools. Dylan Asdale is a registered nurse turned AI author; his book *The Massive AI Manual* and hub site dylanasdale.github.io explain AI "like a friend would": plain English, step by step, never condescending.

## Troubleshooting

**`prompt-switcher: command not found`** — Make sure you ran `pip install -e .` and that your Python scripts directory is on your PATH. You can also use `python -m prompt_switcher` instead.

**`error: could not reach endpoint ...`** — Check that Ollama (or your LLM endpoint) is running and reachable. Verify the endpoint with `prompt-switcher endpoint`.

**`error: prompt not found: ...`** — The prompt hasn't been saved yet. Use `prompt-switcher list` to see saved names.

**`error: invalid prompt name`** — Prompt names can't contain slashes, start with a dot, or be named `current`.
