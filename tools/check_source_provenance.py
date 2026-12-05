"""Match historical source SHA256 fingerprints to blobs in preserved Git history."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def check(repo):
    repo = Path(repo).resolve()
    versions = {}
    for study in ('pilot', 'confirmation', 'extended-intermediate', 'extended-hard'):
        metadata = json.loads((repo / 'evidence/phase7' / study / 'metadata.json').read_text())
        for name, digest in metadata['source_fingerprint'].items():
            versions.setdefault((name, digest), []).append(study)
    entries = []
    for (name, expected), studies in sorted(versions.items()):
        commits = subprocess.check_output(['git', '-C', str(repo), 'log', '--all', '--format=%H',
                                           '--', name], text=True).splitlines()
        matches = []
        for commit in commits:
            blob = subprocess.run(['git', '-C', str(repo), 'show', f'{commit}:{name}'], capture_output=True)
            if blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == expected:
                matches.append(commit)
        entries.append(dict(path=name, sha256=expected, studies=studies, matching_commits=matches))
    return dict(all_fingerprints_found=all(r['matching_commits'] for r in entries), entries=entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, default=Path('results/phase8-source-provenance.json'))
    args = parser.parse_args()
    result = check(args.repo)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(f"Source versions: {len(result['entries'])}; all found: {result['all_fingerprints_found']}")
    return 0 if result['all_fingerprints_found'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
