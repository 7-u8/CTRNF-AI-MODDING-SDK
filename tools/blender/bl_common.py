"""Shared helpers for the SDK's Blender scripts. Run every script in BACKGROUND on a fresh factory scene:
  blender -b --factory-startup -P tools/blender/<script>.py -- <args>
That never touches a scene the user has open. Never call read_homefile / factory reset on the user's own session."""
import json
import sys
from pathlib import Path

import bpy


def args():
    a = sys.argv
    return a[a.index('--') + 1:] if '--' in a else []


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def load(path):
    """import glb/gltf/fbx/obj or open a .blend; returns the new objects"""
    p = Path(path)
    ext = p.suffix.lower()
    if ext == '.blend':
        bpy.ops.wm.open_mainfile(filepath=str(p))
        return list(bpy.data.objects)
    clear()
    before = set(bpy.data.objects)
    if ext in ('.glb', '.gltf'):
        bpy.ops.import_scene.gltf(filepath=str(p))
    elif ext == '.fbx':
        bpy.ops.import_scene.fbx(filepath=str(p))
    elif ext == '.obj':
        if hasattr(bpy.ops.wm, 'obj_import'):
            bpy.ops.wm.obj_import(filepath=str(p))
        else:
            bpy.ops.import_scene.obj(filepath=str(p))
    else:
        raise SystemExit('unsupported model type: ' + ext)
    return [o for o in bpy.data.objects if o not in before]


def world_bbox(objs):
    import mathutils
    lo = mathutils.Vector((1e18,) * 3)
    hi = -lo
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != 'MESH':
            continue
        e = o.evaluated_get(dg)
        for c in e.bound_box:
            w = o.matrix_world @ mathutils.Vector(c)
            lo = mathutils.Vector(map(min, lo, w))
            hi = mathutils.Vector(map(max, hi, w))
    return lo, hi


def dump(obj, out=None):
    s = json.dumps(obj, indent=1, default=str)
    if out:
        Path(out).write_text(s, encoding='utf-8')
    print('@@JSON@@' + s)
