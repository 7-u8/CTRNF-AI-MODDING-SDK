"""Blender-side model inspection (works for FBX/OBJ/.blend too): objects, armatures (bone heads in metres, Z up),
vertex groups, weights (unweighted vertices, >4 influences, empty groups), materials (emission-only, blend/hashed
alpha, image sizes), shape keys, world bounds.
  blender -b --factory-startup -P tools/blender/bl_inspect.py -- <model> [out.json]"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_common as C  # noqa: E402


def mat_info(m):
    r = dict(name=m.name, blend=getattr(m, 'blend_method', None), images=[], emission_only=False)
    if m.use_nodes:
        bsdf = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                r['images'].append(dict(name=n.image.name, size=list(n.image.size)))
        if bsdf:
            b = bsdf[0]
            base = b.inputs.get('Base Color')
            em = b.inputs.get('Emission Color') or b.inputs.get('Emission')
            r['base_linked'] = bool(base and base.is_linked)
            r['emission_linked'] = bool(em and em.is_linked)
            r['emission_only'] = r['emission_linked'] and not r['base_linked']
            for k in ('Metallic', 'Roughness'):
                i = b.inputs.get(k)
                if i is not None and not i.is_linked:
                    r[k.lower()] = round(float(i.default_value), 3)
    return r


def main():
    a = C.args()
    objs = C.load(a[0])
    rep = dict(model=a[0], objects=[], armatures=[], materials=[], warnings=[])
    for o in bpy.data.objects:
        if o.type == 'ARMATURE':
            bones = {b.name: dict(head=[round(v, 4) for v in (o.matrix_world @ b.head_local)], parent=b.parent.name if b.parent else None) for b in o.data.bones}
            rep['armatures'].append(dict(name=o.name, bones=len(bones), scale=list(o.scale), bone_heads=bones))
        if o.type != 'MESH':
            continue
        me = o.data
        groups = {g.index: g.name for g in o.vertex_groups}
        unweighted = over4 = 0
        per_group = {}
        for v in me.vertices:
            gs = [g for g in v.groups if g.weight > 1e-4]
            if not gs:
                unweighted += 1
            if len(gs) > 4:
                over4 += 1
            for g in gs:
                n = groups.get(g.group, '?')
                per_group[n] = per_group.get(n, 0) + 1
        arm = [m.object.name for m in o.modifiers if m.type == 'ARMATURE' and m.object]
        row = dict(name=o.name, vertices=len(me.vertices), polygons=len(me.polygons), armature=arm[0] if arm else None,
                   vertex_groups=len(groups), unweighted_vertices=unweighted, over_4_influences=over4,
                   empty_groups=[n for n in groups.values() if n not in per_group][:50], scale=[round(s, 6) for s in o.scale],
                   materials=[s.material.name for s in o.material_slots if s.material], shape_keys=len(me.shape_keys.key_blocks) if me.shape_keys else 0,
                   uv_layers=len(me.uv_layers))
        if arm and unweighted:
            rep['warnings'].append('%s: %d vertices without weights (they stay behind when the body moves)' % (o.name, unweighted))
        if over4:
            rep['warnings'].append('%s: %d vertices with more than 4 influences (CTR keeps 4: normalise/limit first)' % (o.name, over4))
        if any(abs(s) < 0.02 or abs(s) > 50 for s in o.scale):
            rep['warnings'].append('%s: object scale %s (unit mismatch; apply transforms and compare with the skeleton)' % (o.name, row['scale']))
        rep['objects'].append(row)
    for m in bpy.data.materials:
        if m.users:
            mi = mat_info(m)
            if mi['emission_only']:
                rep['warnings'].append('material %s: colour only in emission -> make it the base colour, opaque' % m.name)
            if mi['blend'] in ('BLEND', 'HASHED'):
                rep['warnings'].append('material %s: blend mode %s -> opaque/clip (CTR driver materials)' % (m.name, mi['blend']))
            rep['materials'].append(mi)
    lo, hi = C.world_bbox(bpy.data.objects)
    rep['bounds_m'] = dict(min=[round(v, 4) for v in lo], max=[round(v, 4) for v in hi], height_z=round(hi.z - lo.z, 4))
    if not 0.3 < hi.z - lo.z < 5:
        rep['warnings'].append('world height %.4g m is not a person: unit/mirror mismatch between mesh and skeleton '
                               '(Gin rip: body x1e-4 and point-mirrored; face stored in skeleton space). Fix before any fitting.' % (hi.z - lo.z))
    if lo.z < -0.5 * (hi.z - lo.z):
        rep['warnings'].append('most of the model is below z=0: upside down or mirrored?')
    C.dump(rep, a[1] if len(a) > 1 else None)


main()
