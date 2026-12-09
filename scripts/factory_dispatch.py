#!/usr/bin/env python3
"""Pick the next Backlog task for Factory claim to claim, or say why none.

Prints {"task": "TASK-n" | null, "branch": ..., "reason": ...} and exits 0. The
Factory dispatch workflow runs this from main and dispatches Factory claim for
the named task. It never claims, pushes, merges or edits anything itself.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backlog_consistency as b  # noqa: E402

MAX_CHECKS = 20
CLAIM_TITLE = re.compile(r"^\[TASK-[1-9][0-9]*\]")


def ordinal(task):
    try:
        return float(task["meta"].get("ordinal"))
    except (TypeError, ValueError):
        return float("inf")


def candidates(tasks):
    """To Do tasks, oldest first: Backlog ordinal, then numeric id."""
    todo = [t for t in tasks.values() if not t["archived"] and t["meta"]["status"] == "To Do"]
    return sorted(todo, key=lambda t: (ordinal(t), int(t["id"].split("-")[1])))


def decide(tasks, env, open_pr_titles, remote_branches, claim_check):
    """claim_check(task_id, branch) -> bool; remote_branches is a set of branch names."""
    if env.get("FACTORY_AUTOPILOT") != "true":
        return {"task": None, "reason": "FACTORY_AUTOPILOT is not true."}
    busy = [t for t in open_pr_titles if CLAIM_TITLE.match(t)]
    if busy:
        return {"task": None, "reason": f"A task PR is already open: {busy[0]}"}
    skipped, checked = [], 0
    for task in candidates(tasks):
        tid = task["id"]
        branch = b.field(task, "Branch")
        if not branch:
            skipped.append(f"{tid}: no Branch line")
        elif branch in remote_branches:
            skipped.append(f"{tid}: branch {branch} already exists")
        elif checked >= MAX_CHECKS:
            skipped.append("claim check limit reached")
            break
        else:
            checked += 1
            if claim_check(tid, branch):
                return {"task": tid, "branch": branch, "reason": "Next eligible task.", "skipped": skipped}
            skipped.append(f"{tid}: claim check did not pass")
    return {"task": None, "reason": "No eligible To Do task.", "skipped": skipped}


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=120)


PR_LIMIT = 200


def live_open_pr_titles(repo):
    out = run("gh", "pr", "list", "--repo", repo, "--state", "open", "--limit", str(PR_LIMIT), "--json", "title")
    if out.returncode:
        raise RuntimeError("could not list open pull requests")
    titles = [p["title"] for p in json.loads(out.stdout)]
    if len(titles) >= PR_LIMIT:
        # The listing may be truncated, so it cannot prove that no task PR is open.
        raise RuntimeError(f"{PR_LIMIT} or more open pull requests; cannot confirm none is a task PR")
    return titles


def live_remote_branches():
    out = run("git", "ls-remote", "--heads", "origin")
    if out.returncode:
        raise RuntimeError("could not list remote branches")
    return {line.split("refs/heads/", 1)[1] for line in out.stdout.splitlines() if "refs/heads/" in line}


def live_claim_check(task, branch):
    return run(sys.executable, "-B", str(Path(__file__).with_name("backlog_consistency.py")),
               "--base", "origin/main", "--task", task, "--branch", branch).returncode == 0


def main():
    repo = os.environ.get("GITHUB_REPOSITORY", "vkaam/phonebuddy")
    try:
        if os.environ.get("FACTORY_AUTOPILOT") != "true":
            result = {"task": None, "reason": "FACTORY_AUTOPILOT is not true."}
        else:
            tasks = b.load_tasks(b.ROOT, "origin/main")
            result = decide(tasks, os.environ, live_open_pr_titles(repo), live_remote_branches(), live_claim_check)
    except (b.EvidenceError, RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        # Fail closed: never name a task when the evidence could not be read.
        result = {"task": None, "reason": f"Evidence could not be read: {error}"}
    json.dump(result, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
