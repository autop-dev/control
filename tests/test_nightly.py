"""The nightly's own guards: the skip check, the token rule and script usage."""

import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/nightly.yml"
TOKEN_REF = "${{ steps.token.outputs.token }}"

PYTEST_OK = """<?xml version="1.0" encoding="utf-8"?>
<testsuites name="pytest tests"><testsuite name="pytest" errors="0" failures="0"
 skipped="0" tests="2"><testcase classname="tests.test_seam" name="a"/>
<testcase classname="tests.test_seam" name="b"/></testsuite></testsuites>
"""


class JunitNoSkips(unittest.TestCase):
    def check(self, xml, *flags):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.xml"
            if xml is not None:
                path.write_text(xml)
            script = str(ROOT / "scripts/junit_no_skips.py")
            return subprocess.run(
                [sys.executable, script, *flags, str(path)],
                capture_output=True,
                text=True,
                check=False,
            )

    def test_all_tests_ran_passes(self):
        p = self.check(PYTEST_OK)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertIn("2 test(s), 0 skipped, 0 error, 0 failure", p.stdout)

    def test_a_skip_error_or_failure_fails(self):
        for child in ("skipped", "error", "failure"):
            with self.subTest(child=child):
                xml = PYTEST_OK.replace(
                    'name="b"/>', f'name="b"><{child} message="x"/></testcase>'
                )
                self.assertEqual(self.check(xml).returncode, 1)

    def test_playwright_shaped_skip_fails(self):
        xml = (
            '<testsuites tests="1" skipped="1"><testsuite name="e2e-local.spec.ts">'
            '<testcase name="console"><skipped/></testcase></testsuite></testsuites>'
        )
        self.assertEqual(self.check(xml).returncode, 1)

    def test_fewer_cases_than_the_minimum_fails(self):
        self.assertEqual(self.check(PYTEST_OK, "--min", "2").returncode, 0)
        self.assertEqual(self.check(PYTEST_OK, "--min", "3").returncode, 1)

    def test_bad_arguments_are_usage_errors(self):
        self.assertEqual(self.check(PYTEST_OK, "--min").returncode, 2)
        self.assertEqual(self.check(PYTEST_OK, "--min", "x").returncode, 2)

    def test_no_test_cases_or_no_report_fails(self):
        self.assertEqual(self.check("<testsuites/>").returncode, 1)
        self.assertEqual(self.check(None).returncode, 1)
        self.assertEqual(self.check("not xml").returncode, 1)


class Workflow(unittest.TestCase):
    def test_seam_check_requires_both_seam_tests(self):
        self.assertIn("junit_no_skips.py --min 2 atc/seam.xml", WORKFLOW.read_text())

    def test_token_reaches_only_checkout_token_inputs(self):
        # The whole file, comments included: Actions interpolates `${{ }}`
        # inside a `#` line of a `run:` block. Whole-context reads, index
        # syntax and object filters would carry the token without naming
        # `steps.token.outputs`.
        text = WORKFLOW.read_text()
        for pattern in (
            r"toJSON\(\s*(steps|secrets)",
            r"(steps|secrets)\s*\[",
            r"(steps|secrets)\.\*",
        ):
            self.assertIsNone(re.search(pattern, text), pattern)
        refs = set(re.findall(r"steps\.token\.[\w.*]+", text))
        self.assertEqual(refs, {"steps.token.outputs.token", "steps.token.outcome"})
        lines = [
            line.strip()
            for line in text.splitlines()
            if "steps.token.outputs" in line
        ]
        self.assertEqual(lines, [f"token: {TOKEN_REF}"] * 3)

    def test_summary_lists_every_step(self):
        text = WORKFLOW.read_text()
        ids = re.findall(r"^\s+id: (\w+)$", text, re.M)
        # Every step but the summary itself carries an id.
        steps = re.findall(r"^      - (?:name|uses):", text, re.M)
        self.assertEqual(len(ids), len(steps) - 1)
        self.assertGreaterEqual(len(ids), 13)
        for step in ids:
            self.assertIn(f"=${{{{ steps.{step}.outcome }}}}", text, step)

    def test_secrets_reach_only_the_token_action(self):
        # Any expression form (`format(…, secrets.X)`) counts, not only `${{
        # secrets.X }}`.
        lines = [
            line.strip()
            for line in WORKFLOW.read_text().splitlines()
            if re.search(r"secrets\s*\.", line)
        ]
        self.assertEqual(
            lines,
            [
                "app-id: ${{ secrets.AUTOP_CI_APP_ID }}",
                "private-key: ${{ secrets.AUTOP_CI_APP_PRIVATE_KEY }}",
            ],
        )


