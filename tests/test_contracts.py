"""Detect incomplete/corrupt vendoring and broken host entrypoints."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Contracts(unittest.TestCase):
    def test_feature_input_roots_sizes_and_hashes(self):
        """Catch invalid published packets before ATC dispatch (spec 005)."""
        for manifest in sorted((ROOT / "specs").glob("*/inputs.json")):
            with self.subTest(manifest=str(manifest.relative_to(ROOT))):
                raw = manifest.read_bytes()
                self.assertLessEqual(len(raw), 16 * 1024)
                data = json.loads(raw)
                self.assertEqual(set(data), {"version", "files"})
                self.assertEqual(data["version"], 1)
                self.assertGreater(len(data["files"]), 0)
                self.assertLessEqual(len(data["files"]), 16)
                total = 0
                for entry in data["files"]:
                    self.assertEqual(set(entry), {"path", "sha256"})
                    parts = entry["path"].split("/")
                    self.assertGreaterEqual(len(parts), 2, entry["path"])
                    self.assertIn(parts[0], ("inputs", "contracts"))
                    self.assertFalse(set(parts) & {"", ".", ".."})
                    content = manifest.parent.joinpath(*parts).read_bytes()
                    self.assertLessEqual(len(content), 64 * 1024)
                    total += len(content)
                    self.assertEqual(
                        hashlib.sha256(content).hexdigest(), entry["sha256"]
                    )
                self.assertLessEqual(total, 256 * 1024)

    def test_port_and_integration_hashes_match_shipped_files(self):
        data = json.loads((ROOT / ".specify/port-manifest.json").read_text())
        for name, entry in data["files"].items():
            with self.subTest(path=name):
                self.assertEqual(
                    hashlib.sha256((ROOT / name).read_bytes()).hexdigest(),
                    entry["sha256"],
                )
        for path in (ROOT / ".specify/integrations").glob("*.manifest.json"):
            for name, digest in json.loads(path.read_text())["files"].items():
                with self.subTest(manifest=path.name, path=name):
                    self.assertEqual(
                        hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest
                    )

    def test_provider_entrypoints_share_canonical_content(self):
        self.assertEqual(
            (ROOT / ".agents/skills").resolve(), (ROOT / ".claude/skills").resolve()
        )
        for name in ("CLAUDE.md", "GEMINI.md"):
            self.assertEqual((ROOT / name).read_text().strip(), "@AGENTS.md")
        skills = sorted((ROOT / ".agents/skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills), 7)
        for skill in skills:
            self.assertTrue(skill.read_text().startswith("---\nname:"))
