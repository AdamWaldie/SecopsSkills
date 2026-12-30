#!/usr/bin/env python3
"""Smoke checks for Codex installation and local chat payloads."""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import yaml

import install_codex
import local_models


class ChatHandler(BaseHTTPRequestHandler):
    received = []

    def do_POST(self):
        length = int(self.headers["Content-Length"])
        payload = json.loads(self.rfile.read(length))
        self.received.append((self.path, payload))
        if self.path == "/api/chat":
            answer = {"message": {"content": "ollama reply"}}
        elif self.path == "/v1/chat/completions":
            answer = {"choices": [{"message": {"content": "openai reply"}}]}
        else:
            self.send_error(404)
            return
        body = json.dumps(answer).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass


class PortabilityTests(unittest.TestCase):
    def test_catalog_and_messages(self):
        self.assertIn("index.json", (local_models.ROOT / "AGENTS.md").read_text(encoding="utf-8"))
        router = (local_models.ROOT / ".agents/skills/secops-skills/SKILL.md").read_text(encoding="utf-8")
        metadata = yaml.safe_load(router.split("---", 2)[1])
        self.assertEqual(metadata["name"], "secops-skills")
        self.assertEqual(metadata["author"], "Adam Waldie")
        self.assertTrue(local_models.search("agent security", 5))
        messages = local_models.messages("agent-security-hardening", "Review the design", [])
        self.assertEqual(messages[1]["content"], "Review the design")
        self.assertIn("# Agent Security Hardening", messages[0]["content"])
        self.assertIn("read-only", messages[0]["content"])
        with self.assertRaises(ValueError):
            local_models.skill_text("agent-security-hardening", ["../other/SKILL.md"])

    def test_codex_install(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / ".agents" / "skills"
            install_codex.install(["agent-security-hardening"], target, dry_run=False)
            self.assertEqual(
                (target / "agent-security-hardening" / "SKILL.md").read_bytes(),
                (install_codex.SKILLS / "agent-security-hardening" / "SKILL.md").read_bytes(),
            )
            with self.assertRaises(ValueError):
                install_codex.install(["agent-security-hardening"], target, dry_run=False)

    def test_local_api_formats(self):
        ChatHandler.received.clear()
        server = HTTPServer(("127.0.0.1", 0), ChatHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}"
            messages = local_models.messages("agent-security-hardening", "Review the design", [])
            self.assertEqual(local_models.run_chat("ollama", url, "test-model", messages, False), "ollama reply")
            self.assertEqual(local_models.run_chat("openai", url + "/v1", "test-model", messages, False), "openai reply")
            self.assertEqual([path for path, _ in ChatHandler.received], ["/api/chat", "/v1/chat/completions"])
            self.assertTrue(all(payload["messages"] == messages for _, payload in ChatHandler.received))
            with self.assertRaises(ValueError):
                local_models.checked_url("http://example.com", "ollama", False)
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
