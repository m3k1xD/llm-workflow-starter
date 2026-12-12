# LLM Workflow Starter (OpenAI · Claude · Gemini)

Lightweight, dependency-free Python starter for routing prompts across **OpenAI**, **Anthropic Claude**, and **Google Gemini** behind one unified interface.

## Features
- **Unified Provider Interface:** Switch between `openai`, `claude`, and `gemini` without rewriting your pipeline.
- **Zero External Dependencies:** Built with Python 3 standard library (`urllib`, `json`, `os`).
- **Structured Output Helper:** Optional JSON-only system prompt enforcement.
- **Environment-Based Auth:** Reads `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `GEMINI_API_KEY` from environment variables (never hardcoded).

## Quick Start
```bash
export GEMINI_API_KEY="your-key"
python cli.py --provider gemini --prompt "Explain TCP 3-way handshake in 3 bullet points."
```

```bash
export OPENAI_API_KEY="your-key"
python cli.py --provider openai --json --prompt "List 3 Linux hardening tips as JSON."
```
