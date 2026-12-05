"""Phase 8 imports use the verified base and preserve the existing checkout."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.integrate_phase8 import integrate


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True,
                                   stderr=subprocess.DEVNULL).strip()


class TestPhase8Delivery(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.repo = self.root / 'existing repo'
        self.repo.mkdir()
        git(self.repo, 'init', '-b', 'feat/advanced-optimization')
        git(self.repo, 'config', 'user.name', 'Test Fixture')
        git(self.repo, 'config', 'user.email', 'fixture@example.invalid')
        (self.repo / 'keep.txt').write_text('phase7')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'phase7 fixture')
        self.base = git(self.repo, 'rev-parse', 'HEAD')
        git(self.repo, 'branch', 'main')
        git(self.repo, 'switch', '-c', 'feat/final-verification')
        (self.repo / 'new.txt').write_text('phase8')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'phase8 fixture')
        self.target = git(self.repo, 'rev-parse', 'HEAD')
        self.bundle = self.root / 'phase8.bundle'
        git(self.repo, 'bundle', 'create', str(self.bundle), 'feat/final-verification', '^' + self.base)
        git(self.repo, 'switch', 'feat/advanced-optimization')
        self.destination = self.root / 'new worktree'

    def tearDown(self):
        self.temporary.cleanup()

    def import_bundle(self, **kwargs):
        return integrate(self.repo, self.bundle, self.destination,
                         base_commit=self.base, branch='review/phase8', **kwargs)

    def test_check_and_import_preserve_staged_untracked_files_and_protected_refs(self):
        (self.repo / 'keep.txt').write_text('staged user edit')
        git(self.repo, 'add', 'keep.txt')
        (self.repo / 'notes.txt').write_text('user notes')
        before = git(self.repo, 'status', '--porcelain')
        checked = self.import_bundle(check_only=True)
        self.assertEqual(checked['head'], self.target)
        self.assertFalse(self.destination.exists())
        result = self.import_bundle()
        self.assertEqual(result['head'], self.target)
        self.assertEqual(git(self.repo, 'status', '--porcelain'), before)
        self.assertEqual(git(self.repo, 'rev-parse', 'main'), self.base)
        self.assertEqual(git(self.repo, 'rev-parse', 'HEAD'), self.base)
        self.assertEqual((self.repo / 'notes.txt').read_text(), 'user notes')
        self.assertEqual((self.destination / 'new.txt').read_text(), 'phase8')
        (self.destination / 'new.txt').write_text('later user edit')
        self.assertTrue(self.import_bundle()['already_integrated'])
        self.assertEqual((self.destination / 'new.txt').read_text(), 'later user edit')

    def test_wrong_checkout_head_is_rejected_before_import(self):
        git(self.repo, 'switch', 'feat/final-verification')
        with self.assertRaisesRegex(ValueError, 'HEAD differs'):
            self.import_bundle()
        self.assertFalse(self.destination.exists())

    def test_phase7_and_main_branches_are_protected(self):
        for branch in ('main', 'master', 'feat/random-search', 'feat/advanced-optimization'):
            with self.subTest(branch=branch), self.assertRaisesRegex(ValueError, 'protected'):
                integrate(self.repo, self.bundle, self.destination, base_commit=self.base, branch=branch)

    def test_checkout_with_windows_autocrlf_preserves_pinned_bytes(self):
        attributes = Path(__file__).resolve().parents[1] / '.gitattributes'
        (self.repo / '.gitattributes').write_bytes(attributes.read_bytes())
        expected = {'vector.json': b'[1.0, 2.0]\n', 'sample.csv': b'a,b\r\n1,2\r\n',
                    'official.py': b'VALUE = 1\n'}
        for name, data in expected.items():
            (self.repo / name).write_bytes(data)
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'preserve exact artifact bytes')
        git(self.repo, 'config', 'core.autocrlf', 'true')
        git(self.repo, 'worktree', 'add', '--detach', str(self.destination), 'HEAD')
        for name, data in expected.items():
            self.assertEqual((self.destination / name).read_bytes(), data)


if __name__ == '__main__':
    unittest.main()