def step_block(text, step_id):
    """The lines of the step whose `id:` is step_id, up to the next step."""
    match = re.search(
        rf"^      - name: [^\n]*\n        id: {step_id}\n((?:(?!      - ).*\n)+)",
        text,
        re.M,
    )
    return match[1] if match else None


class StartAndCheckouts(unittest.TestCase):
    """S6.1: daily and manual triggers, the App token from the two control
    secrets, and atc, runner and web at `main` as siblings."""

    def test_runs_daily_and_on_manual_dispatch(self):
        text = WORKFLOW.read_text()
        on = re.search(r"^on:\n((?:  .*\n)+)", text, re.M)
        self.assertIsNotNone(on, "on: block not found")
        self.assertEqual(
            on[1],
            '  schedule:\n    - cron: "17 3 * * *"\n  workflow_dispatch:\n',
        )
        self.assertIn("\npermissions:\n  contents: read\n\n", text)

    def test_token_is_minted_by_the_app_token_action(self):
        text = WORKFLOW.read_text()
        token = step_block(text, "token")
        self.assertIsNotNone(token, "token step not found")
        # Pinned to a commit, as every action here is.
        self.assertRegex(
            token, r"uses: actions/create-github-app-token@[0-9a-f]{40} #"
        )
        self.assertEqual(
            re.search(r"        with:\n((?:          .*\n)+)", token)[1].split("\n"),
            [
                "          app-id: ${{ secrets.AUTOP_CI_APP_ID }}",
                "          private-key: ${{ secrets.AUTOP_CI_APP_PRIVATE_KEY }}",
                "          owner: autop-dev",
                "          repositories: atc,runner,web",
                "          permission-contents: read",
                "",
            ],
        )
        # The token exists before any checkout uses it.
        self.assertLess(text.index("id: token\n"), text.index("id: atc\n"))

    def test_three_main_checkouts_are_siblings(self):
        text = WORKFLOW.read_text()
        for repo in ("atc", "runner", "web"):
            with self.subTest(repo=repo):
                block = step_block(text, repo)
                self.assertIsNotNone(block, f"{repo} checkout not found")
                self.assertRegex(block, r"uses: actions/checkout@[0-9a-f]{40} #")
                self.assertEqual(
                    re.search(r"        with:\n((?:          .*\n)+)", block)[1],
                    f"          repository: autop-dev/{repo}\n"
                    "          ref: main\n"
                    f"          path: {repo}\n"
                    f"          token: {TOKEN_REF}\n"
                    "          persist-credentials: false\n",
                )


