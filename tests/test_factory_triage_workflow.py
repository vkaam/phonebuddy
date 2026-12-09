"""Guard the factory triage workflow's trigger, token and backlog-only boundaries."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / '.github/workflows/factory-triage.yml').read_text()
CLAUDE = (ROOT / '.github/workflows/claude.yml').read_text()


class FactoryTriageWorkflowTests(unittest.TestCase):
    def test_triggers_only_on_issue_labeled(self):
        self.assertIn('issues:\n    types: [labeled]', WORKFLOW)
        for trigger in ('pull_request', 'issue_comment:', 'push:', 'schedule:', 'workflow_dispatch:'):
            self.assertNotIn(trigger, WORKFLOW.split('jobs:', 1)[0].split('\non:', 1)[1])

    def test_does_not_share_an_event_with_claude_workflow(self):
        self.assertNotIn('labeled', CLAUDE)

    def test_limited_to_the_owner_adding_approved(self):
        self.assertIn(
            "github.repository == 'vkaam/phonebuddy' && github.event.label.name == 'approved' "
            "&& github.event.sender.login == github.repository_owner", WORKFLOW)

    def test_one_run_per_issue_and_permissions_are_minimal(self):
        self.assertIn('group: factory-triage-${{ github.event.issue.number }}', WORKFLOW)
        self.assertIn('permissions:\n  contents: read', WORKFLOW)
        self.assertNotIn('id-token', WORKFLOW)
        self.assertNotIn('secrets.GITHUB_TOKEN', WORKFLOW)
        # Only the Claude action gets the read-only token (its collaborator check).
        self.assertEqual(WORKFLOW.count('github.token'), 1)
        self.assertIn('github_token: ${{ github.token }}', WORKFLOW)
        self.assertIn('persist-credentials: false', WORKFLOW)

    def test_uses_owner_token_and_the_pinned_claude_action(self):
        self.assertIn('secrets.FACTORY_TOKEN', WORKFLOW)
        self.assertNotIn('FACTORY_TOKEN: ${{', WORKFLOW)
        job_env = WORKFLOW.split('    env:\n', 1)[1].split('    steps:', 1)[0]
        self.assertNotIn('secrets.', job_env)
        self.assertIn('secrets.CLAUDE_CODE_OAUTH_TOKEN', WORKFLOW)
        pin = 'anthropics/claude-code-action@acfe7992852970efb4fee683d63d628e3e52df67'
        self.assertIn(pin, WORKFLOW)
        self.assertIn(pin, CLAUDE)

    def test_skips_closed_unapproved_and_already_triaged_issues_with_a_comment(self):
        for text in ('the issue is not open.', 'no longer has the approved label.',
                     'the issue already has Backlog tasks.'):
            self.assertIn(text, WORKFLOW)
        self.assertIn('gh issue comment "$ISSUE"', WORKFLOW)
        self.assertIn('grep -rEq "^Issue: .*/issues/$ISSUE\\$" backlog', WORKFLOW)

    def test_agent_is_restricted_and_cannot_push_or_label(self):
        self.assertIn('--allowed-tools "Read,Glob,Grep,Bash(backlog:*),Bash(python3 -B scripts/backlog_consistency.py:*)"', WORKFLOW)
        self.assertNotIn('Bash(git', WORKFLOW)
        self.assertNotIn('Bash(gh', WORKFLOW)
        self.assertNotIn('--add-label', WORKFLOW)

    def test_pr_is_backlog_only_validated_and_refs_the_issue(self):
        self.assertIn("grep -v '^backlog/'", WORKFLOW)
        self.assertIn('the agent changed files outside backlog/: $OUTSIDE', WORKFLOW)
        self.assertIn('backlog_consistency.py --offline', WORKFLOW)
        self.assertLess(WORKFLOW.index('--offline > artifacts'), WORKFLOW.index('push origin'))
        self.assertIn('git add -- backlog', WORKFLOW)
        self.assertIn('Refs #$ISSUE', WORKFLOW)
        self.assertNotIn('Closes #', WORKFLOW)
        self.assertNotIn('--force', WORKFLOW)

    def test_guard_failure_names_the_offending_paths(self):
        guard = WORKFLOW.split('- name: Open the Backlog-only PR', 1)[1]
        status = "git status --porcelain --untracked-files=all -- . ':!artifacts'"
        self.assertIn('::group::Working tree after the agent', guard)
        self.assertLess(guard.index('::group::Working tree after the agent'), guard.index('CHANGED=$('))
        self.assertIn(status, guard.split('CHANGED=$(', 1)[0])
        self.assertIn("git status --porcelain -z", guard.split('CHANGED=$(', 1)[1].split('\n', 1)[0])
        self.assertIn('|| true', guard.split('OUTSIDE=$(', 1)[1].split('\n', 1)[0])

    def test_auto_merge_is_decided_by_the_checked_in_script_and_never_approves(self):
        guard = WORKFLOW.split('- name: Open the Backlog-only PR', 1)[1]
        self.assertIn('scripts/triage_automerge.py --issue-file artifacts/issue.md', guard)
        self.assertLess(guard.index('gh pr create'), guard.index('triage_automerge.py'))
        self.assertIn('gh pr merge "$PR_URL" --repo "$REPO" --auto --squash', guard)
        self.assertEqual(guard.count('gh pr merge'), 1)
        self.assertIn('Owner review needed before merge', guard)
        self.assertNotIn('--admin', guard)
        self.assertNotIn('gh pr review', guard)
        self.assertNotIn('--approve', guard)


if __name__ == '__main__':
    unittest.main()
