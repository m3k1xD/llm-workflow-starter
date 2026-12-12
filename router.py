"""
router.py - Minimal unified HTTP client for OpenAI, Anthropic Claude, and Google Gemini.
Uses Python stdlib only so it runs anywhere without pip dependencies.
"""

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderConfig:
    env_var: str
    default_model: str


PROVIDERS: dict[str, ProviderConfig] = {
    "openai": ProviderConfig(env_var="OPENAI_API_KEY", default_model="gpt-4o-mini"),
    "claude": ProviderConfig(env_var="ANTHROPIC_API_KEY", default_model="claude-3-5-sonnet-latest"),
    "gemini": ProviderConfig(env_var="GEMINI_API_KEY", default_model="gemini-2.5-flash"),
}


def build_request(
    provider: str,
    prompt: str,
    api_key: str,
    model: str | None = None,
    system: str = "You are a concise technical assistant.",
) -> tuple[str, dict[str, str], dict]:
    """Build (url, headers, payload) for the selected LLM provider."""
    key = provider.lower().strip()
    if key not in PROVIDERS:
        raise ValueError(f"Unsupported provider '{provider}'. Choose from: {', '.join(PROVIDERS)}")

    chosen_model = model or PROVIDERS[key].default_model

    if key == "openai":
        return (
            "https://api.openai.com/v1/chat/completions",
            {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            {
                "model": chosen_model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
            },
        )

    if key == "claude":
        return (
            "https://api.anthropic.com/v1/messages",
            {
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            },
            {
                "model": chosen_model,
                "max_tokens": 1024,
                "system": system,
                "messages": [{"role": "user", "content": prompt}],
            },
        )

    return (
        f"https://generativelanguage.googleapis.com/v1beta/models/{chosen_model}:generateContent?key={api_key}",
        {"Content-Type": "application/json"},
        {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"parts": [{"text": prompt}]}],
        },
    )


def extract_text(provider: str, data: dict) -> str:
    """Extract assistant text response from provider JSON payload."""
    key = provider.lower().strip()
    if key == "openai":
        return data["choices"][0]["message"]["content"]
    if key == "claude":
        return data["content"][0]["text"]
    if key == "gemini":
        return data["candidates"][0]["content"]["parts"][0]["text"]
    raise ValueError(f"Unsupported provider '{provider}'")


def call_llm(
    provider: str,
    prompt: str,
    model: str | None = None,
    system: str = "You are a concise technical assistant.",
    timeout: int = 30,
) -> str:
    """Send a prompt to the configured provider using its environment API key."""
    key = provider.lower().strip()
    if key not in PROVIDERS:
        raise ValueError(f"Unsupported provider '{provider}'")

    env_var = PROVIDERS[key].env_var
    api_key = os.getenv(env_var, "").strip()
    if not api_key:
        raise RuntimeError(f"Missing API key: set environment variable {env_var}")

    url, headers, payload = build_request(key, prompt, api_key, model=model, system=system)
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        return extract_text(key, raw).strip()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{key} HTTP {exc.code}: {body}") from exc