class FailedRun(unittest.TestCase):
    """S6.5: a failed run uploads pytest output and Playwright traces for 7
    days, and the summary names the failing step."""

    def test_failed_run_uploads_test_output_for_seven_days(self):
        text = WORKFLOW.read_text()
        upload = step_block(text, "upload")
        self.assertIsNotNone(upload, "upload step not found")
        # A failed step, or a cancel (which a job timeout is), uploads; a green
        # run uploads nothing.
        self.assertIn("if: ${{ failure() || cancelled() }}", upload)
        self.assertIn("uses: actions/upload-artifact@", upload)
        self.assertIn("retention-days: 7\n", upload)
        paths = re.search(r"path: \|\n((?:            .*\n)+)", upload)
        self.assertIsNotNone(paths, "upload paths not found")
        self.assertEqual(
            paths[1].split(),
            ["atc/seam.xml", "atc/seam.log", "web/test-results/"],
        )
        # Those paths are where the test steps write: pytest's output and
        # junit report in atc, and the console's junit report beside the
        # Playwright traces (web's config retains them on failure) under
        # web's test-results/.
        seam = step_block(text, "seam")
        self.assertIn("--junitxml=seam.xml 2>&1 | tee seam.log", seam)
        self.assertIn("working-directory: atc", seam)
        self.assertIn(
            'PLAYWRIGHT_JUNIT_OUTPUT_FILE="$web_dir/test-results/e2e-local.xml"',
            (ROOT / "scripts/nightly-e2e.sh").read_text(),
        )
        # The upload step is skipped on success, so it sits after every test
        # step and before the summary.
        order = [
            text.index(f"id: {step}\n")
            for step in ("seam", "seam_ran", "console", "upload")
        ]
        self.assertEqual(order, sorted(order))
        self.assertLess(order[-1], text.index("- name: Job summary"))

    def run_summary(self, outcomes):
        text = WORKFLOW.read_text()
        match = re.search(
            r"^      - name: Job summary\n        if: \$\{\{ always\(\) \}\}\n"
            r"        env:\n          OUTCOMES: \|-\n((?:            .*\n)+)"
            r"        run: \|\n((?:          .*\n)+)",
            text,
            re.M,
        )
        self.assertIsNotNone(match, "summary step not found")
        lines = [line[12:] for line in match[1].splitlines()]
        # Stand in for Actions' interpolation of each `steps.<id>.outcome`.
        env = "\n".join(
            re.sub(
                r"\$\{\{ steps\.(\w+)\.outcome \}\}",
                lambda m: outcomes.get(m[1], ""),
                line,
            )
            for line in lines
        )
        body = "".join(line[10:] + "\n" for line in match[2].splitlines())
        with tempfile.TemporaryDirectory() as tmp:
            summary = Path(tmp) / "summary.md"
            p = subprocess.run(
                ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", body],
                env={"PATH": "/usr/bin:/bin", "OUTCOMES": env,
                     "GITHUB_STEP_SUMMARY": str(summary)},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            return summary.read_text().splitlines()

    def test_summary_names_the_failing_steps(self):
        lines = self.run_summary(
            {
                "token": "success",
                "seam": "failure",
                "seam_ran": "failure",
                "console": "cancelled",
                "upload": "success",
            }
        )
        self.assertEqual(lines[0], "### Nightly cross-repo run")
        self.assertIn("- Seam tests: failure", lines)
        self.assertIn("- Console end-to-end: cancelled", lines)
        self.assertIn("- Upload test output: success", lines)
        # A step that never ran (here the install) still gets a line.
        self.assertIn("- Install atc and runner: not run", lines)
        self.assertEqual(
            lines[-1],
            "**Failed:** Seam tests, Seam ran every test, Console end-to-end",
        )

    def test_green_summary_names_no_failure(self):
        lines = self.run_summary({})
        self.assertFalse([ln for ln in lines if ln.startswith("**Failed:**")])


class SnapshotStep(unittest.TestCase):
    """S6.4: the workflow's own `run:` block, in a fake workspace."""

    ATC = "atc/openapi.json"
    WEB = "web/tests/support/openapi.json"
    REFRESH = "cp ../atc/openapi.json tests/support/openapi.json"

    def run_step(self, atc, web):
        match = re.search(
            r"^        id: snapshot\n        run: \|\n((?:          .*\n)+)",
            WORKFLOW.read_text(),
            re.M,
        )
        self.assertIsNotNone(match, "snapshot step not found")
        body = "".join(line[10:] + "\n" for line in match[1].splitlines())
        with tempfile.TemporaryDirectory() as tmp:
            for rel, content in ((self.ATC, atc), (self.WEB, web)):
                if content is not None:
                    path = Path(tmp) / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content)
            # How Actions runs `shell: bash`.
            return subprocess.run(
                ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", body],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_identical_copies_pass(self):
        p = self.run_step('{"paths": {}}', '{"paths": {}}')
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("::error::", p.stdout)

    def test_differing_or_missing_copies_fail_naming_both_and_the_refresh(self):
        cases = {
            "differ": ('{"paths": {}}', '{"paths": {"/x": {}}}'),
            "atc missing": (None, '{"paths": {}}'),
            "web missing": ('{"paths": {}}', None),
            "both missing": (None, None),
        }
        for case, (atc, web) in cases.items():
            with self.subTest(case=case):
                p = self.run_step(atc, web)
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                error = [ln for ln in p.stdout.splitlines() if "::error::" in ln]
                self.assertEqual(len(error), 1, p.stdout)
                for text in (self.ATC, self.WEB, self.REFRESH):
                    self.assertIn(text, error[0])


def run_body(step_id):
    """A step's `run:` script, one line or a `|` block, as Actions runs it."""
    block = step_block(WORKFLOW.read_text(), step_id)
    if block is None:
        return None
    multi = re.search(r"^        run: \|\n((?:          .*\n)+)", block, re.M)
    if multi:
        return "".join(line[10:] + "\n" for line in multi[1].splitlines())
    return re.search(r"^        run: (.+)$", block, re.M)[1] + "\n"


def run_bash(body, cwd, env):
    # How Actions runs `shell: bash`: pipefail is what turns a failing
    # `pytest … | tee` into a failed step.
    return subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", body],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


# `python -m venv DIR` on PATH: copies in a pip that records the checkout it
# runs in and its arguments, and fails when an argument equals $PIP_FAIL.
FAKE_VENV_PYTHON = """#!/bin/sh
[ "$1 $2" = "-m venv" ] || exit 64
mkdir -p "$3/bin"
cp "$FAKE_PIP" "$3/bin/pip"
"""

FAKE_PIP = """#!/bin/sh
echo "$(basename "$PWD") pip $*" >> "$CALLS"
for arg in "$@"; do [ "$arg" != "${PIP_FAIL:-}" ] || exit 1; done
"""

# atc's venv pytest: records its arguments and database, prints a line for the
# log, writes the junit report it was asked for and exits with $SEAM_EXIT.
FAKE_PYTEST = """#!/bin/sh
echo "pytest $* db=$ATC_TEST_DATABASE_URL" >> "$CALLS"
echo "seam output"
for arg in "$@"; do
  case "$arg" in --junitxml=*) printf '%s' "$SEAM_XML" > "${arg#--junitxml=}" ;; esac
done
exit "$SEAM_EXIT"
"""


class SeamStep(unittest.TestCase):
    """S6.2: atc's venv gets the runner package, the seam runs atc's
    tests/test_seam.py against the service database, and a failure, a skip or
    a missing seam test fails the run. The steps' own `run:` blocks, in a fake
    workspace."""

    def workspace(self, tmp):
        tools = tmp / "tools"
        for name, body in (("python", FAKE_VENV_PYTHON), ("pip", FAKE_PIP)):
            path = tools / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body)
            path.chmod(0o755)
        for repo in ("atc", "runner"):
            (tmp / repo).mkdir()
        env = dict(
            os.environ,
            PATH=f"{tools}{os.pathsep}{os.environ['PATH']}",
            CALLS=str(tmp / "calls.log"),
            FAKE_PIP=str(tools / "pip"),
            GITHUB_ENV=str(tmp / "github_env"),
        )
        return env

    def calls(self, tmp):
        log = tmp / "calls.log"
        return log.read_text().splitlines() if log.exists() else []

    def test_install_puts_the_runner_into_atc_venv_and_exports_its_autop(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            p = run_bash(run_body("install"), tmp, self.workspace(tmp))
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(
                self.calls(tmp),
                [
                    "atc pip install -q -r requirements.txt -r requirements-dev.txt",
                    "atc pip install -q -e ../runner",
                    "runner pip install -q -e .[dev]",
                ],
            )
            self.assertEqual(
                (tmp / "github_env").read_text(),
                f"RUNNER_BIN={tmp.resolve() / 'runner/.venv/bin/autop'}\n",
            )

    def test_a_failed_install_fails_the_step_and_exports_nothing(self):
        for fail in ("requirements.txt", "../runner", ".[dev]"):
            with self.subTest(fail=fail), tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                env = dict(self.workspace(tmp), PIP_FAIL=fail)
                p = run_bash(run_body("install"), tmp, env)
                self.assertNotEqual(p.returncode, 0)
                self.assertFalse((tmp / "github_env").exists())

    def test_seam_steps_run_only_after_a_successful_install(self):
        self.assertIn("defaults:\n  run:\n    shell: bash\n", WORKFLOW.read_text())
        for step in ("seam", "seam_ran"):
            block = step_block(WORKFLOW.read_text(), step)
            self.assertIn(
                "if: ${{ !cancelled() && steps.install.outcome == 'success' }}",
                block,
            )
            self.assertNotIn("continue-on-error", block)

    def run_seam(self, xml, exit_code):
        """The seam step, then its skip check, on a fake pytest's report."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            pytest = tmp / "atc/.venv/bin/pytest"
            pytest.parent.mkdir(parents=True)
            pytest.write_text(FAKE_PYTEST)
            pytest.chmod(0o755)
            (tmp / "scripts").mkdir()
            (tmp / "scripts/junit_no_skips.py").write_text(
                (ROOT / "scripts/junit_no_skips.py").read_text()
            )
            block = step_block(WORKFLOW.read_text(), "seam")
            db = re.search(r"^          ATC_TEST_DATABASE_URL: (\S+)$", block, re.M)
            self.assertIsNotNone(db, "seam database not set")
            env = dict(
                os.environ,
                ATC_TEST_DATABASE_URL=db[1],
                CALLS=str(tmp / "calls.log"),
                SEAM_XML=xml,
                SEAM_EXIT=str(exit_code),
            )
            self.assertIn("working-directory: atc\n", block)
            seam = run_bash(run_body("seam"), tmp / "atc", env)
            ran = run_bash(run_body("seam_ran"), tmp, env)
            log = (tmp / "atc/seam.log").read_text()
            return seam, ran, self.calls(tmp), log

    def test_seam_runs_atc_seam_tests_against_the_service_database(self):
        seam, ran, calls, log = self.run_seam(PYTEST_OK, 0)
        self.assertEqual(seam.returncode, 0, seam.stdout + seam.stderr)
        self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
        self.assertEqual(
            calls,
            [
                "pytest tests/test_seam.py -v -rs --junitxml=seam.xml "
                "db=postgresql://atc:atc@127.0.0.1:5433/atc_test"
            ],
        )
        # The output is in the log and in the file the failed run uploads.
        self.assertIn("seam output", seam.stdout)
        self.assertEqual(log, "seam output\n")

    def test_a_failing_seam_fails_both_steps_through_tee(self):
        xml = PYTEST_OK.replace(
            'name="b"/>', 'name="b"><failure message="x"/></testcase>'
        )
        seam, ran, _, log = self.run_seam(xml, 1)
        self.assertEqual(seam.returncode, 1, seam.stdout + seam.stderr)
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        self.assertEqual(log, "seam output\n")

    def test_a_skipped_or_missing_seam_test_fails_the_check(self):
        cases = {
            "skipped": PYTEST_OK.replace(
                'name="b"/>', 'name="b"><skipped message="x"/></testcase>'
            ),
            "one test": PYTEST_OK.replace(
                '<testcase classname="tests.test_seam" name="b"/>', ""
            ),
            "empty report": "",
        }
        for case, xml in cases.items():
            with self.subTest(case=case):
                # pytest exits 0 on a skip, so only the check can turn it red.
                seam, ran, _, _ = self.run_seam(xml, 0)
                self.assertEqual(seam.returncode, 0, seam.stdout + seam.stderr)
                self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)


class NightlyE2eScript(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run(
            ["bash", str(ROOT / "scripts/nightly-e2e.sh"), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_wrong_argument_count_is_usage(self):
        p = self.run_script("a", "b")
        self.assertEqual(p.returncode, 2)
        self.assertIn("usage:", p.stderr)

    def test_missing_runner_binary_refuses_before_any_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self.run_script(
                tmp, tmp, f"{tmp}/nope/autop", "postgresql://127.0.0.1/x"
            )
        self.assertEqual(p.returncode, 2)
        self.assertIn("is not an executable", p.stderr)

    def test_non_loopback_database_refuses_before_migrating(self):
        urls = (
            "postgresql://atc:atc@db.example.com:5432/atc",
            "postgresql://atc:atc@127.0.0.1:5433/atc?host=db.example.com",
            "postgresql://atc:atc@127.0.0.1:5433/atc?hostaddr=10.0.0.5",
            "postgresql://atc:atc@127.0.0.1:5433,db.example.com:5432/atc",
            "postgresql://atc:atc@[::1]:5433,[2001:db8::1]:5432/atc",
            # A service file under HOME can carry a remote hostaddr.
            "postgresql://atc:atc@127.0.0.1:5433/atc?service=remote",
            "postgresql://atc:atc@127.0.0.1:5433/atc?servicefile=/tmp/s.conf",
            "postgresql://127.0.0.1:5433/atc?sslmode=disable&service=",
            # libpq reads the userinfo `@` past a `#` or `?`: db.example.com is
            # the host, while urlparse sees 127.0.0.1.
            "postgresql://127.0.0.1#@db.example.com:5432/atc",
            "postgresql://127.0.0.1?@db.example.com:5432/atc",
            "postgresql://127.0.0.1:5433/atc#x",
        )
        for url in urls:
            with self.subTest(url=url), tempfile.TemporaryDirectory() as tmp:
                # atc's venv python records any call: migrate must never run.
                bin_dir = Path(tmp) / ".venv/bin"
                bin_dir.mkdir(parents=True)
                for name, body in (("python", f"touch {tmp}/ran"), ("autop", "")):
                    (bin_dir / name).write_text(f"#!/bin/sh\n{body}\n")
                    (bin_dir / name).chmod(0o755)
                p = self.run_script(tmp, tmp, str(bin_dir / "autop"), url)
                self.assertEqual(p.returncode, 2)
                self.assertIn("must point at a loopback host", p.stderr)
                self.assertFalse((Path(tmp) / "ran").exists())


def port_free(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


# atc's venv python: answers migrate, dev_session.py and the secret one-liners,
# recording each call with the environment the plane sees.
FAKE_PYTHON = """#!/bin/sh
echo "python $* db=$ATC_DATABASE_URL canary=${{NIGHTLY_CANARY:-}}" >> {log}
case "$1" in
  scripts/dev_session.py) echo '{{"cookie": "seeded"}}' ;;
  -c) echo 00ff ;;
