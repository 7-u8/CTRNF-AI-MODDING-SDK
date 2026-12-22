"""Orthographic front / side / back / three-quarter renders of a model (Workbench, textures on), optionally next
to a reference model at the same scale (e.g. the donor exported by the build, or the previous version).
  blender -b --factory-startup -P tools/blender/bl_render_views.py -- <model> <out_dir> [reference_model] [--size 768]
Outputs <out_dir>/view_<name>.png and views.json (bounds of each model). Judge proportions with numbers too:
renders alone hid the Gin face offset for 8 rounds."""
import math
import sys
from pathlib import Path

import bpy
import mathutils

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_common as C  # noqa: E402


def main():
    a = C.args()
    size = int(a[a.index('--size') + 1]) if '--size' in a else 768
    a = [x for i, x in enumerate(a) if x != '--size' and (i == 0 or a[i - 1] != '--size')]
    model, out = a[0], Path(a[1])
    out.mkdir(parents=True, exist_ok=True)
    objs = C.load(model)
    groups = [('model', [o for o in objs if o.type == 'MESH'])]
    if len(a) > 2:
        before = set(bpy.data.objects)
        if a[2].lower().endswith('.glb') or a[2].lower().endswith('.gltf'):
            bpy.ops.import_scene.gltf(filepath=a[2])
        elif a[2].lower().endswith('.fbx'):
            bpy.ops.import_scene.fbx(filepath=a[2])
        else:
            bpy.ops.wm.obj_import(filepath=a[2])
        ref = [o for o in bpy.data.objects if o not in before]
        lo, hi = C.world_bbox(groups[0][1])
        shift = (hi.x - lo.x) * 1.3 + 0.2
        for o in ref:
            if o.parent is None:
                o.location.x += shift
        groups.append(('reference', [o for o in ref if o.type == 'MESH']))
    info = {}
    for n, g in groups:
        lo, hi = C.world_bbox(g)
        info[n] = dict(min=[round(v, 4) for v in lo], max=[round(v, 4) for v in hi], height=round(hi.z - lo.z, 4))
    lo, hi = C.world_bbox([o for _, g in groups for o in g])
    c = (lo + hi) / 2
    span = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z) * 1.15
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.color_type = 'TEXTURE'
    sc.display.shading.light = 'STUDIO'
    sc.render.resolution_x = sc.render.resolution_y = size
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = span
    sc.camera = cam
    views = dict(front=(0, -1, 0), side=(1, 0, 0), back=(0, 1, 0), q34=(0.7, -0.7, 0.25))
    for name, d in views.items():
        d = mathutils.Vector(d).normalized()
        cam.location = c + d * span * 3
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()     # camera local Y = up ('Z' gave rolled views)
        sc.render.filepath = str(out / ('view_%s.png' % name))
        bpy.ops.render.render(write_still=True)
    C.dump(dict(model=model, views=[str(out / ('view_%s.png' % v)) for v in views], bounds=info), str(out / 'views.json'))


main()
