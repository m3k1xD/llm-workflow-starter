#!/usr/bin/env python3
"""CLI entrypoint for llm-workflow-starter."""

import argparse
import sys
from router import PROVIDERS, call_llm


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified Multi-LLM CLI (OpenAI / Claude / Gemini)")
    parser.add_argument("--provider", choices=list(PROVIDERS.keys()), required=True)
    parser.add_argument("--prompt", required=True, help="Prompt text to send")
    parser.add_argument("--model", default=None, help="Optional override model name")
    parser.add_argument("--json", action="store_true", help="Instruct the model to return valid JSON")
    args = parser.parse_args()

    system = "Return valid JSON only without markdown fences." if args.json else "You are a concise technical assistant."
    try:
        output = call_llm(args.provider, args.prompt, model=args.model, system=system)
        print(output)
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
