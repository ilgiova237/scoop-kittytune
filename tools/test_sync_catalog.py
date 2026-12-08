import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import sync_catalog


class CatalogGuards(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.path = self.root / 'bucket/kittytune.json'
        self.path.parent.mkdir()
        self.path.write_text('{"version":"1.0.0"}')
        self.report = self.root / 'report.json'

    def tearDown(self):
        self.temporary.cleanup()

    def test_failed_validation_preserves_existing_recipe(self):
        with patch.object(sync_catalog.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'validator')):
            with self.assertRaises(subprocess.CalledProcessError):
                sync_catalog.sync(self.root, 'scoop', self.root/'assets', self.report, True)
        self.assertEqual(self.path.read_text(), '{"version":"1.0.0"}')

    def test_unexpected_report_path_is_rejected(self):
        self.report.write_text(json.dumps({'current_versions':{'scoop':'1.0.0'}, 'changed_files':['../../README.md']}))
        with patch.object(sync_catalog.subprocess, 'run'):
            with self.assertRaisesRegex(ValueError, 'unexpected path'):
                sync_catalog.sync(self.root, 'scoop', self.root/'assets', self.report, True)
        self.assertEqual(self.path.read_text(), '{"version":"1.0.0"}')

    def test_preview_does_not_replace_recipe(self):
        self.report.write_text(json.dumps({'current_versions':{'scoop':'1.0.0'}, 'changed_files':['packaging/scoop/bucket/kittytune.json']}))
        with patch.object(sync_catalog.subprocess, 'run'):
            sync_catalog.sync(self.root, 'scoop', self.root/'assets', self.report, False)
        self.assertEqual(self.path.read_text(), '{"version":"1.0.0"}')


def integration(package, assets, report):
    root = Path(__file__).resolve().parents[1]
    name = sync_catalog.PATHS[package][0]
    current = (root/name).read_text()
    version = json.loads(current)['version'] if package == 'scoop' else re.search(r'version "([^"]+)"', current)[1]
    with tempfile.TemporaryDirectory(prefix='kittytune-integration-') as directory:
        fixture = Path(directory)
        path = fixture/name
        path.parent.mkdir(parents=True)
        # Disposable fixture forces a real refresh; the public recipe is untouched.
        path.write_text(current.replace(version, '1.9.0'))
        result = sync_catalog.sync(fixture, package, assets, report, True)
        if result['status'] != 'update' or not result['verified_assets']:
            raise AssertionError('Expected a real verified asset refresh')
        expected = json.loads(path.read_text())['version'] if package == 'scoop' else re.search(r'version "([^"]+)"', path.read_text())[1]
        if expected != result['tag'][1:]:
            raise AssertionError('Refreshed definition has the wrong version')
        second = sync_catalog.sync(fixture, package, assets, report.with_name('second-run.json'), True)
        if second['status'] != 'current' or second['changed_files'] or second['verified_assets']:
            raise AssertionError('Second run must be a no-op without downloads')
        print('Real asset refresh and idempotent second run passed for', package)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--integration', choices=sync_catalog.PATHS)
    parser.add_argument('--assets-dir', type=Path)
    parser.add_argument('--report', type=Path)
    args, remaining = parser.parse_known_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CatalogGuards)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    if args.integration:
        if not args.assets_dir or not args.report:
            parser.error('Integration checks need --assets-dir and --report')
        integration(args.integration, args.assets_dir, args.report)
