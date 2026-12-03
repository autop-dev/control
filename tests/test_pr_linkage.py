"""Native-link helper uses fake API data; never reaches GitHub."""

import copy
import importlib.util
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

PATH = Path(__file__).resolve().parents[1] / ".ai/link-issue-pr.py"
SPEC = importlib.util.spec_from_file_location("pr_linkage", PATH)
helper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(helper)


class Fake:
    def __init__(self, linked=False):
        self.linked = linked
        self.calls = []
        self.write_error = False
        self.persist = True
        self.change = lambda data: data

    def __call__(self, query, variables):
        self.calls.append((query, variables))
        if query == helper.ADD:
            self.linked = self.persist
            if self.write_error:
                raise helper.LinkError("ambiguous response")
            return {"addCloseIssueReferences": {"issue": {"id": "ISSUE"}}}
        pull = {
            "id": "PR",
            "number": 25,
            "repository": {"nameWithOwner": "autop-dev/atc"},
        }
        return self.change(
            {
                "repository": {
                    "nameWithOwner": "autop-dev/atc",
                    "issue": {
                        "id": "ISSUE",
                        "number": 21,
                        "closedByPullRequestsReferences": {
                            "nodes": [copy.deepcopy(pull)] if self.linked else [],
                            "pageInfo": {"hasNextPage": False, "endCursor": None},
                        },
                    },
                    "pullRequest": pull,
                }
            }
        )


class NativeLinkage(unittest.TestCase):
    def ensure(self, api, **kwargs):
        return helper.ensure("autop-dev/atc", 21, 25, api=api, **kwargs)

    def test_missing_link_is_added_and_read_back(self):
        api = Fake()
        self.assertEqual(self.ensure(api), "linked and verified")
        self.assertEqual(
            [call[0] for call in api.calls], [helper.READ, helper.ADD, helper.READ]
        )
        self.assertEqual(api.calls[1][1], {"issue": "ISSUE", "pr": "PR"})

    def test_existing_link_and_repeated_run_do_not_mutate(self):
        api = Fake()
        self.ensure(api)
        self.assertEqual(self.ensure(api), "already linked")
        self.assertEqual(sum(query == helper.ADD for query, _ in api.calls), 1)

    def test_check_missing_link_is_read_only(self):
        api = Fake()
        with self.assertRaisesRegex(helper.LinkError, "missing"):
            self.ensure(api, check=True)
        self.assertEqual(len(api.calls), 1)
        self.assertEqual(self.ensure(Fake(linked=True), check=True), "already linked")

    def test_ambiguous_write_reconciles_without_replay(self):
        api = Fake()
        api.write_error = True
        self.assertEqual(self.ensure(api), "linked and verified")
        self.assertEqual(sum(query == helper.ADD for query, _ in api.calls), 1)

    def test_unverified_write_fails(self):
        api = Fake()
        api.persist = False
        with self.assertRaisesRegex(helper.LinkError, "not verified"):
            self.ensure(api)

    def test_invalid_scope_or_numbers_never_call_api(self):
        for repo, issue, pr in [
            ("elsewhere/atc", 21, 25),
            ("autop-dev/atc", 0, 25),
            ("autop-dev/atc", 21, True),
        ]:
            api = Fake()
            with (
                self.subTest(repo=repo, issue=issue, pr=pr),
                self.assertRaises(helper.LinkError),
            ):
                helper.ensure(repo, issue, pr, api=api)
            self.assertEqual(api.calls, [])

    def test_unreadable_or_mismatched_read_never_mutates(self):
        for change in [
            lambda data: {},
            lambda data: {"repository": None},
            lambda data: {
                "repository": {**data["repository"], "nameWithOwner": "other/atc"}
            },
        ]:
            api = Fake()
            api.change = change
            with self.assertRaises(helper.LinkError):
                self.ensure(api)
            self.assertEqual(len(api.calls), 1)

    def test_paginated_link_is_found_without_mutation(self):
        api = Fake(linked=True)

        def pages(data):
            connection = data["repository"]["issue"]["closedByPullRequestsReferences"]
            if api.calls[-1][1]["after"] is None:
                connection.update(
                    nodes=[], pageInfo={"hasNextPage": True, "endCursor": "next"}
                )
            return data

        api.change = pages
        self.assertEqual(self.ensure(api), "already linked")
        self.assertEqual(len(api.calls), 2)

    def test_partial_and_repeated_cursor_reads_never_mutate(self):
        api = Fake()

        def truncated(data):
            data["repository"]["issue"]["closedByPullRequestsReferences"][
                "pageInfo"
            ] = {"hasNextPage": True, "endCursor": "repeated"}
            return data

        api.change = truncated
        with self.assertRaisesRegex(helper.LinkError, "pagination"):
            self.ensure(api)
        self.assertTrue(all(query == helper.READ for query, _ in api.calls))

    def test_cli_errors_do_not_disclose_raw_output_or_input(self):
        result = subprocess.CompletedProcess([], 1, "secret stdout", "secret stderr")
        with (
            patch.object(helper.subprocess, "run", return_value=result) as run,
            self.assertRaises(helper.LinkError) as error,
        ):
            helper.graphql(helper.READ, {"owner": "autop-dev"})
        self.assertNotIn("secret", str(error.exception))
        self.assertEqual(
            json.loads(run.call_args.kwargs["input"])["variables"],
            {"owner": "autop-dev"},
        )

    def test_graphql_partial_data_with_errors_is_unknown(self):
        result = subprocess.CompletedProcess(
            [], 0, json.dumps({"data": {}, "errors": [{"message": "secret"}]})
        )
        with (
            patch.object(helper.subprocess, "run", return_value=result),
            self.assertRaisesRegex(helper.LinkError, "incomplete"),
        ):
            helper.graphql(helper.READ, {})


if __name__ == "__main__":
    unittest.main()
