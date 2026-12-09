#!/usr/bin/env python3
"""Decide whether a Factory triage PR may auto-merge or needs the owner's review.

Reads the drafted task files and the issue text, prints one JSON object
{"auto_merge": bool, "reasons": [...]} and always exits 0. The triage workflow
runs this from main, never from files the agent wrote.
"""

import argparse
import json
import posixpath
import re
import sys
from pathlib import Path

MAX_TASKS = 5
MAX_SCOPE_PATHS = 10
PROTECTED = (
    '.github/', '.claude/', 'scripts/', 'infra/', 'AGENTS.md', 'CLAUDE.md',
    'docs/issue-backlog-governance.md', 'backlog/config.yml',
)
VERIFY_PREFIXES = (
    'python3 -B scripts/quality.py',
    'python3 -B scripts/check.py',
    'python3 -B scripts/run_required_unittests.py',
    'python3 -B scripts/backlog_consistency.py',
    'python3 -B -m unittest',
)
TASK_FILE = re.compile(r'(^|/)backlog/tasks/task-\d+ - [^/]+\.md$')
# A whole command: an allowed prefix plus plain arguments, with no shell operators.
VERIFY_COMMAND = re.compile(
    '(?:' + '|'.join(re.escape(p) for p in VERIFY_PREFIXES) + r')(?: [A-Za-z0-9_./=:@-]+)*')
BRANCH = re.compile(r'^agent/gh-\d+-[a-z0-9][a-z0-9-]*$')


def header(text, name):
    match = re.search(rf'^{name}:[ \t]*(.*)$', text, re.MULTILINE)
    return match.group(1).strip() if match else ''


def scope_paths(scope):
    paths = []
    for part in scope.split(';'):
        part = part.strip().strip('`')
        # Backlog records are always allowed by AGENTS.md; "this task record only" is not a path.
        if not part or part.lower().startswith('this task'):
            continue
        paths.append(part)
    return paths


def named_in(issue_text, item):
    """True when the issue names this exact path, not just a longer path that starts with it."""
    pattern = r'(?<![\w./-])' + re.escape(item.rstrip('/')) + r'(?![\w/-]|\.\w)'
    return re.search(pattern, issue_text) is not None


def normalized(path):
    """Collapse ./ and .. segments; the result never starts with ./ (dot-directories are kept)."""
    return posixpath.normpath(path.strip())


def protected(path):
    path = normalized(path)
    return any(path == p.rstrip('/') or path.startswith(p if p.endswith('/') else p + '/') for p in PROTECTED)


def decide(task_files, issue_text, extra_reasons=()):
    reasons = list(extra_reasons)
    for path in task_files:
        if not TASK_FILE.search(path):
            reasons.append(f'{Path(path).name}: not a new file under backlog/tasks/')
    if not task_files:
        reasons.append('no task files were drafted')
    if len(task_files) > MAX_TASKS:
        reasons.append(f'{len(task_files)} tasks drafted (limit {MAX_TASKS})')
    total = 0
    for path in task_files:
        name = Path(path).name
        text = Path(path).read_text(encoding='utf-8')
        branch, scope, verify = header(text, 'Branch'), header(text, 'Scope'), header(text, 'Verify')
        if not BRANCH.match(branch):
            reasons.append(f'{name}: Branch is not agent/gh-N-short-name')
        if not scope:
            reasons.append(f'{name}: no Scope line')
        if not verify:
            reasons.append(f'{name}: no Verify line')
        paths = scope_paths(scope)
        total += len(paths)
        for item in paths:
            if re.search(r'[*?\[\]{}]', item) or normalized(item) in ('.', '') \
                    or normalized(item).startswith(('..', '/')):
                reasons.append(f'{name}: scope "{item}" is a wildcard or the whole repository')
            elif protected(item):
                reasons.append(f'{name}: scope "{item}" is a protected path')
            elif not named_in(issue_text, item):
                reasons.append(f'{name}: scope "{item}" is not named in the issue')
        for command in (c.strip() for c in verify.split(';') if c.strip()):
            if not VERIFY_COMMAND.fullmatch(command):
                reasons.append(f'{name}: Verify command "{command}" is not a standard check')
    if total > MAX_SCOPE_PATHS:
        reasons.append(f'{total} scope paths in total (limit {MAX_SCOPE_PATHS})')
    return {'auto_merge': not reasons, 'reasons': reasons}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--issue-file', required=True)
    parser.add_argument('--reason', action='append', default=[], help='force owner review with this reason')
    parser.add_argument('tasks', nargs='*', help='drafted backlog task files')
    args = parser.parse_args(argv)
    try:
        issue_text = Path(args.issue_file).read_text(encoding='utf-8')
        result = decide(args.tasks, issue_text, args.reason)
    except (OSError, UnicodeDecodeError) as error:
        result = {'auto_merge': False, 'reasons': [f'could not read the drafted tasks: {error}']}
    json.dump(result, sys.stdout, indent=2)
    print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
