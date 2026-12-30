"""Run with python3 -B -m unittest -v test_docs. No rendering or network needed."""
from contextlib import redirect_stdout
import hashlib
import json
from pathlib import Path
import re
import runpy
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import zlib

from src.drive import solve
from tools import manifest, release

ROOT = manifest.ROOT


def write_members(root, members):
    for path in members:
        f = root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('fixture')


def chunk(kind, payload):
    return (struct.pack('>I', len(payload)) + kind + payload
            + struct.pack('>I', zlib.crc32(kind + payload)))


class Guide(unittest.TestCase):
    def test_shift_readings(self):
        states = solve()
        start = next(a['frame'] for a, b in zip(states, states[1:]) if a['rpm'] > b['rpm'])
        second = next(q['frame'] for q in states if q['gear'] == 2)
        synced = next(q['frame'] for q in states[second:] if q['rpm'] == q['inp'])
        self.assertEqual(states[270]['gear'], 0)
        engineering = (ROOT / 'docs/reports/engineering.md').read_text()
        for doc in (engineering, (ROOT / 'docs/offline.md').read_text()):
            sentence = next(s for s in doc.split('。') if '开始降转' in s)
            events = re.findall(r'第\s*(\d+)\s*帧[^，。]*?(开始降转|空挡|二挡|同速)', sentence)
            self.assertEqual(events, [(str(start), '开始降转'), ('270', '空挡'),
                                      (str(second), '二挡'), (str(synced), '同速')])
        for frame in (start, 270, second, synced):
            q = states[frame]
            values = [frame, q['gear'] or 'N', round(q['rpm']), round(q['inp'])]
            self.assertIn('| ' + ' | '.join(map(str, values)) + ' |', engineering)

    def test_docs_and_licenses(self):
        manifest.check_tree(ROOT, manifest.SOURCE, source=True)
        for name in manifest.SOURCE:
            if not name.endswith('.md'):
                continue
            path = ROOT / name
            for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                if not target.startswith('https://'):
                    linked = (path.parent / target.split('#')[0]).resolve()
                    self.assertTrue(linked.is_relative_to(ROOT) and linked.is_file(), target)
        self.assertIn('Version 3, 29 June 2007', (ROOT / 'LICENSE').read_text())
        self.assertIn('Section 8 -- Interpretation', (ROOT / 'LICENSES/CC-BY-4.0.txt').read_text())
        for name in ('README.md', 'docs/assets.md', 'LICENSING.md'):
            self.assertIn('/releases/tag/' + release.VERSION, (ROOT / name).read_text())
        self.assertIn(release.BUNDLE + '.zip', (ROOT / 'README.md').read_text())


