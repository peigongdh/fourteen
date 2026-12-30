"""Build the standalone asset ZIP from an inspected, freshly rendered vehicle."""
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import zlib

if __package__:
    from .manifest import ROOT, check_tree
else:
    from manifest import ROOT, check_tree

VERSION = 'v1.0.0'
BUNDLE = f'fourteen-assets-{VERSION}'
SHOTS = {'Front': 0, 'Wheel': 2, 'Parts': 797}
PNG = b'\x89PNG\r\n\x1a\n'


def public_png(data):
    """Keep the original image and color chunks. Drop stamp, EXIF and other metadata."""
    if not data.startswith(PNG):
        raise ValueError('Expected PNG')
    out = bytearray(PNG)
    pos = len(PNG)
    types = []
    while pos + 12 <= len(data):
        size, kind = struct.unpack_from('>I4s', data, pos)
        stop = pos + size + 12
        if stop > len(data) or zlib.crc32(data[pos + 4:stop - 4]) != int.from_bytes(data[stop - 4:stop], 'big'):
            raise ValueError('Invalid PNG chunk')
        if kind == b'IHDR':
            if types or data[pos + 8:stop - 4] != struct.pack('>IIBBBBB', 3840, 2160, 8, 2, 0, 0, 0):
                raise ValueError('Expected Blender RGB 3840 x 2160')
        if kind in (b'IHDR', b'sRGB', b'gAMA', b'cHRM', b'IDAT', b'IEND'):
            out.extend(data[pos:stop])
        elif not kind[:1].islower():
            raise ValueError(f'Unexpected critical PNG chunk {kind}')
        types.append(kind)
        pos = stop
        if kind == b'IEND':
            if size or pos != len(data) or types[0] != b'IHDR' or b'IDAT' not in types:
                raise ValueError('Invalid PNG structure')
            return bytes(out)
    raise ValueError('Truncated PNG')


def check_blend(data):
    from compression import zstd

    raw = zstd.decompress(data)
    if not raw.startswith(b'BLENDER'):
        raise ValueError('Expected a compressed Blender library')
    if re.search(rb'/(?:home|users|tmp|private|volumes|mnt)/|[a-z]:\\users\\|file://|https?://', raw, re.I):
        raise ValueError('Path or URL in vehicle library. Inspect before sharing.')


def collect(folder):
    # Only the asset build is accepted. A full book has additional files.
    checks = {'vehicle', 'complete', 'appended'} | {'stills-' + key for key in SHOTS}
    expected = {'world/Vehicle.blend', 'world/Fourteen.blend', 'world/Road.blend'}
    expected.update(f'checks/{key}.json' for key in checks)
    expected.update(f'stills/{key}.png' for key in SHOTS)
    check_tree(folder, expected)

    def load(key):
        return json.loads((folder / 'checks' / (key + '.json')).read_text(encoding='utf-8'))

    model = (folder / 'world/Vehicle.blend').read_bytes()
    audit = load('vehicle')
    if hashlib.sha256(model).hexdigest() != audit['sha256']:
        raise ValueError('Vehicle changed after inspection')
    check_blend(model)
    full, appended = load('complete'), load('appended')
    for report in (full, appended):
        if report['frames'] != 865 or report['failures'] or report['external']:
            raise ValueError('Incomplete or failed animation checks')
    if audit['objects'] != appended['objects'] or full['samples'] != appended['samples']:
        raise ValueError('Appended vehicle does not match the assembled vehicle')

    assets = {'Vehicle.blend': model}
    for shot, frame in SHOTS.items():
        data = (folder / 'stills' / f'{shot}.png').read_bytes()
        report = load('stills-' + shot)
        view, = report['views']
        if report['shot'] != shot or view['frame'] != frame or view['sha256'] != hashlib.sha256(data).hexdigest():
            raise ValueError(f'Unexpected render: {shot}')
        assets[f'{shot}.png'] = public_png(data)
    for name, path in [('ASSETS.md', 'docs/assets.md'), ('CC-BY-4.0.txt', 'LICENSES/CC-BY-4.0.txt')]:
        src = ROOT / path
        if src.resolve() != src or not src.is_file() or src.stat().st_nlink != 1:
            raise ValueError(f'Invalid asset notice: {path}')
        assets[name] = src.read_bytes()
    return assets


def write_zip(output, prefix, contents):
    """A single folder, stable timestamps, regular files and no host-specific extra fields."""
    if not re.fullmatch('[a-zA-Z0-9_-][a-zA-Z0-9._-]*', prefix):
        raise ValueError('Invalid archive folder')
    for name in contents:
        if (not re.fullmatch('[a-zA-Z0-9._/-]+', name)
                or any(part in ('', '.', '..') for part in name.split('/'))):
            raise ValueError(f'Unsafe archive member: {name}')
    with ZipFile(output, 'x', compression=ZIP_DEFLATED) as archive:
        for name, data in sorted(contents.items()):
            info = ZipInfo(f'{prefix}/{name}')
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    with ZipFile(output) as archive:
        if archive.namelist() != [prefix + '/' + name for name in sorted(contents)]:
            raise ValueError('Unexpected ZIP members')
        for name, data in contents.items():
            if archive.read(prefix + '/' + name) != data:
                raise ValueError(f'Corrupt ZIP entry: {name}')


def package(folder, out):
    contents = collect(folder)
    contents['SHA256SUMS'] = ''.join(
        f'{hashlib.sha256(data).hexdigest()}  {name}\n'
        for name, data in sorted(contents.items())
    ).encode('ascii')
    write_zip(out, BUNDLE, contents)
    print(out)


if __name__ == '__main__':
    package(Path(sys.argv[1]), Path(sys.argv[2]))