esac
"""

# atc's uvicorn: a real HTTP server on :8000 whose /healthz answers, so the
# script's readiness wait and its final curl talk to it. It records whether
# the throwaway Coder App key is an owner-only PEM, and its path last.
FAKE_UVICORN = """#!/usr/bin/env python3
import http.server, os, stat, sys
with open({log!r}, "a") as f:
    env = " ".join(f"{{k}}={{os.environ.get(k, '')}}" for k in (
        "ATC_DATABASE_URL", "ATC_PUBLIC_URL", "ATC_WEB_ORIGIN",
        "ATC_GITHUB_API_URL", "ATC_CODER_APP_ID", "ATC_CODER_BOT_USER_ID",
        "NIGHTLY_CANARY"))
    key = os.environ.get("ATC_CODER_PRIVATE_KEY_PATH", "")
    try:
        with open(key) as k:
            pem = k.read().startswith("-----BEGIN")
        pem = pem and stat.S_IMODE(os.stat(key).st_mode) == 0o600
    except OSError:
        pem = False
    f.write("uvicorn " + " ".join(sys.argv[1:]) + " " + env
            + " secret=" + str(bool(os.environ.get("ATC_SESSION_SECRET")))
            + " webhook=" + str(bool(os.environ.get("ATC_CODER_WEBHOOK_SECRET")))
            + " pem=" + str(pem) + " key=" + key + "\\n")
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == "/healthz" else 404)
        self.end_headers()
        self.wfile.write(b'{{"protocol_min": 1}}')
    def log_message(self, *a):
        pass
