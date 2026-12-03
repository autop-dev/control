"""Keep private project references out of the published repository."""

import hashlib
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import test_contracts

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION_REF = "refs/remotes/origin/epic/088-open-source-release"
REFERENCE_DIGESTS = frozenset(
    {
        "415dfa6871c990d64701066d24b7260a6f2849e93def7fecb5d5f0d9e8c8bdcf",
        "bc486186a1a78cdf2a7675680aaaf60b410a840c6732393fcbccd2dd5ac24907",
        "a6368fc03511d3742b2af11f15248efaaccad8a7dea5e257f7be0756c4214a0b",
        "304e70674c6427fe873f55a86bf243faa96cd28a546ae65a176d3d36dc4c2e52",
        "32ed1e64fbc58ca5c03052f14cfa7085b2696b55f0a09cdca78289aa3cca6c8f",
        "54c5aee7536a923ba6a4530b274bfe41ed453fa6368db80fa95c38a07389d905",
    }
)
TOKEN_PATTERNS = (re.compile(r"[a-z0-9]+"), re.compile(r"[a-z0-9-]+"))
LOCK_NAMES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "uv.lock"}
IMAGE_SUFFIXES = {".gif", ".ico", ".jpeg", ".jpg", ".png", ".svg", ".webp"}
PROHIBITED_REFERENCES = tuple(
    value.lower()
    for value in (
        "".join(("example-org", "/", "autopilot-core")),
        "".join(("example-org", "/", "autopilot-control")),
        "".join(("~/", "Projects")),
        "".join(("docker", "-desktop")),
    )
)
# Personal and machine values are listed by SHA-256 only: spelling them here,
# even split into pieces, would publish exactly what this guard keeps out.
# Each pattern cuts candidate substrings from a lowered line: a login, an
# email address, the first four characters of a macOS home directory name,
# and an IPv4 address.
PERSONAL_DIGESTS = frozenset(
    {
        "92134b42b19f683a850bc6bdac5454f3378d8524f1cbae2103c3c02b28bfa939",
        "2f69eac0d66a78f094ec00e96702576eb10a25a6c88a568f66d06baa1dc0e944",
        "a6d66ebd1c3e9e4e1b4f80c53369bb6d703b1b9276201ebbe62865c3856478c9",
        "72820be864cf52e765c5cda6b90ee0de2558a3dd9e422eee6c816135983d9906",
    }
)
PERSONAL_PATTERNS = (
    re.compile(r"[a-z0-9]+"),
    re.compile(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}"),
    re.compile(r"/users/[a-z0-9]{4}"),
    re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])"),
)


def tracked_text_files():
    output = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    ).stdout
    for raw_name in output.split(b"\0"):
        if not raw_name:
            continue
        path = ROOT / raw_name.decode()
        if path.is_file() and path.name not in LOCK_NAMES and path.suffix != ".lock":
            yield path


def reference_failures(paths):
    failures = []
    for path in paths:
        try:
            content = path.read_bytes()
            if b"\0" in content:
                continue
            lines = content.decode("utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for line_number, line in enumerate(lines, 1):
            lowered = line.lower()
            found = any(
                hashlib.sha256(match.group().encode()).hexdigest()
                in REFERENCE_DIGESTS
                for pattern in TOKEN_PATTERNS
                for match in pattern.finditer(lowered)
            )
            if found:
                failures.append(f"{path}:{line_number}: private reference detected")
    return failures


def personal_reference_failures(paths):
    failures = []
    for path in paths:
        try:
            content = path.read_bytes()
            if b"\0" in content:
                continue
            lines = content.decode("utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for line_number, line in enumerate(lines, 1):
            lowered = line.lower()
            found = any(value in lowered for value in PROHIBITED_REFERENCES) or any(
                hashlib.sha256(match.group().encode()).hexdigest() in PERSONAL_DIGESTS
                for pattern in PERSONAL_PATTERNS
                for match in pattern.finditer(lowered)
            )
            if found:
                failures.append(
                    f"{path}:{line_number}: personal or machine reference detected"
                )
    return failures


class ReferenceGuard(unittest.TestCase):
    def test_repository_names_no_listed_reference(self):
        self.assertEqual(reference_failures(tracked_text_files()), [])

    def test_personal_and_machine_references_removed(self):
        self.assertEqual(personal_reference_failures(tracked_text_files()), [])

    def test_personal_reference_guard_reports_location_without_value(self):
        listed_value = "".join(("~/", "Projects", "/work"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reintroduced.txt"
            path.write_text(f"safe line\n{listed_value}\n", encoding="utf-8")
            failures = personal_reference_failures([path])
        self.assertEqual(
            failures,
            [f"{path}:2: personal or machine reference detected"],
        )
        self.assertNotIn(listed_value, failures[0])

    def test_alpha_example_uses_anonymized_tenant_login(self):
        spec = (ROOT / "docs/platform-baseline/spec.md").read_text()
        self.assertIn("tenant `example-user` signs in", spec)

    def test_guard_reports_file_and_line_without_the_word(self):
        listed_word = "good" + "-sender"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reintroduced.txt"
            path.write_text(f"safe line\n{listed_word}\n", encoding="utf-8")
            failures = reference_failures([path])
        self.assertEqual(
            failures,
            [f"{path}:2: private reference detected"],
        )
        self.assertNotIn(listed_word, failures[0])

    def test_private_reference_list_removed_and_undeclared(self):
        removed = ROOT / "specs/088-open-source-release/contracts/private-references.md"
        self.assertFalse(removed.exists())
        manifest = json.loads(
            (ROOT / "specs/088-open-source-release/inputs.json").read_text()
        )
        self.assertNotIn(
            "contracts/private-references.md",
            {entry["path"] for entry in manifest["files"]},
        )

    def test_images_and_provenance_unchanged(self):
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
            ["git", "diff", "--name-only", base, "--"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.splitlines()
        self.assertEqual(
            [name for name in changed if Path(name).suffix.lower() in IMAGE_SUFFIXES],
            [],
        )
        provenance = test_contracts.Contracts(
            "test_port_and_integration_hashes_match_shipped_files"
        )
        provenance.test_port_and_integration_hashes_match_shipped_files()


if __name__ == "__main__":
    unittest.main()
