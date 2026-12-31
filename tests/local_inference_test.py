"""Offline contract tests. Only the external transports are doubles."""
import http.client
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "ai/plugins/delegating/skills/use-local-inference"
SCRIPT = SKILL / "scripts/local_inference.py"
APPLE = {"backend": "apple", "model": "system"}
MODEL = "gemma4:e2b"
OLLAMA = {"backend": "ollama", "model": MODEL}
TASK = {"task": "classify", "text": "private $(bad)\n--model pcc"}
SCHEMA = {
    "type": "object",
    "properties": {"label": {"type": "string", "enum": ["bug", "docs"]}},
    "required": ["label"],
    "additionalProperties": False,
}
TAGS = {"models": [{"name": MODEL, "model": MODEL, "size": 1234}]}
SHOW = {
    "capabilities": ["completion", "vision"],
    "model_info": {"general.architecture": "gemma4", "gemma4.context_length": 32768},
}
ANSWER = {
    "model": MODEL + ":local", "response": "bug", "done": True, "done_reason": "stop",
    "prompt_eval_count": 53, "eval_count": 2,
}


class LocalInferenceTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SCRIPT.is_file(), "portable inference entry point missing")
        self.handle = runpy.run_path(str(SCRIPT))["handle"]
        self.enterContext(patch.object(sys, "platform", "darwin"))
        self.fm = self.enterContext(patch.object(subprocess, "run"))
        self.fm.side_effect = self.apple
        self.connect = self.enterContext(patch.object(http.client, "HTTPConnection"))
        self.http = self.connect.return_value
        self.respond(TAGS, SHOW, ANSWER)

    def apple(self, argv, **kwargs):
        output = {
            "config": b"(none)\n", "count-tokens": b"45\n",
            "respond": b"--model --[no-]stream --schema" if "--help" in argv else b"bug\n",
        }[argv[1]]
        return subprocess.CompletedProcess(argv, 0, output, b"")

    def respond(self, *responses, status=200):
        response = self.http.getresponse.return_value
        response.status = status
        response.read.side_effect = [
            r if isinstance(r, bytes) else json.dumps(r).encode() for r in responses
        ]

    def ask(self, config, **extra):
        request = {**config, **TASK, **extra}
        result = self.handle(json.dumps(request).encode())
        if result["status"] != "ok":
            self.assertNotIn("private", json.dumps(result))
            self.assertNotIn("output", result)
        return result

    def test_no_implicit_backend_model_or_fallback(self):
        for config in ({}, {"backend": "ollama"}, {"backend": "remote"},
                       {**APPLE, "model": "pcc"}, {**APPLE, "model": "custom"}):
            self.assertEqual(self.ask(config)["status"], "unavailable")
        with patch.object(sys, "platform", "win32"):
            self.assertEqual(self.ask(APPLE)["status"], "unavailable")
        self.fm.assert_not_called()
        self.connect.assert_not_called()

    def test_invalid_request_never_reaches_provider(self):
        for data in (b"[]", b"{", b"\xff", b'{"text":"a","text":"b"}',
                     b" " * 32769, b'{"timeout": NaN}', b"[" * 1200):
            self.assertEqual(self.handle(data)["status"], "invalid_request")
        for fields in ({"text": ""}, {"text": "\ud800"}, {"task": "run"},
                       {"timeout": 0}, {"timeout": True}, {"timeout": 121},
                       {"tools": []}, {"schema": {"$ref": "https://example.org"}},
                       {"schema": {**SCHEMA, "pattern": ".*"}},
                       {"schema": {**SCHEMA, "required": []}}):
            self.assertEqual(self.ask(APPLE, **fields)["status"], "invalid_request")
        self.fm.assert_not_called()
        self.connect.assert_not_called()

    def test_apple_stdin_only_and_system_only(self):
        for task in ("generate", "summarize", "extract", "classify"):
            self.assertEqual(self.ask(APPLE, task=task, timeout=4)["output"], "bug")
            argv, kwargs = self.fm.call_args
            self.assertEqual(argv[0][:5], ["/usr/bin/fm", "respond", "--model", "system", "--no-stream"])
            self.assertNotIn("private", str(argv))
            self.assertIn(b"private", kwargs["input"])
            self.assertFalse(kwargs.get("shell"))
            self.assertLessEqual(kwargs["timeout"], 4)
        self.connect.assert_not_called()

    def test_apple_native_schema_and_independent_checks(self):
        def structured(argv, **kwargs):
            if "--schema" in argv:
                path = Path(argv[-1])
                self.assertEqual(path.resolve().parent.parent, Path.cwd())
                self.assertEqual(json.loads(path.read_bytes())["required"], ["label"])
                self.assertNotIn(b"private", path.read_bytes())
                return subprocess.CompletedProcess(argv, 0, b'{"label":"bug"}', b"")
            return self.apple(argv, **kwargs)

        self.fm.side_effect = structured
        self.assertEqual(self.ask(APPLE, schema=SCHEMA)["output"], {"label": "bug"})
        self.assertFalse(Path(self.fm.call_args.args[0][-1]).exists())
        self.fm.side_effect = self.apple
        self.assertEqual(self.ask(APPLE, schema=SCHEMA)["status"], "invalid_output")

    def test_apple_probe_no_generation_and_missing_capability(self):
        def limited(argv, **kwargs):
            if "--help" in argv:
                return subprocess.CompletedProcess(argv, 0, b"--model --[no-]stream", b"")
            return self.apple(argv, **kwargs)

        self.fm.side_effect = limited
        probe = self.handle(b'{"backend":"apple","task":"probe"}')
        self.assertFalse(probe["capabilities"]["schema"])
        self.assertEqual(self.ask(APPLE, schema=SCHEMA)["status"], "unsupported")
        self.assertFalse(any("--no-stream" in c.args[0] for c in self.fm.call_args_list))

    def test_apple_generation_timeout_cleans_schema_and_stops(self):
        paths = []

        def timeout(argv, **kwargs):
            if "--schema" in argv:
                paths.append(Path(argv[-1]))
                raise subprocess.TimeoutExpired(argv, 3)
            return self.apple(argv, **kwargs)

        self.fm.side_effect = timeout
        self.assertEqual(self.ask(APPLE, schema=SCHEMA)["status"], "timeout")
        self.assertEqual(len(paths), 1)
        self.assertFalse(paths[0].exists())
        self.connect.assert_not_called()

    def test_apple_no_provider_override_or_context_truncation(self):
        for operation, output, status in (
            ("config", b"private custom provider", "unavailable"),
            ("count-tokens", b"4080", "context_overflow"),
            ("count-tokens", b"not a count", "invalid_output"),
        ):
            def override(argv, **kwargs):
                if argv[1] == operation:
                    return subprocess.CompletedProcess(argv, 0, output, b"")
                return self.apple(argv, **kwargs)
            self.fm.side_effect = override
            self.assertEqual(self.ask(APPLE)["status"], status)
        self.assertFalse(any("--no-stream" in c.args[0] for c in self.fm.call_args_list))

    def test_apple_failures_redacted_and_no_retries(self):
        for failure, status in (
            (FileNotFoundError(), "unavailable"), (PermissionError(), "permission_denied"),
            (subprocess.TimeoutExpired("fm", 1), "timeout"),
            (subprocess.CompletedProcess([], 1, b"", b"private ModelManagerError error 1008."), "permission_denied"),
            (subprocess.CompletedProcess([], 1, b"", b"private context window exceeded"), "context_overflow"),
            (subprocess.CompletedProcess([], 1, b"", b"private"), "backend_error"),
        ):
            self.fm.reset_mock()
            self.fm.side_effect = [failure]
            self.assertEqual(self.ask(APPLE)["status"], status)
            self.assertEqual(self.fm.call_count, 1)
        self.connect.assert_not_called()

    def test_ollama_loopback_local_selector_context_and_usage(self):
        with patch.dict(os.environ, {"HTTP_PROXY": "http://example.org", "OLLAMA_HOST": "https://example.org"}):
            result = self.ask(OLLAMA, timeout=9)
        self.assertEqual(result["output"], "bug")
        self.assertEqual(result["usage"], {"input_tokens": 53, "output_tokens": 2})
        for call in self.connect.call_args_list:
            self.assertEqual(call.args, ("127.0.0.1", 11434))
            self.assertLessEqual(call.kwargs["timeout"], 9)
        calls = self.http.request.call_args_list
        self.assertEqual([c.args[1] for c in calls], ["/api/tags", "/api/show", "/api/generate"])
        for c in calls[1:]:
            body = json.loads(c.kwargs["body"])
            self.assertEqual(body["model"], MODEL + ":local")
        self.assertNotIn("private", str(calls[:-1]))
        self.assertFalse(body["stream"] or body["truncate"] or body["shift"])
        self.assertEqual(body["options"]["num_ctx"], 8192)
        self.assertEqual(body["options"]["num_predict"], 512)

    def test_ollama_probe_and_short_context(self):
        probe = self.handle(json.dumps({**OLLAMA, "task": "probe"}).encode())
        self.assertEqual(probe["capabilities"]["context_tokens"], 8192)
        self.assertTrue(probe["capabilities"]["schema"])
        small = {**SHOW, "model_info": {**SHOW["model_info"], "gemma4.context_length": 1024}}
        self.respond(TAGS, small)
        self.assertEqual(self.ask(OLLAMA, text="á" * 600)["status"], "context_overflow")
        self.assertNotIn("/api/generate", str(self.http.request.call_args_list))

    def test_reject_remote_or_ambiguous_destinations_before_connect(self):
        for endpoint in ("http://localhost.evil", "http://127.0.0.1@evil", "http://127.0.0.1:0",
                         "https://ollama.com", "http://[::1]:11434/path", "http://127.0.0.1:65536"):
            self.assertEqual(self.ask(OLLAMA, endpoint=endpoint)["status"], "invalid_request")
        for model in ("model", "gpt:cloud", "a:b:local", "a:2b-cloud", "a:x:CLOUD", "a:local", "a:b\n"):
            self.assertEqual(self.ask(OLLAMA, model=model)["status"], "unavailable")
        self.connect.assert_not_called()

    def test_missing_remote_or_incomplete_model_cannot_receive_prompt(self):
        for responses in (
            ({"models": []},), ({"models": [{"name": MODEL, "size": 0}]},),
            ({"models": [{"name": MODEL, "size": 5, "remote_host": "private"}]},),
            (TAGS, {**SHOW, "remote_model": "private"}), (TAGS, {**SHOW, "remote_host": "private"}),
            (TAGS, {**SHOW, "capabilities": ["embedding"]}), (TAGS, {**SHOW, "model_info": {}}),
        ):
            self.respond(*responses)
            self.assertEqual(self.ask(OLLAMA)["status"], "unavailable")
        self.assertNotIn("/api/generate", str(self.http.request.call_args_list))
        self.fm.assert_not_called()

    def test_ollama_structured_arrays_and_strict_validation(self):
        schema = {**SCHEMA, "properties": {"label": {"type": "array", "items": SCHEMA["properties"]["label"]}}}
        self.respond(TAGS, SHOW, {**ANSWER, "response": '{"label":["bug","docs"]}'})
        self.assertEqual(self.ask(OLLAMA, schema=schema)["output"], {"label": ["bug", "docs"]})
        self.assertEqual(json.loads(self.http.request.call_args.kwargs["body"])["format"], schema)
        for text in ('{}', '{"label":"no"}', '{"label":true}', '{"label":"bug","extra":2}',
                     '{"label":"bug","label":"bug"}', 'text {}', '{"label":NaN}'):
            self.respond(TAGS, SHOW, {**ANSWER, "response": text})
            self.assertEqual(self.ask(OLLAMA, schema=SCHEMA)["status"], "invalid_output")

    def test_structured_scalars_and_windows_loopback(self):
        fields = {"count": {"type": "integer"}, "valid": {"type": "boolean"}}
        schema = {**SCHEMA, "properties": fields, "required": list(fields)}
        for count, valid, expected in [(0, True, "ok"), (False, True, "invalid_output"),
                                       (1, 0, "invalid_output"), (1.5, False, "invalid_output")]:
            payload = json.dumps({"count": count, "valid": valid})
            self.respond(TAGS, SHOW, {**ANSWER, "response": payload})
            with patch.object(sys, "platform", "win32"):
                result = self.ask(OLLAMA, schema=schema, endpoint="http://[::1]:12345")
            self.assertEqual(result["status"], expected)
            self.assertEqual(self.connect.call_args.args, ("::1", 12345))
        self.fm.assert_not_called()

    def test_ollama_server_context_failure_and_truncated_reply(self):
        for error, expected in (({"error": "private context length exceeded"}, "context_overflow"),
                                ({"error": "private details"}, "backend_error")):
            self.respond(TAGS, SHOW, error)
            self.assertEqual(self.ask(OLLAMA)["status"], expected)
        self.respond(TAGS, SHOW, {**ANSWER, "done_reason": "length"})
        self.assertEqual(self.ask(OLLAMA)["status"], "invalid_output")
        self.assertEqual(self.http.request.call_count, 9)

    def test_malformed_incomplete_or_changed_responses(self):
        for reply in (b"private", b"\xff", b"x" * 300000, [], {"error": "private"},
                      {**ANSWER, "remote_host": "private"}, {**ANSWER, "done": False},
                      {**ANSWER, "done_reason": "length"}, {**ANSWER, "model": "other"},
                      {**ANSWER, "response": " "}, {**ANSWER, "response": "x" * 9000}):
            self.respond(TAGS, SHOW, reply)
            self.assertNotEqual(self.ask(OLLAMA)["status"], "ok")

    def test_ollama_no_redirect_retry_or_cloud_fallback(self):
        for status in (302, 404, 500):
            self.respond(b"private", status=status)
            self.assertNotEqual(self.ask(OLLAMA)["status"], "ok")
        self.assertEqual(self.http.request.call_count, 3)
        for error, status in ((TimeoutError, "timeout"), (ConnectionRefusedError, "unavailable"),
                              (PermissionError, "permission_denied")):
            self.http.request.side_effect = error
            self.assertEqual(self.ask(OLLAMA)["status"], status)
        self.fm.assert_not_called()


class SkillContractTest(unittest.TestCase):
    def test_discoverable_and_relocatable_without_runtimes(self):
        owners = list((ROOT / "ai/plugins").glob("*/skills/use-local-inference/SKILL.md"))
        self.assertEqual(owners, [SKILL / "SKILL.md"])
        self.assertIn("use-local-inference", (ROOT / "ai/AGENTS.md").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            copy = Path(directory) / SKILL.name
            shutil.copytree(SKILL, copy)
            for raw, expected in ((b"{}", "unavailable"), (b"{" + b"x" * 40000, "invalid_request")):
                result = subprocess.run(
                    [sys.executable, "-I", "-B", str(copy / "scripts" / SCRIPT.name)],
                    cwd=directory, input=raw, capture_output=True, timeout=5,
                    env={**os.environ, "PATH": ""},
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(json.loads(result.stdout)["status"], expected)
                self.assertEqual(result.stderr, b"")


if __name__ == "__main__":
    unittest.main()
