"""Guard the Factory dispatch decision."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import factory_dispatch as d  # noqa: E402

ON = {"FACTORY_AUTOPILOT": "true"}


def task(n, ordinal="1000", status="To Do", branch=None, archived=False):
    branch = branch or f"agent/gh-{n}-x"
    return {"id": f"TASK-{n}", "archived": archived, "ac": [],
            "meta": {"status": status, "ordinal": ordinal, "assignee": [], "dependencies": [], "references": []},
            "body": f"Issue: https://github.com/vkaam/phonebuddy/issues/{n}\nBranch: {branch}\n"}


def tasks(*items):
    return {t["id"]: t for t in items}


class FactoryDispatchTests(unittest.TestCase):
    def decide(self, items, env=ON, titles=(), branches=(), check=lambda t, b: True):
        return d.decide(tasks(*items), env, list(titles), set(branches), check)

    def test_off_by_default(self):
        for env in ({}, {"FACTORY_AUTOPILOT": "false"}, {"FACTORY_AUTOPILOT": "TRUE"}, {"FACTORY_AUTOPILOT": ""}):
            self.assertIsNone(self.decide([task(1)], env=env)["task"], env)

    def test_orders_by_ordinal_then_numeric_id(self):
        picked = self.decide([task(9, "1000"), task(10, "1000"), task(30, "900"), task(2, "2000")])
        self.assertEqual(picked["task"], "TASK-30")
        picked = self.decide([task(10, "1000"), task(9, "1000")])
        self.assertEqual(picked["task"], "TASK-9")
        self.assertEqual(d.candidates(tasks(task(1, "x"), task(2, "5")))[0]["id"], "TASK-2")

    def test_only_unarchived_to_do_tasks_are_candidates(self):
        items = [task(1, status="In Progress"), task(2, status="Done"), task(3, archived=True)]
        self.assertIsNone(self.decide(items)["task"])

    def test_single_flight_while_a_task_pr_is_open(self):
        result = self.decide([task(1)], titles=["Bump x", "[TASK-5] Something"])
        self.assertIsNone(result["task"])
        self.assertIn("[TASK-5]", result["reason"])
        self.assertEqual(self.decide([task(1)], titles=["Bump x", "Fix [TASK-5] thing"])["task"], "TASK-1")

    def test_existing_branch_is_skipped_and_never_retried(self):
        items = [task(1, "1"), task(2, "2")]
        result = self.decide(items, branches=["agent/gh-1-x"])
        self.assertEqual(result["task"], "TASK-2")
        self.assertIn("already exists", result["skipped"][0])
        self.assertIsNone(self.decide(items, branches=["agent/gh-1-x", "agent/gh-2-x"])["task"])

    def test_claim_check_must_pass_and_the_next_task_is_tried(self):
        asked = []

        def check(tid, branch):
            asked.append((tid, branch))
            return tid == "TASK-2"
        result = self.decide([task(1, "1"), task(2, "2"), task(3, "3")], check=check)
        self.assertEqual(result["task"], "TASK-2")
        self.assertEqual(result["branch"], "agent/gh-2-x")
        self.assertEqual(asked, [("TASK-1", "agent/gh-1-x"), ("TASK-2", "agent/gh-2-x")])

    def test_selects_at_most_one_task_and_caps_claim_checks(self):
        many = [task(n, str(n)) for n in range(1, 40)]
        asked = []
        result = self.decide(many, check=lambda t, b: asked.append(t) or False)
        self.assertIsNone(result["task"])
        self.assertEqual(len(asked), d.MAX_CHECKS)
        self.assertEqual(self.decide(many)["task"], "TASK-1")

    def test_missing_branch_line_is_skipped(self):
        item = task(1)
        item["body"] = "Issue: https://github.com/vkaam/phonebuddy/issues/1\n"
        self.assertIsNone(self.decide([item])["task"])

    def test_nothing_to_do_says_why(self):
        self.assertIn("No eligible", self.decide([])["reason"])

    def test_open_pr_listing_at_the_limit_fails_closed(self):
        import json
        from types import SimpleNamespace
        from unittest import mock

        def fake(count):
            titles = [{"title": f"Bump {i}"} for i in range(count)]
            return mock.patch.object(d, "run", return_value=SimpleNamespace(returncode=0, stdout=json.dumps(titles)))
        with fake(d.PR_LIMIT - 1):
            self.assertEqual(len(d.live_open_pr_titles("o/r")), d.PR_LIMIT - 1)
        with fake(d.PR_LIMIT):
            with self.assertRaises(RuntimeError):
                d.live_open_pr_titles("o/r")


WORKFLOW = (ROOT / ".github/workflows/factory-dispatch.yml").read_text()
DOCS = (ROOT / "docs/issue-backlog-governance.md").read_text()


class FactoryDispatchWorkflowTests(unittest.TestCase):
    def test_triggers_are_task_pushes_hourly_schedule_and_manual(self):
        self.assertIn("branches: [main]", WORKFLOW)
        self.assertIn("- backlog/tasks/**", WORKFLOW)
        self.assertIn("schedule:\n    - cron:", WORKFLOW)
        self.assertIn("workflow_dispatch:", WORKFLOW)
        for trigger in ("pull_request:", "pull_request_target:", "issues:", "issue_comment:"):
            self.assertNotIn(trigger, WORKFLOW)
        self.assertIn("github.ref == 'refs/heads/main'", WORKFLOW)

    def test_runs_the_script_with_the_owner_token_and_kill_switch(self):
        self.assertIn("scripts/factory_dispatch.py", WORKFLOW)
        self.assertIn("GH_TOKEN: ${{ secrets.FACTORY_TOKEN }}", WORKFLOW)
        self.assertIn("FACTORY_AUTOPILOT: ${{ vars.FACTORY_AUTOPILOT }}", WORKFLOW)
        self.assertIn('permissions:\n  contents: read', WORKFLOW)
        self.assertNotIn("secrets.GITHUB_TOKEN", WORKFLOW)
        self.assertNotIn("github.token", WORKFLOW)

    def test_dispatches_factory_claim_for_at_most_one_task(self):
        self.assertEqual(WORKFLOW.count("gh workflow run"), 1)
        self.assertIn("gh workflow run factory-claim.yml", WORKFLOW)
        self.assertIn("group: factory-dispatch", WORKFLOW)
        self.assertIn("cancel-in-progress: false", WORKFLOW)
        self.assertIn("grep -Eq '^TASK-[1-9][0-9]*$'", WORKFLOW)
        self.assertNotIn("${{ inputs.", WORKFLOW)
        self.assertNotIn("github.event", WORKFLOW)

    def test_never_merges_approves_labels_or_edits(self):
        for forbidden in ("gh pr merge", "gh pr review", "gh pr ready", "gh pr edit", "gh pr create",
                          "gh issue edit", "gh label", "--add-label", "--approve", "--auto", "--admin",
                          "git push", "git commit", "--force", "push -f", "approved"):
            self.assertNotIn(forbidden, WORKFLOW)

    def test_docs_describe_the_dispatcher_switch_and_failure_handling(self):
        self.assertIn("#### Dispatch job", DOCS)
        self.assertIn("Factory dispatch", DOCS)
        self.assertIn("FACTORY_AUTOPILOT", DOCS)
        self.assertIn("claimed task fails", DOCS)


if __name__ == "__main__":
    unittest.main()
