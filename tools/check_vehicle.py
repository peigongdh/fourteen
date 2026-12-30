"""Blender background check for the standalone, data-only vehicle library."""
from pathlib import Path
import hashlib
import json
import sys

import bpy

data = bpy.data
collection = data.collections['14 / Touring • complete vehicle']
objects = set(collection.all_objects)
report = {
    'objects': len(objects),
    'other_objects': len(set(data.objects) - objects),
    'lights_or_cameras': sum(o.type in {'LIGHT', 'CAMERA'} for o in objects),
    'libraries': len(data.libraries),
    'external_paths': len(bpy.utils.blend_paths(absolute=False, packed=True)),
    'texts': len(data.texts),
    'sounds': len(data.sounds),
    'clips': len(data.movieclips),
    'images': len(data.images),
    'external_fonts': sum(f.filepath != '<builtin>' or bool(f.packed_file) for f in data.fonts),
    'drivers': sum(len(item.animation_data.drivers) for item in data.user_map()
                   if getattr(item, 'animation_data', None)),
}
if len(objects) < 3200 or any(v for k, v in report.items() if k != 'objects'):
    raise ValueError(report)
if Path(sys.argv[-1]).exists():
    raise FileExistsError(sys.argv[-1])
with Path(data.filepath).open('rb') as source:
    report['sha256'] = hashlib.file_digest(source, 'sha256').hexdigest()
with Path(sys.argv[-1]).open('x', encoding='utf-8') as f:
    json.dump(report, f, sort_keys=True, indent=2)
print(report)
