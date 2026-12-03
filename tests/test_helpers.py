"""Behavior checks use only disposable repositories and local bare remotes."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Helpers(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="autop control tests ")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        # Fixture pushes exercise the helpers, not the dispatched job's publication
        # path, so runner guards must not escape into these disposable repositories.
        self.env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("AUTOP_", "GIT_", "SPECIFY_"))
        }
        self.env.update(
            PATH=os.defpath,
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="Test",
            GIT_AUTHOR_EMAIL="test@example.invalid",
            GIT_COMMITTER_NAME="Test",
            GIT_COMMITTER_EMAIL="test@example.invalid",
        )
        self.repo = self.base / "runner"
        self.repo.mkdir()
        self.run_cmd("git", "init", "-b", "main")
        (self.repo / "base.txt").write_text("base\n")
        self.run_cmd("git", "add", ".")
        self.run_cmd("git", "commit", "-m", "base")
        self.remote = self.base / "origin.git"
        self.run_cmd("git", "clone", "--bare", str(self.repo), str(self.remote))
        self.run_cmd(
            "git", "remote", "add", "origin", "git@github.com:autop-dev/runner.git"
        )
        self.run_cmd(
            "git",
            "config",
            f"url.{self.remote}.insteadOf",
            "git@github.com:autop-dev/runner.git",
        )
        self.run_cmd("git", "fetch", "origin")

    def run_cmd(self, *args, cwd=None, success=True):
        p = subprocess.run(
            args,
            cwd=cwd or self.repo,
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
        )
        if success:
            self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        return p

    def worktree(self, *args, success=True):
        return self.run_cmd(
            "bash", str(ROOT / ".ai/new-worktree.sh"), *args, success=success
        )

    def test_worktree_default_and_existing_destination(self):
        self.worktree("feat/plain")
        wt = self.base / "runner--feat-plain"
        self.assertEqual(
            self.run_cmd("git", "rev-parse", "HEAD", cwd=wt).stdout,
            self.run_cmd("git", "rev-parse", "origin/main").stdout,
        )
        self.assertNotEqual(self.worktree("feat/plain", success=False).returncode, 0)

    def test_epic_worktree_uses_epic_tip(self):
        self.run_cmd("git", "checkout", "-b", "epic/feature")
        (self.repo / "epic.txt").write_text("epic only\n")
        self.run_cmd("git", "add", ".")
        self.run_cmd("git", "commit", "-m", "epic")
        self.run_cmd("git", "push", "origin", "epic/feature")
        self.run_cmd("git", "checkout", "main")
        self.worktree("feat/story", "epic/feature")
        self.assertTrue((self.base / "runner--feat-story/epic.txt").exists())

    def test_worktree_refuses_unknown_base(self):
        self.assertNotEqual(
            self.worktree("feat/nope", "epic/missing", success=False).returncode, 0
        )
        self.assertFalse((self.base / "runner--feat-nope").exists())

    def sync(self, success=True):
        ai = self.base / "control/.ai"
        ai.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / ".ai/sync-repos.sh", ai)
        return self.run_cmd(
            "bash", str(ai / "sync-repos.sh"), "runner", success=success
        )

    def test_sync_leaves_dirty_and_feature_branches_alone(self):
        self.run_cmd("git", "checkout", "-b", "feat/active")
        self.sync()
        self.assertEqual(
            self.run_cmd("git", "branch", "--show-current").stdout.strip(),
            "feat/active",
        )
        self.run_cmd("git", "checkout", "main")
        (self.repo / "local.txt").write_text("do not lose\n")
        self.sync()
        self.assertEqual((self.repo / "local.txt").read_text(), "do not lose\n")

    def test_sync_fast_forwards_clean_main_and_refuses_wrong_org(self):
        writer = self.base / "writer"
        self.run_cmd("git", "clone", str(self.remote), str(writer))
        (writer / "remote.txt").write_text("new upstream commit\n")
        self.run_cmd("git", "add", ".", cwd=writer)
        self.run_cmd("git", "commit", "-m", "advance", cwd=writer)
        self.run_cmd("git", "push", "origin", "main", cwd=writer)
        self.sync()
        self.assertTrue((self.repo / "remote.txt").exists())
        self.run_cmd(
            "git", "remote", "set-url", "origin", "git@github.com:elsewhere/runner.git"
        )
        self.assertNotEqual(self.sync(success=False).returncode, 0)

    def test_speckit_end_to_end_no_branch_switch_or_overwrite(self):
        shutil.copytree(ROOT / ".specify", self.repo / ".specify")
        scripts = self.repo / ".specify/scripts/bash"

        def script(name, *args):
            return self.run_cmd("bash", str(scripts / name), *args)

        dry = json.loads(
            script(
                "create-new-feature.sh", "--json", "--dry-run", "A test feature"
            ).stdout
        )
        self.assertFalse(Path(dry["SPEC_FILE"]).exists())
        result = json.loads(
            script(
                "create-new-feature.sh",
                "--json",
                "--short-name",
                "smoke",
                "A test feature",
            ).stdout
        )
        spec = Path(result["SPEC_FILE"])
        self.assertTrue(spec.exists())
        script("setup-plan.sh", "--json")
        tasks = json.loads(script("setup-tasks.sh", "--json").stdout)
        spec.with_name("tasks.md").write_text(tasks["TASKS_TEMPLATE_CONTENT"])
        result = json.loads(
            script(
                "check-prerequisites.sh",
                "--json",
                "--require-spec",
                "--require-tasks",
                "--include-tasks",
            ).stdout
        )
        self.assertIn("tasks.md", result["AVAILABLE_DOCS"])
        plan = spec.with_name("plan.md")
        plan.write_text("human edits\n")
        script("setup-plan.sh", "--json")
        self.assertEqual(plan.read_text(), "human edits\n")
        second = json.loads(
            script(
                "create-new-feature.sh", "--json", "--number", "1", "Another feature"
            ).stdout
        )
        self.assertEqual(second["FEATURE_NUM"], "002")
        self.assertEqual(
            self.run_cmd("git", "branch", "--show-current").stdout.strip(), "main"
        )


if __name__ == "__main__":
    unittest.main()
