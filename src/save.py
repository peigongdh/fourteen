# The library contains the vehicle hierarchy without cameras, sets or lamps.
import json
(root/'Vehicle.blend').parent.mkdir(exist_ok=True,parents=True)
b.data.libraries.write(str(root/'Vehicle.blend'),{library},fake_user=True,compress=True)
if mode=='car':
    parts_lens(s.camera)
    b.ops.wm.save_as_mainfile(filepath=str(root/'Fourteen.blend'),compress=True)
    for c in shop.children:
        c.hide_viewport=c.hide_render=c!=road
    s.camera.data.animation_data_clear()
    s.camera.data.shift_y=0
    s.frame_start=368;s.frame_end=644
    s.frame_set(368)
    s.camera.location=Vector((-3960,-5175,2311))*.001
    point(s.camera,(1227,0,711));s.camera.data.lens=41
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=1.65
    s.view_settings.exposure=-.58
    b.ops.wm.save_as_mainfile(filepath=str(root/'Road.blend'),compress=True)