http.server.HTTPServer(("127.0.0.1", 8000), H).serve_forever()
"""

# npm and npx on PATH: `playwright test` records its environment and writes
# the junit report the mode asks for.
FAKE_NPX = """#!/bin/sh
echo "npx $*" >> {log}
[ "$2" = test ] || exit 0
echo "playwright E2E_LOCAL=$E2E_LOCAL AUTOP_BIN=$AUTOP_BIN VITE_API_URL=$VITE_API_URL E2E_PORT=$E2E_PORT" >> {log}
mkdir -p "$(dirname "$PLAYWRIGHT_JUNIT_OUTPUT_FILE")"
case {mode} in
  pass) case='<testcase name="console"/>' ;;
  skip) case='<testcase name="console"><skipped/></testcase>' ;;
  fail) case='<testcase name="console"><failure message="x"/></testcase>' ;;
esac
echo "<testsuites><testsuite name=\\"e2e\\">$case</testsuite></testsuites>" \\
  > "$PLAYWRIGHT_JUNIT_OUTPUT_FILE"
[ {mode} != fail ]
"""


@unittest.skipUnless(
    port_free(8000) and port_free(4173), "ports 8000 and 4173 must be free"
)
@unittest.skipUnless(shutil.which("openssl"), "the script generates a key")
class NightlyE2eAccepted(unittest.TestCase):
    """S6.3 on an accepted invocation: migrate, seed, plane readiness, then
    Playwright with the seed and AUTOP_BIN, and its outcome decides the
    script's, a skip included. Fakes stand in for atc, npm and Playwright."""

    def run_script(self, mode):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            log = tmp / "calls.log"
            atc, web, tools = tmp / "atc", tmp / "web", tmp / "tools"
            web.mkdir()
            fakes = {
                atc / ".venv/bin/python": FAKE_PYTHON.format(log=log),
                atc / ".venv/bin/uvicorn": FAKE_UVICORN.format(log=str(log)),
                tmp / "runner/autop": "#!/bin/sh\n",
                tools / "npm": f'#!/bin/sh\necho "npm $*" >> {log}\n',
                tools / "npx": FAKE_NPX.format(log=log, mode=mode),
            }
            for path, body in fakes.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body)
                path.chmod(0o755)
            env = dict(os.environ, NIGHTLY_CANARY="leak")
            env["PATH"] = f"{tools}{os.pathsep}{env['PATH']}"
            p = subprocess.run(
                ["bash", str(ROOT / "scripts/nightly-e2e.sh"), "atc", "web",
                 "runner/autop", "postgresql://atc:atc@127.0.0.1:5433/atc_e2e"],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                check=False,
                timeout=60,
            )
            calls = log.read_text().splitlines() if log.exists() else []
            report = web / "test-results/e2e-local.xml"
            # The trap stopped the plane, whatever the outcome.
            self.assertTrue(port_free(8000), "uvicorn still serves :8000")
            return p, calls, report.exists(), tmp

    def test_green_run_migrates_seeds_waits_and_runs_the_spec(self):
        p, calls, reported, tmp = self.run_script("pass")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(reported)
        db = "db=postgresql://atc:atc@127.0.0.1:5433/atc_e2e"
        # Installs, then migrate, seed, session and webhook secrets, the
        # plane, the spec.
        self.assertEqual(
            [c.split()[0] for c in calls],
            ["npm", "npx", "python", "python", "python", "python", "uvicorn",
             "npx", "playwright"],
        )
        self.assertEqual(calls[0], "npm ci")
        self.assertEqual(calls[2], f"python -m atc.db.migrate {db} canary=")
        self.assertEqual(calls[3], f"python scripts/dev_session.py {db} canary=")
        self.assertEqual(calls[1], "npx playwright install --with-deps chromium")
        for secret in calls[4:6]:
            self.assertTrue(secret.startswith("python -c import secrets; "))
        # The plane gets only its ATC_* settings, a session secret, a throwaway
        # Coder App (spec 027's `/claim` needs one), and none of the caller's
        # environment.
        plane, _, key = calls[6].partition(" key=")
        self.assertEqual(
            plane,
            "uvicorn atc.app:app --host 127.0.0.1 --port 8000 "
            "--timeout-graceful-shutdown 5 "
            "ATC_DATABASE_URL=postgresql://atc:atc@127.0.0.1:5433/atc_e2e "
            "ATC_PUBLIC_URL=http://127.0.0.1:8000 "
            "ATC_WEB_ORIGIN=http://127.0.0.1:4173 "
            "ATC_GITHUB_API_URL=http://127.0.0.1:9 "
            "ATC_CODER_APP_ID=1 ATC_CODER_BOT_USER_ID=1 NIGHTLY_CANARY= "
            "secret=True webhook=True pem=True",
        )
        # The trap removed the key and its directory with the plane.
        self.assertTrue(key)
        self.assertFalse(Path(key).parent.exists())
        self.assertEqual(
            calls[7],
            "npx playwright test tests/e2e-local.spec.ts --retries=0 "
            "--reporter=list,junit",
        )
        # The seed reaches the spec, AUTOP_BIN is absolute, the build targets
        # the local plane, and E2E_PORT pins the preview to the origin the
        # plane admits.
        self.assertEqual(
            calls[8],
            f'playwright E2E_LOCAL={{"cookie": "seeded"}} '
            f"AUTOP_BIN={tmp.resolve() / 'runner/autop'} "
            "VITE_API_URL=http://127.0.0.1:8000 E2E_PORT=4173",
        )
        self.assertIn('"protocol_min": 1', p.stdout)
        self.assertNotIn("seeded", p.stdout + p.stderr)
        self.assertNotIn("--- uvicorn log ---", p.stdout)

    def test_a_failing_spec_fails_the_step(self):
        p, calls, _, _ = self.run_script("fail")
        self.assertNotEqual(p.returncode, 0)
        self.assertTrue(calls[-1].startswith("playwright "))
        self.assertIn("--- uvicorn log ---", p.stdout)

    def test_a_skipped_spec_fails_the_step(self):
        p, calls, reported, _ = self.run_script("skip")
        self.assertTrue(reported)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("1 skipped", p.stdout)


if __name__ == "__main__":
    unittest.main()
