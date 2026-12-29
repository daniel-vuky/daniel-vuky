#!/usr/bin/env python3
"""Counts the activity of the last year for stats.py: python3 assets/collect.py stats.json

GitHub reports 0 contributions for a private profile, even to its owner. So this counts what
GitHub counts: commits on default branches, pull requests, issues, reviews and new repositories.
It needs `gh` with a token that can read the private repositories. Days follow the TZ variable.
The workflow log is public: print totals only, never the name of a repository.
"""

import json
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta

SEARCH = """query($q:String!,$login:String!,$endCursor:String){search(query:$q,type:ISSUE,first:50,after:$endCursor){
issueCount pageInfo{hasNextPage endCursor} nodes{
...on Issue{id createdAt}
...on PullRequest{id createdAt reviews(author:$login,first:100){nodes{id submittedAt}}}}}}"""


def gh(what, *args):
    """The lines `gh api` prints. Tries again after a brief error."""
    for wait in (3, 15, None):
        run = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
        if run.returncode == 0:
            return run.stdout.splitlines()
        if "HTTP 409" in run.stderr:  # an empty repository
            return []
        if wait is None:
            status = next((w for w in ("HTTP 401", "HTTP 403", "HTTP 404", "HTTP 422", "HTTP 5") if w in run.stderr), "no HTTP status")
            sys.exit(f"Could not read {what} ({status}).")
        time.sleep(wait)


def day(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone().date()


def commits(login, since):
    repos = gh("the repositories", "--paginate", "user/repos?per_page=100", "--jq", f'.[] | select(.pushed_at >= "{since}") | .full_name')

    def one(repo):
        return gh("the commits of a repository", "--paginate", f"repos/{repo}/commits?author={login}&since={since}T00:00:00Z&per_page=100",
                  "--jq", ".[] | [.sha, .commit.author.date] | @tsv")

    with ThreadPoolExecutor(4) as pool:
        found = dict(line.split("\t") for lines in pool.map(one, repos) for line in lines)
    return [day(stamp) for stamp in found.values()]


def search(login, terms, field, start, end):
    """Halves the period when it holds more than the 1000 results GitHub returns."""
    pages = [json.loads(line) for line in gh("the pull requests and issues", "graphql", "--paginate", "-f", f"query={SEARCH}", "-f", f"login={login}",
                                             "-f", f"q={terms} {field}:{start}..{end}", "--jq", ".data.search | tojson")]
    if pages[0]["issueCount"] > 1000 and start < end:
        middle = start + (end - start) // 2
        return search(login, terms, field, start, middle) + search(login, terms, field, middle + timedelta(1), end)
    return [node for page in pages for node in page["nodes"]]


def collect(login, end):
    start = end - timedelta(364)
    start -= timedelta(start.isoweekday() % 7)  # the first column is a full week, from Sunday
    since, until = start - timedelta(1), end + timedelta(1)  # GitHub filters by UTC days
    created = lambda nodes: [day(stamp) for stamp in {n["id"]: n["createdAt"] for n in nodes}.values()]
    reviewed = search(login, f"type:pr reviewed-by:{login}", "updated", since, until)
    reviews = {r["id"]: r["submittedAt"] for pr in reviewed for r in pr["reviews"]["nodes"] if r["submittedAt"]}
    kinds = {
        "commits": commits(login, since),
        "pull requests": created(search(login, f"type:pr author:{login}", "created", since, until)),
        "issues": created(search(login, f"type:issue author:{login}", "created", since, until)),
        "reviews": [day(stamp) for stamp in reviews.values()],
        "repositories": [day(stamp) for stamp in gh("the repositories", "--paginate", "user/repos?affiliation=owner&per_page=100", "--jq", ".[].created_at")],
    }
    kinds = {kind: [d for d in days if start <= d <= end] for kind, days in kinds.items()}
    count = Counter(d for days in kinds.values() for d in days)
    period = [start + timedelta(i) for i in range((end - start).days + 1)]
    return {"total": sum(count.values()), **{kind: len(days) for kind, days in kinds.items()},
            "days": [{"date": str(d), "count": count[d]} for d in period]}


if __name__ == "__main__":
    stats = collect(gh("the account", "user", "--jq", ".login")[0], date.today())
    if not stats["commits"]:
        sys.exit("Found no commits, so the token probably cannot read the repositories. Nothing was changed.")
    with open(sys.argv[1], "w", encoding="utf-8") as file:
        json.dump(stats, file)
    print({kind: value for kind, value in stats.items() if kind != "days"})
