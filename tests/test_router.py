"""Unit tests for router.py (no network calls required)."""

import unittest
from router import build_request, extract_text


class TestRouter(unittest.TestCase):
    def test_openai_request_and_extract(self):
        url, headers, payload = build_request("openai", "hello", "sk-test")
        self.assertIn("openai.com", url)
        self.assertEqual(headers["Authorization"], "Bearer sk-test")
        self.assertEqual(payload["messages"][-1]["content"], "hello")
        text = extract_text("openai", {"choices": [{"message": {"content": "ok"}}]})
        self.assertEqual(text, "ok")

    def test_claude_request_and_extract(self):
        url, headers, payload = build_request("claude", "hello", "ant-test")
        self.assertIn("anthropic.com", url)
        self.assertEqual(headers["x-api-key"], "ant-test")
        self.assertEqual(payload["messages"][0]["content"], "hello")
        text = extract_text("claude", {"content": [{"text": "claude-ok"}]})
        self.assertEqual(text, "claude-ok")

    def test_gemini_request_and_extract(self):
        url, headers, payload = build_request("gemini", "hello", "gem-test")
        self.assertIn("generativelanguage.googleapis.com", url)
        self.assertIn("gem-test", url)
        self.assertEqual(payload["contents"][0]["parts"][0]["text"], "hello")
        text = extract_text("gemini", {"candidates": [{"content": {"parts": [{"text": "gem-ok"}]}}]})
        self.assertEqual(text, "gem-ok")

    def test_invalid_provider(self):
        with self.assertRaises(ValueError):
            build_request("unknown", "hi", "key")


if __name__ == "__main__":
    unittest.main()
