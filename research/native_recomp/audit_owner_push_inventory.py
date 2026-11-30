#!/usr/bin/env python3
"""Conservative source-only inventory of workflows a proposed push may match.

Not an Actions expression evaluator. Positive path/branch globs are
over-approximated; exclusions are intentionally not used to suppress
candidates. Every matching workflow is shown, and private-input hints
are classified for human review, never used to authorize execution.
"""
from __future__ import annotations

import argparse
import fnmatch
from pathlib import Path
import re
import subprocess
import sys
import yaml

BRANCH = 'research/wii-native-recomp-preflight'
PRIVATE_HINTS = ('WII_ORIGINAL_', 'WII_GHIDRA_PRIVATE_ENABLED',
                 'owner-staging', 'stage_owner_wii_',
                 'stage_private_wii_')
# These are the explicitly reviewed legacy owner conditions only. Anything
# else (including an unknown if expression) stays review-required.
MANUAL = "github.event_name == 'workflow_dispatch'"
FAST = "contains(github.event.head_commit.message, '[legacy-fast-owner-run]')"


def possible_match(pattern, value):
    # fnmatch '*' includes slashes, a conservative superset of Actions '*'.
    # For '**/' also check its zero-directory alternative. Unsupported
    # Actions regex-like operators are treated as possible matches.
    if not isinstance(pattern, str) or not pattern:
        return True
    if pattern.startswith('!'):
        return False  # ignore exclusions rather than subtracting matches
    if any(c in pattern for c in ('+', '?', '[', ']', '\\')):
        return True
    return (fnmatch.fnmatchcase(value, pattern) or
            ('**/' in pattern and
             possible_match(pattern.replace('**/', '', 1), value)))


def may_trigger(document, changed, branch=BRANCH):
    events = document.get('on')
    if isinstance(events, str):
        return events == 'push'
    if isinstance(events, list):
        return 'push' in events
    if not isinstance(events, dict) or 'push' not in events:
        return False
    push = events['push']
    if not isinstance(push, dict):
        return True
    branches = push.get('branches')
    if isinstance(branches, list) and branches:
        if not any(possible_match(p, branch) for p in branches):
            return False
    if 'tags' in push and 'branches' not in push and 'branches-ignore' not in push:
        return False  # a branch push does not match a tags-only workflow
    paths = push.get('paths')
    if isinstance(paths, list) and paths:
        return any(possible_match(p, path) for p in paths for path in changed)
    return True


def private_jobs(document):
    jobs = document.get('jobs')
    if not isinstance(jobs, dict):
        return []
    out = []
    for name, body in jobs.items():
        if not isinstance(body, dict):
            continue
        if not any(hint in str(body) for hint in PRIVATE_HINTS):
            continue
        cond = body.get('if', '')
        # A manual alternative with OR may still admit a branch push.
        if not isinstance(cond, str):
            category = 'review'
        elif cond.startswith(MANUAL + ' && ') and '||' not in cond:
            category = 'manual_only'
        elif FAST in cond and '||' not in cond:
            category = 'legacy_explicit_marker'
        elif re.search(r"contains\(github\.event\.head_commit\.message, '\[v[0-9]+-owner-run\]'\)", cond):
            # Hint only; not a proof of the complete expression.
            category = 'version_marker_review'
        else:
            category = 'review'
        out.append((name, category))
    return out


def inventory(root, changed):
    if not changed:
        raise ValueError('empty prospective change set')
    folder = root / '.github/workflows'
    files = sorted((*folder.glob('*.yml'), *folder.glob('*.yaml')))
    if not files:
        raise ValueError('workflow inventory absent')
    rows = []
    for file in files:
        document = yaml.load(file.read_text(encoding='utf-8'), Loader=yaml.BaseLoader)
        if not isinstance(document, dict):
            raise ValueError('workflow shape')
        if may_trigger(document, changed):
            rows.append((file.name, private_jobs(document)))
    return len(files), rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--base', required=True)
    args = parser.parse_args()
    try:
        # Resolve the selected comparison ref before git diff. The fetched
        # primary tree and candidate HEAD are source-only repository data.
        git = ['git', '-C', str(args.root)]
        base = subprocess.check_output(git + ['rev-parse', '--verify',
                 args.base + '^{commit}'], timeout=15).strip().decode('ascii')
        if not re.fullmatch(r'[0-9a-f]{40}', base):
            raise ValueError('base identity')
        raw = subprocess.check_output(git + ['diff', '--name-only', '-z',
                 '--no-renames', base, 'HEAD', '--'], timeout=30)
        changed = tuple(p.decode('utf-8') for p in raw.split(b'\0') if p)
        total, rows = inventory(args.root, changed)
    except (OSError, ValueError, UnicodeError, yaml.YAMLError,
            subprocess.SubprocessError):
        print('OWNER_PUSH_INVENTORY valid=0')
        return 1
    print(f'OWNER_PUSH_INVENTORY valid=1 workflows={total} '
          f'changed_paths={len(changed)} candidates={len(rows)}')
    for name, jobs in rows:
        print(f'OWNER_PUSH_WORKFLOW name={name} private_hints={len(jobs)}')
        for job, category in jobs:
            print(f'OWNER_PUSH_JOB workflow={name} job={job} gate={category}')
    print('OWNER_PUSH_INVENTORY note=conservative_review_only')
    return 0


if __name__ == '__main__':
    sys.exit(main())
