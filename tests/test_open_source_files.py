"""Keep the control repository's public-facing release files intact."""

import hashlib
import subprocess
import unittest
from pathlib import Path

from tests import test_contracts

ROOT = Path(__file__).resolve().parents[1]
APACHE_2_SHA256 = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"
INTEGRATION_REF = "refs/remotes/origin/epic/088-open-source-release"


class OpenSourceFiles(unittest.TestCase):
    def test_license_and_notice(self):
        self.assertEqual(
            hashlib.sha256((ROOT / "LICENSE").read_bytes()).hexdigest(),
            APACHE_2_SHA256,
        )
        notice = (ROOT / "NOTICE").read_text()
        self.assertEqual(
            notice,
            """Autop development control
Copyright 2026 The Autop Authors

This repository includes scripts and skills derived from GitHub spec-kit
(https://github.com/github/spec-kit), Copyright (c) GitHub, Inc., released
under the MIT License:

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""",
        )

    def test_readme_and_policy_files(self):
        readme = (ROOT / "README.md").read_text()
        opening = """# AUTOP development control

How Autop develops itself: the playbook, specifications and decisions that
Autop's own agents work from.

Part of [Autop](https://github.com/autop-dev/autop), the Development Autopilot.
**New here? Start at the [main repository](https://github.com/autop-dev/autop)** for
what Autop does, the architecture and how to get a first run.

- Ideas, missing workflows and setup problems: [tell us here](https://github.com/autop-dev/autop/issues/new/choose). A short description is enough.
- Security reports: see [SECURITY.md](SECURITY.md). Please do not open a public issue.
- Licence: [Apache-2.0](LICENSE).
"""
        self.assertTrue(readme.startswith(opening))

        security = (ROOT / "SECURITY.md").read_text()
        self.assertEqual(
            security,
            """# Security policy

Please report a suspected vulnerability privately:
https://github.com/autop-dev/control/security/advisories/new

Do not open a public issue, discussion or pull request for it.

Include what you can: the component and version or commit, what you did, what
happened, and what you expected. Do not include real tokens, keys or
enrolment values; describe where they appeared instead.

Autop is maintained by one person alongside their own projects. You will get
an acknowledgement, and a fix or an explanation as soon as it is practical.

Reports about the product as a whole are welcome in any Autop repository.
""",
        )

        contributing = (ROOT / "CONTRIBUTING.md").read_text()
        self.assertEqual(
            contributing,
            """# Contributing

Feedback is the most useful contribution, and you do not need to write code.

- A step in the setup confused you, a workflow is missing, or you want Autop to
  do something new: [tell us here](https://github.com/autop-dev/autop/issues/new/choose).
  Say what you were trying to get done and how you handle it today.
- A security problem: see [SECURITY.md](SECURITY.md).

Autop is maintained by one person alongside their own projects, so replies can
take a while.

## Code changes

Open an issue first for anything larger than a small fix, so the approach can be
agreed before you spend time on it. Working rules and the checks a change must
pass are in [AGENTS.md](AGENTS.md). Contributions are accepted under the
Apache-2.0 licence of this repository.
""",
        )

    def test_provenance_hashes_still_verify(self):
        existing = test_contracts.Contracts(
            "test_port_and_integration_hashes_match_shipped_files"
        )
        existing.test_port_and_integration_hashes_match_shipped_files()

    def test_no_change_under_specs_or_tooling(self):
        ref = subprocess.run(
            ["git", "rev-parse", "--verify", INTEGRATION_REF],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        if ref.returncode:
            self.skipTest(f"integration ref unavailable: {INTEGRATION_REF}")
        base = subprocess.run(
            ["git", "merge-base", "HEAD", INTEGRATION_REF],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        changed = subprocess.run(
            [
                "git",
                "diff",
                "--name-only",
                base,
                "--",
                "specs",
                ".specify",
                ".claude",
                ".agents",
                "scripts",
            ],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.splitlines()
        # US20 deliberately redacts historical specifications and the port
        # manifest; S17 still protects the executable authoring tooling.
        unexpected = [
            name
            for name in changed
            if not name.startswith("specs/")
            and name != ".specify/port-manifest.json"
        ]
        self.assertEqual(unexpected, [])


if __name__ == "__main__":
    unittest.main()
