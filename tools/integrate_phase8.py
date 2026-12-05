"""Import Phase 8 into a new linked worktree, preserving the existing checkout.

Only Git and the Python standard library are required. No push or merge.
"""

import argparse
import json
from pathlib import Path

try:
    from .integrate_phase7 import git, integrate as import_bundle
except ImportError:
    from integrate_phase7 import git, integrate as import_bundle


BASE_COMMIT = '34f6364ca41ca04f05e82c0e2e6bfa14cb282e74'
SOURCE_BRANCH = 'feat/final-verification'


def integrate(repository, bundle, worktree, *, branch=SOURCE_BRANCH, check_only=False,
              base_commit=BASE_COMMIT):
    if branch in ('main', 'master', 'feat/random-search', 'feat/advanced-optimization'):
        raise ValueError('Choose a new Phase 8 branch; protected branches are not modified.')
    if git(repository, 'rev-parse', 'HEAD').stdout.strip() != base_commit:
        raise ValueError('Existing checkout HEAD differs from the verified Phase 7 base. Inspect it first.')
    return import_bundle(repository, bundle, worktree, branch=branch, base_commit=base_commit,
                         check_only=check_only, source_branch=SOURCE_BRANCH)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--worktree', type=Path, required=True)
    parser.add_argument('--branch', default=SOURCE_BRANCH)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    try:
        result = integrate(args.repo, args.bundle, args.worktree,
                           branch=args.branch, check_only=args.check_only)
    except (ValueError, RuntimeError, OSError) as error:
        parser.exit(2, f'Integration stopped: {error}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
