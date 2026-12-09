"""Guard the factory claim workflow's trigger, token and no-op boundaries."""

from pathlib import Path
import unittest


WORKFLOW = (Path(__file__).resolve().parents[1] / '.github/workflows/factory-claim.yml').read_text()


class FactoryClaimWorkflowTests(unittest.TestCase):
    def test_starts_only_from_a_manual_trigger_naming_one_task(self):
        self.assertIn('workflow_dispatch:', WORKFLOW)
        for trigger in ('pull_request:', 'pull_request_target:', 'issues:', 'issue_comment:', 'push:', 'schedule:'):
            self.assertNotIn(trigger, WORKFLOW)
        self.assertIn('task:\n        description: Task to claim', WORKFLOW)
        self.assertIn('required: true', WORKFLOW)

    def test_limited_to_the_owner_on_main(self):
        self.assertIn(
            "github.repository == 'vkaam/phonebuddy' && github.ref == 'refs/heads/main' "
            "&& github.actor == github.repository_owner", WORKFLOW)

    def test_one_run_per_task_and_inputs_never_interpolated_into_shell(self):
        self.assertIn('group: factory-claim-${{ inputs.task }}', WORKFLOW)
        self.assertIn('cancel-in-progress: false', WORKFLOW)
        self.assertIn('TASK: ${{ inputs.task }}', WORKFLOW)
        self.assertNotIn('${{ inputs.', WORKFLOW.split('steps:', 1)[1])
        self.assertIn("grep -Eq '^TASK-[1-9][0-9]*$'", WORKFLOW)

    def test_uses_owner_token_and_least_default_permissions(self):
        self.assertIn('permissions:\n  contents: read', WORKFLOW)
        self.assertIn('GH_TOKEN: ${{ secrets.FACTORY_TOKEN }}', WORKFLOW)
        self.assertNotIn('secrets.GITHUB_TOKEN', WORKFLOW)
        self.assertNotIn('github.token', WORKFLOW)

    def test_claim_check_gates_everything_and_branch_comes_from_the_task(self):
        gate = WORKFLOW.index('scripts/backlog_consistency.py --base origin/main --task')
        for later in ('git checkout -b', 'git push', 'gh pr create', 'backlog task edit'):
            self.assertGreater(WORKFLOW.index(later), gate)
        self.assertIn('"claim_verified": true', WORKFLOW)
        self.assertIn('gh issue comment "$ISSUE"', WORKFLOW)
        self.assertIn('b.field(task, "Branch")', WORKFLOW)
        self.assertNotIn('github.event.issue', WORKFLOW)

    def test_second_run_is_a_no_op_and_never_forces(self):
        self.assertIn('gh pr list --repo "$REPO" --head "$BRANCH" --state open', WORKFLOW)
        self.assertIn('nothing to do."\n            exit 0', WORKFLOW)
        self.assertIn('git ls-remote --heads origin', WORKFLOW)
        self.assertNotIn('--force', WORKFLOW)
        self.assertNotIn('push -f', WORKFLOW)

    def test_commit_is_backlog_only_and_pr_is_a_draft_that_refs_the_issue(self):
        self.assertIn("grep -v '^backlog/'", WORKFLOW)
        self.assertIn('git add -- backlog', WORKFLOW)
        self.assertIn('backlog task edit "$TASK" -s "In Progress" -a "$ASSIGNEE"', WORKFLOW)
        self.assertIn('--draft', WORKFLOW)
        self.assertIn('--title "[$TASK] $TITLE"', WORKFLOW)
        self.assertIn('Refs #$ISSUE', WORKFLOW)
        self.assertIn('Verify: $VERIFY', WORKFLOW)
        self.assertNotIn('Closes #', WORKFLOW)

    def test_guard_failure_names_the_offending_paths(self):
        guard = WORKFLOW.split('backlog task edit', 1)[1].split('git config user.name', 1)[0]
        self.assertIn('::group::Working tree after the claim edit', guard)
        self.assertLess(guard.index('::group::'), guard.index('CHANGED=$('))
        # -z so paths with spaces are not quoted, which would defeat the ^backlog/ match.
        self.assertIn("git status --porcelain -z", guard.split('CHANGED=$(', 1)[1].split('\n', 1)[0])
        self.assertIn('The claim changed nothing', guard)
        self.assertIn('The claim changed files outside backlog/: $OUTSIDE', guard)
        self.assertIn('|| true', guard.split('OUTSIDE=$(', 1)[1].split('\n', 1)[0])
        self.assertNotIn('The claim must change only files under backlog/.', WORKFLOW)


if __name__ == '__main__':
    unittest.main()
