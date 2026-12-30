"""Prove that the asset can be appended into a clean file without lights or cameras."""
import bpy as b, sys
from pathlib import Path
src,dest=sys.argv[-2:]
b.ops.wm.read_factory_settings(use_empty=True)
name='14 / Touring • complete vehicle'
with b.data.libraries.load(src,link=False) as (data,requested):
    assert name in data.collections
    requested.collections=[name]
root=requested.collections[0]
scene=b.context.scene
scene.collection.children.link(root)
assert len(root.all_objects)>3200
assert all(x.type not in ('LIGHT','CAMERA') and x.library is None for x in root.all_objects)
scene.frame_start=0
scene.frame_end=864
scene.render.fps=24
b.ops.wm.save_as_mainfile(filepath=dest,compress=True)

