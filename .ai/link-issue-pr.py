#!/usr/bin/env python3
"""Ensure one explicit AUTOP issue/PR pair has a native GitHub association.

Interactive helper using the operator's existing gh session; not a runner
credential fallback or a replacement for ATC's scoped durable outbox.
"""

import argparse
import json
import subprocess
import sys

REPOS = {
    f"autop-dev/{name}"
    for name in ("control", "atc", "runner", "web", "landing", "skills")
}
READ = """
query($owner:String!, $name:String!, $issue:Int!, $pr:Int!, $after:String) {
  repository(owner:$owner, name:$name) {
    nameWithOwner
    issue(number:$issue) {
      id number
      closedByPullRequestsReferences(first:100, after:$after, includeClosedPrs:true) {
        nodes { id number repository { nameWithOwner } }
        pageInfo { hasNextPage endCursor }
      }
    }
    pullRequest(number:$pr) { id number repository { nameWithOwner } }
  }
}
"""
ADD = """
mutation($issue:ID!, $pr:ID!) {
  addCloseIssueReferences(input:{issueId:$issue, pullRequestIds:[$pr]}) {
    issue { id }
  }
}
"""


class LinkError(Exception):
    """Bounded diagnostic, never raw GitHub or CLI output."""


def graphql(query, variables):
    request = json.dumps({"query": query, "variables": variables})
    try:
        result = subprocess.run(
            ["gh", "api", "--hostname", "github.com", "graphql", "--input", "-"],
            input=request,
            text=True,
            capture_output=True,
            timeout=45,
            check=False,
        )
        if result.returncode:
            raise LinkError("GitHub request failed; check gh access and retry")
        response = json.loads(result.stdout)
        if not isinstance(response, dict) or response.get("errors"):
            raise LinkError("GitHub returned an incomplete or rejected response")
        data = response.get("data")
        if not isinstance(data, dict):
            raise LinkError("GitHub returned no usable data")
        return data
    except (OSError, subprocess.TimeoutExpired, ValueError) as from_error:
        raise LinkError("GitHub request unavailable or unreadable") from from_error


def association(api, repo, issue, pr):
    """Read complete native evidence; an unknown result is never absence."""
    owner, name = repo.split("/")
    after = None
    seen = set()
    identities = None
    linked = False
    for _ in range(100):
        data = api(
            READ,
            {"owner": owner, "name": name, "issue": issue, "pr": pr, "after": after},
        )
        try:
            repository = data["repository"]
            item, pull = repository["issue"], repository["pullRequest"]
            pair = (item["id"], pull["id"])
            if (
                repository["nameWithOwner"] != repo
                or item["number"] != issue
                or pull["number"] != pr
                or pull["repository"]["nameWithOwner"] != repo
                or not all(isinstance(value, str) and value for value in pair)
                or (identities is not None and pair != identities)
            ):
                raise LinkError("Issue/PR identity does not match the explicit pair")
            identities = pair
            connection = item["closedByPullRequestsReferences"]
            nodes, page = connection["nodes"], connection["pageInfo"]
            if not isinstance(nodes, list) or type(page["hasNextPage"]) is not bool:
                raise LinkError("Native association read is incomplete")
            for node in nodes:
                if (
                    node["id"] == pull["id"]
                    and node["number"] == pr
                    and node["repository"]["nameWithOwner"] == repo
                ):
                    linked = True
            if not page["hasNextPage"]:
                return identities, linked
            after = page["endCursor"]
            if not isinstance(after, str) or not after or after in seen:
                raise LinkError("Native association pagination is incomplete")
            seen.add(after)
        except (KeyError, TypeError) as error:
            raise LinkError("Native association read is incomplete") from error
    raise LinkError("Native association exceeds the bounded page limit")


def ensure(repo, issue, pr, *, check=False, api=graphql):
    if (
        repo not in REPOS
        or type(issue) is not int
        or type(pr) is not int
        or min(issue, pr) < 1
    ):
        raise LinkError(
            "Use an explicit AUTOP repository and positive issue/PR numbers"
        )
    identities, linked = association(api, repo, issue, pr)
    if linked:
        return "already linked"
    if check:
        raise LinkError("Native issue/PR association is missing")
    write_error = None
    try:
        api(ADD, {"issue": identities[0], "pr": identities[1]})
    except LinkError as error:
        # A failed response may follow a successful mutation. Reconcile once;
        # never blindly replay. A new invocation starts with the same read.
        write_error = error
    current, linked = association(api, repo, issue, pr)
    if current != identities or not linked:
        raise LinkError(
            "Native association not verified; retry starts with a read"
        ) from write_error
    return "linked and verified"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, choices=sorted(REPOS))
    parser.add_argument("--issue", required=True, type=int)
    parser.add_argument("--pr", required=True, type=int)
    parser.add_argument("--check", action="store_true", help="verify only; no mutation")
    args = parser.parse_args(argv)
    try:
        result = ensure(args.repo, args.issue, args.pr, check=args.check)
    except LinkError as error:
        print(f"Native linkage failed: {error}", file=sys.stderr)
        return 1
    print(f"{args.repo} issue #{args.issue} / PR #{args.pr}: {result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
