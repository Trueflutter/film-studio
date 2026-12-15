import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class CodexInstall(unittest.TestCase):
    def test_package(self):
        manifest = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        plugin = ROOT / manifest["plugins"][0]["source"]["path"]
        self.assertEqual(json.loads((plugin / "plugin.json").read_text())["name"], "film-studio")
        self.assertEqual(len(list(plugin.glob("skills/*/SKILL.md"))), 23)
        self.assertFalse((plugin / ".mcp.json").exists())

    def test_upgrade(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            studio = home / "My studio"
            env = dict(os.environ, HOME=folder, CODEX_HOME=str(home / ".codex"))
            args = ["bash", "setup/install.sh", "--host", "codex", "--studio", str(studio), "--files-only"]
            def run(*extra):
                return subprocess.run(args + list(extra), env=env, cwd=ROOT, capture_output=True, check=True)
            self.assertTrue((ROOT / "starter/AGENTS.md").exists())
            run("--dry-run")
            self.assertFalse(studio.exists())
            run()
            self.assertTrue((studio / "AGENTS.md").exists())
            for name in (".env", "CLAUDE.md", "AGENTS.md", ".mcp.json", "productions/old/notes"):
                p = studio / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("keep my " + name)
            rules = studio / ".gitignore"
            rules.write_text(".env\n")
            ledger = studio / "productions/old/takes.csv"
            original = "source_url\nhttps://example.invalid/private-path?secret=token"
            ledger.write_text(original)
            for _ in range(2):
                result = run()
                self.assertIn(b"takes.csv", result.stderr)
                self.assertNotIn(b"private-path", result.stderr + result.stdout)
                self.assertEqual(ledger.read_text(), original)
                self.assertEqual(rules.read_text(), ".env\n")
                self.assertIn("takes.csv", (studio / "productions/.gitignore").read_text())
            for name in (".env", "CLAUDE.md", "AGENTS.md", ".mcp.json", "productions/old/notes"):
                self.assertEqual((studio / name).read_text(), "keep my " + name)
            self.assertFalse((home / ".claude").exists())

    def test_active_skill_contracts(self):
        for path in (ROOT / "film-studio/skills").glob("*/SKILL.md"):
            import re
            text = path.read_text()
            self.assertNotRegex(text, r"(?i)aristotto|CLAUDE_(PLUGIN_ROOT|SKILL_DIR)|--via (ark|fal)|images\.py")
            for rel in re.findall(r"`(\.\./\.\./(?:handbook|templates)/[^`]*)`", text):
                self.assertTrue((path.parent / rel).exists(), rel)
