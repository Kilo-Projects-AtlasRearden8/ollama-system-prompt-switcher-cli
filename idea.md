Problem: People running local LLMs (e.g. Ollama) have no built-in way to store, version, or quickly switch between system prompts. A nurse writing patient-education drafts in the morning and a coding assistant in the afternoon must copy-paste prompts from scattered notes or retype them, with no history of what changed when.
Who: Dylan Asdale, a registered nurse turned AI author and founder of Asdale Dynamics, LLC, plus beginner-friendly local-LLM users who run Ollama on their own machines.
Today: They keep prompts in text files, Notion, or memory, and paste them into chat one at a time. It hurts because there is no switch command, no versions, and no audit trail of which prompt produced which output.
Alternatives: (1) Ollama's own UI - stores models but not reusable, versioned system prompts; (2) general prompt-manager apps - cloud-first, require accounts, not tuned for local OpenAI-compatible endpoints.
Why this wins: A tiny local-first Python CLI that saves prompts as files, lets users list/switch/apply them by name, versions changes, and hits any OpenAI-compatible endpoint (default Ollama) with no keys and no network to a vendor.
VERDICT: BUILD
