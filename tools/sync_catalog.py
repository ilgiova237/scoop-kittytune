#!/usr/bin/env python3
"""Refresh one catalog recipe from verified Alan release assets; no LLM runtime."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

PATHS = {
    'scoop': ('bucket/kittytune.json', 'packaging/scoop/bucket/kittytune.json'),
    'homebrew': ('Casks/kittytune.rb', 'packaging/homebrew/Casks/kittytune.rb'),
}


def sync(root, package, assets, report, write=False, release_json=None):
    source_name, staged_name = PATHS[package]
    source = root / source_name
    original = source.read_bytes()
    with tempfile.TemporaryDirectory(prefix='kittytune-catalog-') as directory:
        staging = Path(directory)
        candidate = staging / staged_name
        candidate.parent.mkdir(parents=True)
        candidate.write_bytes(original)
        command = [sys.executable, str(Path(__file__).with_name('auto_update.py')),
                   '--root', str(staging), '--assets-dir', str(assets.resolve()),
                   '--report', str(report.resolve()), '--download', '--write']
        if release_json:
            command += ['--release-json', str(release_json.resolve())]
        subprocess.run(command, check=True, timeout=600)
        result = json.loads(report.read_text())
        if result['current_versions'].keys() != {package}:
            raise ValueError('Unexpected definitions in the staged catalog')
        changes = result['changed_files']
        if changes not in ([], [staged_name]):
            raise ValueError('Updater attempted to change an unexpected path')
        if write and changes:
            if source.read_bytes() != original:
                raise ValueError('Catalog changed during verification; refusing to overwrite it')
            with tempfile.NamedTemporaryFile(dir=source.parent, delete=False) as handle:
                temporary = Path(handle.name)
                try:
                    handle.write(candidate.read_bytes())
                    handle.close()
                    os.replace(temporary, source)
                finally:
                    temporary.unlink(missing_ok=True)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', required=True, choices=PATHS)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--assets-dir', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    sync(args.root.resolve(), args.package, args.assets_dir, args.report, args.write)


if __name__ == '__main__':
    main()
