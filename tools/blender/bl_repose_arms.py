"""Bring the arms of a rigged model to the donor's arm angle BEFORE fitting (generalised from Gojo: 38 -> 57 deg and
Yuji: 44 -> 57 deg; without it the hands ended 19 cm off the wheel and the fitter's forced markers wrecked the neck).
Rotates each upper-arm pose bone about its shoulder so the shoulder->hand line drops `angle` degrees below horizontal
in the frontal plane, applies the pose as the new rest pose and exports a .glb.
  blender -b --factory-startup -P tools/blender/bl_repose_arms.py -- <in.glb|fbx|blend> <out.glb> <angle_deg>
        --left <UpperArmBone> --right <UpperArmBone> --left-hand <HandBone> --right-hand <HandBone>
Use tools/bonemap.py for the names and the donor's angle from `py tools/sm.py donor <driver>` ("arm_angle_below_horizontal_deg", 0 to 75 depending on the driver; Tawna/Isabella/Ami 57)."""
import math
import sys
from pathlib import Path

import bpy
import mathutils

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_common as C  # noqa: E402


def opt(a, k):
    return a[a.index(k) + 1] if k in a else None


def main():
    a = C.args()
    src, out, angle = a[0], a[1], float(a[2])
    C.load(src)
    rig = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if not rig:
        raise SystemExit('no armature: rig the model first (or use the heat-weight path described in skills/ctr-skeleton-adaptation)')
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    rep = {}
    for side, up, hand in (('L', opt(a, '--left'), opt(a, '--left-hand')), ('R', opt(a, '--right'), opt(a, '--right-hand'))):
        if not up or not hand:
            raise SystemExit('pass --left/--right and --left-hand/--right-hand bone names')
        pb, hb = rig.pose.bones[up], rig.pose.bones[hand]
        sh = rig.matrix_world @ pb.head
        wr = rig.matrix_world @ hb.head
        v = wr - sh
        horiz = math.hypot(v.x, v.y)
        before = math.degrees(math.atan2(-v.z, horiz))
        tgt = mathutils.Vector((v.x, v.y, 0)).normalized() * math.cos(math.radians(angle))
        tgt.z = -math.sin(math.radians(angle))
        q = v.normalized().rotation_difference(tgt)
        Mw = (rig.matrix_world @ pb.bone.matrix_local).to_3x3()
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (Mw.inverted() @ q.to_matrix() @ Mw).to_quaternion() @ pb.rotation_quaternion
        bpy.context.view_layer.update()
        wr2 = rig.matrix_world @ rig.pose.bones[hand].head
        v2 = wr2 - sh
        rep[side] = dict(before_deg=round(before, 2), after_deg=round(math.degrees(math.atan2(-v2.z, math.hypot(v2.x, v2.y))), 2))
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in bpy.data.objects:                          # bake the pose into the meshes, then make it the rest pose
        if o.type == 'MESH':
            for m in list(o.modifiers):
                if m.type == 'ARMATURE' and m.object == rig:
                    bpy.context.view_layer.objects.active = o
                    name = m.name
                    bpy.ops.object.modifier_copy(modifier=name)
                    bpy.ops.object.modifier_apply(modifier=name)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_skins=True, export_animations=False)
    C.dump(dict(out=out, target_deg=angle, arms=rep))


main()