class Inventory(unittest.TestCase):
    def test_unlisted_files_and_missing_notices(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            write_members(root, manifest.SOURCE)
            manifest.check_tree(root, manifest.SOURCE, source=True)
            for unexpected in ('docs/notes.md', 'gallery/trace.log', 'gallery/model.js'):
                with self.subTest(unexpected=unexpected):
                    extra = root / unexpected
                    extra.write_text('unlisted')
                    with self.assertRaises(ValueError):
                        manifest.check_tree(root, manifest.SOURCE, source=True)
                    extra.unlink()
            (root / 'LICENSE').unlink()
            with self.assertRaisesRegex(ValueError, 'LICENSE'):
                manifest.check_tree(root, manifest.SOURCE, source=True)

    def test_link_rejected(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'alias').symlink_to(ROOT / 'LICENSE')
            with self.assertRaisesRegex(ValueError, 'Symlink'):
                manifest.check_tree(root, {'alias'})

    def test_gallery_copy(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            files = {'gallery/model.js', 'gallery/meters.js'}
            write_members(root, files)
            manifest.copy_gallery(root)
            manifest.check_tree(root, files | manifest.GALLERY)
            self.assertEqual((root / 'gallery/model.js').read_text(), 'fixture')
            with self.assertRaises(ValueError):
                manifest.copy_gallery(root)

    def test_seal_after_cleanup(self):
        # Stub production commands only. Run the real CLI, file copies and checksums.
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve() / 'book'
            scenes = []

            def execute(cmd, **options):
                if ROOT / 'src/append_test.py' in cmd:
                    scenes.append(cmd[-1])
                    scenes[-1].touch()
                if ROOT / 'src/explorer.py' in cmd:
                    write_members(root, {'gallery/model.js', 'gallery/meters.js'})
                if cmd[1] == 'tools/timeline.py':
                    write_members(root, {f for f in manifest.book_files()
                                         if not (root / f).exists()})

            with (patch.object(sys, 'argv', ['rebuild', str(root), '--all']),
                  patch.object(sys, 'platform', 'darwin'), patch('shutil.which', return_value='stub'),
                  patch('subprocess.run', execute), redirect_stdout(None)):
                runpy.run_module('tools.rebuild', run_name='__main__')
            self.assertEqual(len(scenes), 1)
            self.assertFalse(scenes[0].parent.exists())
            listing = (root / 'SHA256SUMS').read_text()
            self.assertIn('  source/test_docs.py\n', listing)
            self.assertIn('  source/LICENSE\n', listing)
            self.assertIn('  source/LICENSES/CC-BY-4.0.txt\n', listing)
            for line in listing.splitlines():
                digest, path = line.split('  ', 1)
                self.assertEqual(manifest.digest(root / path), digest)
            self.assertEqual((root / 'SOURCE.sha256').read_text(),
                             manifest.listing(root / 'source', manifest.SOURCE))

    def test_early_seal_refuses_scratch_and_incomplete_output(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            write_members(root, manifest.book_files())
            with TemporaryDirectory(dir=root) as work:
                (Path(work) / 'Append.blend').touch()
                with self.assertRaises(ValueError):
                    manifest.snapshot(root)
            (root / 'world/Vehicle.blend').unlink()
            with self.assertRaises(ValueError):
                manifest.snapshot(root)
            self.assertFalse((root / 'SHA256SUMS').exists())


class Assets(unittest.TestCase):
    def test_png_preserves_image_chunks(self):
        head = chunk(b'IHDR', struct.pack('>IIBBBBB', 3840, 2160, 8, 2, 0, 0, 0))
        image = chunk(b'IDAT', b'image bytes') + chunk(b'IEND', b'')
        metadata = chunk(b'tEXt', b'File\x00example') + chunk(b'eXIf', b'date')
        raw = release.PNG + head + metadata + image
        self.assertEqual(release.public_png(raw), release.PNG + head + image)
        for bad in (raw[:-1], raw + b'extra', raw.replace(b'example', b'changed')):
            with self.assertRaises(ValueError):
                release.public_png(bad)

    def test_zip_members_and_no_overwrite(self):
        with TemporaryDirectory() as d:
            output = Path(d) / 'test.zip'
            for bad in ('../unexpected', '/root', 'a\\file', 'a/./b', 'a//b'):
                with self.assertRaises(ValueError):
                    release.write_zip(output, 'book', {bad: b'x'})
            with patch.object(release, 'collect', return_value={'example': b'data'}), redirect_stdout(None):
                release.package(Path(d), output)
                with self.assertRaises(FileExistsError):
                    release.package(Path(d), output)
            with ZipFile(output) as z:
                self.assertEqual(z.read(release.BUNDLE + '/SHA256SUMS'),
                                 (hashlib.sha256(b'data').hexdigest() + '  example\n').encode())
                self.assertTrue(all(not item.extra for item in z.infolist()))

    def test_release_refuses_unlisted_and_swapped_files(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            write_members(root, {'world/Vehicle.blend', 'world/Fourteen.blend', 'world/Road.blend',
                                 'checks/vehicle.json', 'checks/complete.json', 'checks/appended.json'})
            for key in release.SHOTS:
                write_members(root, {f'stills/{key}.png', f'checks/stills-{key}.json'})
            (root / 'checks/vehicle.json').write_text(json.dumps({'sha256': 'changed'}))
            with self.assertRaisesRegex(ValueError, 'Vehicle changed'):
                release.collect(root)
            (root / 'debug.log').touch()
            with self.assertRaisesRegex(ValueError, 'debug.log'):
                release.collect(root)


if __name__ == '__main__':
    unittest.main()
