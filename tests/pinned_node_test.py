"""Exercise Makefile Node selection without installing tools or touching home."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PinnedNodeTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old_bin = self.root / "old"
        self.new_bin = self.root / "new"
        self.nvm = self.root / "nvm"
        for path in (self.old_bin, self.new_bin, self.nvm):
            path.mkdir()
        self.pin = (ROOT / ".nvmrc").read_text().strip()
        self.executable(self.old_bin / "node", 'printf "v0.0.0\\n"\n')
        self.executable(self.new_bin / "node", f'printf "v{self.pin}\\n"\n')
        self.executable(self.new_bin / "skills", 'exit 0\n')
        self.fake_python = self.root / "python"
        self.executable(
            self.fake_python,
            'printf "NODE=%s ARGS=%s\\n" "$(node --version)" "$*"\n',
        )
        self.env = {
            **os.environ,
            "NVM_DIR": str(self.nvm),
            "PATH": str(self.old_bin) + os.pathsep + os.environ["PATH"],
            "PIN_BIN": str(self.new_bin),
            "PIN_VERSION": self.pin,
        }
        (self.nvm / "nvm.sh").write_text(
            'nvm() {\n'
            '    [ "$1" = use ] && [ "$2" = "$PIN_VERSION" ] || return 1\n'
            '    export PATH="$PIN_BIN:$PATH"\n'
            '}\n'
        )

    @staticmethod
    def executable(path, content):
        path.write_text("#!/bin/sh\n" + content)
        path.chmod(0o755)

    def make(self, target):
        return subprocess.run(
            ["make", "--no-print-directory", target, f"PYTHON={self.fake_python}"],
            cwd=ROOT,
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_install_targets_select_pinned_node(self):
        for target, args in (
            ("install-ai", "all"),
            ("install-codex", "codex"),
            ("install-opencode", "opencode"),
            ("check-install-prerequisites", "opencode --check-prerequisites"),
        ):
            with self.subTest(target=target):
                result = self.make(target)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"NODE=v{self.pin} ARGS=scripts/install-ai.py {args}", result.stdout)

    def test_missing_pinned_node_blocks_install(self):
        (self.nvm / "nvm.sh").write_text("nvm() { return 1; }\n")
        result = self.make("install-ai")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"Node {self.pin} is required", result.stderr)
        self.assertNotIn("ARGS=", result.stdout)

    def test_non_nvm_requires_exact_pin(self):
        (self.nvm / "nvm.sh").unlink()
        result = self.make("install-ai")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("ARGS=", result.stdout)
        self.env["PATH"] = str(self.new_bin) + os.pathsep + self.env["PATH"]
        result = self.make("install-ai")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"NODE=v{self.pin}", result.stdout)

    def test_read_only_targets_do_not_initialize_nvm(self):
        (self.nvm / "nvm.sh").write_text("nvm() { return 1; }\n")
        for target in ("validate-ai", "preview-ai-cleanup"):
            with self.subTest(target=target):
                result = self.make(target)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("NODE=v0.0.0", result.stdout)


if __name__ == "__main__":
    unittest.main()
