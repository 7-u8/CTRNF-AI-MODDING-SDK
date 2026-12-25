"""Build a packed Blender scene from the native archive readback."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector


HERE = Path(__file__).resolve().parent
VIEWS = {
    'front': ((1, 0, 0), (0, 0, 53), 204),
    'side': ((0, 1, 0), (0, 0, 53), 204),
    'rear': ((-1, 0, 0), (0, 0, 53), 204),
    'top': ((0, 0, 1), (0, 0, 53), 204),
    'threequarter': ((1, .75, .36), (0, 0, 53), 204),
    'face': ((1, .20, .06), (0, 0, 81), 88),
    'grip': ((1, .25, .83), (10, 0, 57), 103),
    'podium': ((1, .62, .20), (0, 0, 48), 140),
}
LAB_STATIONS = {'babycrash': 'Baby Crash', 'babycoco': 'Baby Coco', 'v2': 'Heimerdinger V2',
                'v3': 'Heimerdinger V3 candidate', 'polar': 'Polar', 'pura': 'Pura', 'babycortex': 'Baby Cortex'}
WHEELS = {'Bone_L_02_FrontWheelE': 'wheel_l', 'Bone_R_02_FrontWheelE': 'wheel_r',
          'Bone_L_02_BackWheelE': 'wheel_l', 'Bone_R_02_BackWheelE': 'wheel_r'}
KART_LANDMARKS = ('Bone_Rider', 'Bone_StearingWheel', 'Bone_StearingWheelB', 'Bone_L_02_PedalB',
                  'Bone_R_02_PedalB', 'Bone_Base')
DRIVER_LANDMARKS = ('Bone_Head', 'Bone_Neck', 'Bone_Pelvis', 'Bone_L_HandAttach', 'Bone_R_HandAttach',
                    'Bone_L_Foot', 'Bone_R_Foot', 'Bone_L_eye', 'Bone_R_eye')


class Lab:
    def __init__(self, args):
        self.args = args
        self.data = args.data
        self.assets = {}
        self.actions = {}
        self.materials = {}
        self.meshes = {}
        self.stations = {}
        self.cameras = {}
        wheel_scale_file = self.data / 'wheel_assembly.json'
        self.wheel_setup = json.loads(wheel_scale_file.read_text(encoding='utf-8'))['wheels'] if wheel_scale_file.exists() else {}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.name = 'CTR:NF USA 1.21 Reference'
        self.scene['axis_system'] = 'X forward, Y left, Z up. 1 Blender unit = 1 native model unit.'
        self.scene['preview_limit'] = 'Native archive geometry and HKA samples. Track light, behavior graph and materials are approximated.'
        self.scene.render.fps = 30
        self.scene.frame_start = 0
        self.scene.unit_settings.system = 'NONE'
        self.scene.view_settings.view_transform = 'Standard'
        self.stage = self.collection('Cameras and lighting')
        self.scene.world = bpy.data.worlds.new('Comparison lighting')
        self.scene.world.use_nodes = True
        world = self.scene.world.node_tree.nodes['Background']
        world.inputs['Color'].default_value = (.33, .40, .53, 1)
        world.inputs['Strength'].default_value = .7
        self.scene.render.engine = 'CYCLES'
        self.scene.cycles.samples = 7
        self.scene.cycles.use_denoising = True
        self.scene.cycles.max_bounces = 4
        self.scene.render.resolution_x = self.scene.render.resolution_y = args.resolution
        self.scene.render.threads_mode = 'FIXED'
        self.scene.render.threads = args.threads
        self.scene.render.image_settings.file_format = 'PNG'
        for name, direction, energy, color in (
                ('Key', (1, .7, 1.6), 2.05, (1., .91, .81)),
                ('Fill', (1, -1.2, .4), .57, (.74, .84, 1.)),
                ('Rim', (-.85, -.2, 1.3), 1.13, (.85, .91, 1.))):
            light = bpy.data.lights.new(name, 'SUN')
            light.energy, light.color, light.angle = energy, color, math.radians(14)
            obj = self.object(name, light, self.stage)
            obj.rotation_euler = (-Vector(direction)).to_track_quat('-Z', 'Y').to_euler()

    def collection(self, name, parent=None):
        col = bpy.data.collections.new(name)
        (parent or self.scene.collection).children.link(col)
        return col

    @staticmethod
    def object(name, data, col, parent=None):
        obj = bpy.data.objects.new(name, data)
        col.objects.link(obj)
        obj.parent = parent
        return obj

    def asset(self, tag):
        if tag not in self.assets:
            with np.load(self.data / f'{tag}.npz') as file:
                geom = dict(file)
            info = json.loads((self.data / f'{tag}.json').read_text(encoding='utf-8'))
            self.assets[tag] = geom, info
        return self.assets[tag]

    def material(self, tag, info):
        key = tag, info['material']
        if key in self.materials:
            return self.materials[key]
        material = bpy.data.materials.new(f'{tag} | {info["material"]}')
        self.materials[key] = material
        material.use_nodes = True
        material['native_material_file'] = info['file'] or ''
        material['native_slots'] = json.dumps(info['tex'])
        nodes, links = material.node_tree.nodes, material.node_tree.links
        bsdf = next(node for node in nodes if node.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = (.23, .26, .33, 1)
        bsdf.inputs['Roughness'].default_value = .78
        bsdf.inputs['Specular IOR Level'].default_value = .34
        material.use_backface_culling = False
        for i, (slot, filename) in enumerate(sorted(info['tex'].items())):
            image = bpy.data.images.load(str(self.data / 'tex' / filename), check_existing=True)
            image.colorspace_settings.name = 'sRGB' if slot in ('ColorMap', 'ColorMapHalfRes') else 'Non-Color'
            node = nodes.new('ShaderNodeTexImage')
            node.image, node.label, node.location = image, slot, (-850, -250 * i)
            if slot == 'ColorMap':
                links.new(node.outputs['Color'], bsdf.inputs['Base Color'])
                nodes.active = node
                if 'strand' in info['material'].casefold() or 'card' in info['material'].casefold():
                    links.new(node.outputs['Alpha'], bsdf.inputs['Alpha'])
            if slot == 'NormalMap':
                normal = nodes.new('ShaderNodeNormalMap')
                normal.location, normal.label = (-350, -240), 'Native NormalMap (R and G swapped: native red points up, green along +U)'
                normal.inputs['Strength'].default_value = .65
                split, join = nodes.new('ShaderNodeSeparateColor'), nodes.new('ShaderNodeCombineColor')
                links.new(node.outputs['Color'], split.inputs[0])
                for a, b in ((0, 1), (1, 0), (2, 2)):
                    links.new(split.outputs[a], join.inputs[b])
                links.new(join.outputs[0], normal.inputs['Color'])
                links.new(normal.outputs[0], bsdf.inputs['Normal'])
            if slot in ('Composite3HalfRes', 'Composite2_GBHalfRes'):
                rgb = nodes.new('ShaderNodeSeparateColor')
                rgb.location = (-620, -350)
                links.new(node.outputs['Color'], rgb.inputs[0])
                roughness = nodes.new('ShaderNodeMapRange')
                roughness.location, roughness.label = (-310, -385), '1 − gloss G, preview range'
                roughness.inputs['To Min'].default_value = .93
                roughness.inputs['To Max'].default_value = .18
                links.new(rgb.outputs['Green'], roughness.inputs['Value'])
                links.new(roughness.outputs['Result'], bsdf.inputs['Roughness'])
        return material

    def geometry(self, tag, col, parent=None, arm=None):
        z, info = self.asset(tag)
        objects = []
        for i, draw in enumerate(info['draws']):
            label = f'{tag} | {i:02d} {draw["material"]}'
            obj = self.object(label, self.meshes.get((tag, i)) or bpy.data.meshes.new(label), col, parent)
            obj['source_draw'] = i
            if (tag, i) in self.meshes:
                objects.append(obj)
                continue
            mesh = obj.data
            mesh.from_pydata(z[f'{i}_P'].tolist(), [], z[f'{i}_T'].tolist())
            loops = np.empty(len(mesh.loops), dtype=np.int32)
            mesh.loops.foreach_get('vertex_index', loops)
            uv = z[f'{i}_UV'][loops].copy()
            uv[:, 1] = 1 - uv[:, 1]
            mesh.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel())
            mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), dtype=bool))
            mesh.normals_split_custom_set_from_vertices(z[f'{i}_N'].tolist())
            mesh.materials.append(self.material(tag, draw))
            if arm:
                j, w = z[f'{i}_J'], z[f'{i}_W']
                for bone in np.unique(j[w > 0]):
                    group = obj.vertex_groups.new(name=info['bones'][bone])
                    v, k = np.where((j == bone) & (w > 0))
                    vals = w[v, k]
                    for amount in np.unique(vals):
                        group.add(v[vals == amount].tolist(), float(amount), 'REPLACE')
                interp = obj.modifiers.new('Native linear blend skinning', 'ARMATURE')
                interp.object = arm
            else:
                self.meshes[tag, i] = mesh
            objects.append(obj)
        return objects

    @staticmethod
    def rigid(matrix):
        loc, rot, _ = Matrix(matrix.tolist()).decompose()
        return Matrix.Translation(loc) @ rot.to_matrix().to_4x4()

    def armature(self, tag, col, parent=None):
        z, info = self.asset(tag)
        arm = self.object(f'Rig | {tag}', bpy.data.armatures.new(f'Native rig | {tag}'), col, parent)
        arm['asset_tag'] = tag
        arm.data.display_type = 'STICK'
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        bones = []
        for name, matrix in zip(info['bones'], z['G']):
            bone = arm.data.edit_bones.new(name)
            bone.tail = (0, 3, 0)
            bone.matrix = self.rigid(matrix)
            bones.append(bone)
        for i, parent_index in enumerate(info['parents']):
            if parent_index is not None and parent_index >= 0:
                bones[i].parent = bones[parent_index]
        bpy.ops.object.mode_set(mode='OBJECT')
        for pose in arm.pose.bones:
            pose.rotation_mode = 'QUATERNION'
        self.geometry(tag, col, arm, arm)
        return arm

    def create_actions(self, tag, arm):
        z, info = self.asset(tag)
        rest = np.array([np.array(self.rigid(matrix)) for matrix in z['G']])
        inverse = np.linalg.inv(z['G'])
        with np.load(self.data / f'{tag}_anim.npz') as animation:
            for clip, world in animation.items():
                action = bpy.data.actions.new(f'{tag} | {clip}')
                action.use_fake_user = True
                slot = action.slots.new(id_type='OBJECT', name=tag)
                bag = action.layers.new('Native samples').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
                pose = world @ inverse[None] @ rest[None]
                pose_inverse = np.linalg.inv(pose)
                frames = len(world)
                for i, name in enumerate(info['bones']):
                    p = info['parents'][i]
                    if p is None or p < 0:
                        transforms = np.linalg.inv(rest[i]) @ pose[:, i]
                    else:
                        local_rest = np.linalg.inv(rest[p]) @ rest[i]
                        transforms = np.linalg.inv(local_rest) @ pose_inverse[:, p] @ pose[:, i]
                    values = np.zeros((frames, 10), dtype=np.float32)
                    prev = None
                    for f, mat in enumerate(transforms):
                        loc, rot, scale = Matrix(mat.tolist()).decompose()
                        if prev is not None and rot.dot(prev) < 0:
                            rot.negate()
                        prev = rot
                        values[f] = (*loc, *rot, *scale)
                    pose_bone = arm.pose.bones[name]
                    for prop, start, end in (('location', 0, 3), ('rotation_quaternion', 3, 7), ('scale', 7, 10)):
                        for channel, vals in enumerate(values[:, start:end].T):
                            count = 1 if np.ptp(vals) < 1.e-6 else frames
                            curve = bag.fcurves.new(pose_bone.path_from_id(prop), index=channel)
                            curve.keyframe_points.add(count)
                            curve.keyframe_points.foreach_set('co', np.column_stack((np.arange(count), vals[:count])).astype(np.float32).ravel())
                            curve.keyframe_points.foreach_set('interpolation', np.ones(count, dtype=np.int32))
                            curve.update()
                action['clip_frames'] = frames
                self.actions[tag, clip] = action
        print(f'{tag}: created {sum(t == tag for t, _ in self.actions)} animation actions', flush=True)

    def attach(self, obj, arm, bone, col):
        z, j = self.asset(arm['asset_tag'])
        idx = j['bones'].index(bone)
        socket = self.object(f'Socket | {bone}', None, col)
        constraint = socket.constraints.new('COPY_TRANSFORMS')
        constraint.target, constraint.subtarget = arm, bone
        obj.parent = socket
        # Blender removes bind scaling from edit bones. Undo that change for rigid mounts.
        obj.matrix_basis = self.rigid(z['G'][idx]).inverted() @ Matrix(z['G'][idx].tolist())
        return socket

    def use(self, rig, clip):
        tag = rig['asset_tag']
        action = self.actions.get((tag, clip)) or self.actions.get((tag, 'idle'))
        if action is None:
            return 0
        anim = rig.animation_data or rig.animation_data_create()
        anim.action, anim.action_slot = action, action.slots[0]
        return action['clip_frames']

    def make_cameras(self, tag, y):
        for view, (direction, target, scale) in VIEWS.items():
            unit = Vector(direction).normalized()
            cam = bpy.data.cameras.new(f'{tag} | {view}')
            cam.type, cam.ortho_scale, cam.clip_end = 'ORTHO', scale, 720
            obj = self.object(cam.name, cam, self.stage)
            obj.location = Vector(target) + Vector((0, y, 0)) + 240 * unit
            obj.rotation_euler = (-unit).to_track_quat('-Z', 'Y').to_euler() if view != 'top' else (0, 0, -math.pi / 2)
            self.cameras[tag, view] = obj

    def station(self, tag, label, y):
        col = self.collection(label)
        kart_col = self.collection('Native race kart', col)
        driver_col = self.collection('Driver', col)
        driver_col['station_y'] = float(y)
        guides = self.collection('Rig landmarks', col)
        guides.hide_render = True
        root = self.object(f'Station | {label}', None, col)
        root.location.y = y
        kart = self.armature('kart', kart_col, root)
        if ('kart', 'idle') not in self.actions:
            self.create_actions('kart', kart)
        for bone, wheel in WHEELS.items():
            anchor = self.object(f'Wheel | {bone}', None, kart_col)
            self.attach(anchor, kart, bone, kart_col)
            scale = self.wheel_setup.get(bone, {}).get('preview_scale', 1.)
            for obj in self.geometry(wheel, kart_col, anchor):
                obj.scale = (scale,) * 3
        driver = self.armature(tag, driver_col)
        mount = self.object(f'Rider mount | {tag}', None, driver_col)
        self.attach(mount, kart, 'Bone_Rider', driver_col)
        driver.parent = mount
        self.create_actions(tag, driver)
        for rig, names in ((kart, KART_LANDMARKS), (driver, DRIVER_LANDMARKS)):
            for name in names:
                if name in rig.pose.bones:
                    point = self.object(f'Measure | {name}', None, guides)
                    point.empty_display_type, point.empty_display_size = 'SPHERE', 1.7
                    self.attach(point, rig, name, guides)
        for obj in (*guides.objects, *kart_col.objects, *driver_col.objects, root):
            if obj.type in ('ARMATURE', 'EMPTY'):
                obj.hide_set(True)
        self.stations[tag] = (col, kart_col, driver_col, kart, driver, mount, y)
        self.make_cameras(tag, y)

    def add_source(self, y):
        col = self.collection('Source model | Original GLB')
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(self.args.source))
        holder = self.object('Source display | 65 units per imported unit', None, col)
        holder.location.y = y
        holder.rotation_euler.z = math.pi / 2
        holder.scale = (65, 65, 65)
        holder['source_only_fit'] = 'Uniform 65 and orientation used by V2. Imported topology, weights and textures retained.'
        for obj in set(bpy.data.objects) - before - {holder}:
            for old in list(obj.users_collection):
                old.objects.unlink(obj)
            col.objects.link(obj)
            if obj.parent is None:
                obj.parent = holder
            if obj.type == 'ARMATURE':
                obj.data.pose_position = 'REST'
            if obj.type != 'MESH' or obj.name.startswith('Icosphere'):
                obj.hide_set(True)
                obj.hide_render = True
        self.source_collection = col
        self.make_cameras('source', y)

    def switch(self, clip, frame=0):
        self.scene.frame_end = max(self.switch_station(s, clip) for s in self.stations.values()) - 1
        self.scene.frame_set(min(frame, self.scene.frame_end))

    def switch_station(self, station, clip):
        _, kart_col, _, kart, driver, mount, y = station
        podium = clip.startswith('podium_')
        kart_col.hide_render = kart_col.hide_viewport = podium
        mount.constraints.clear()
        if podium:
            driver.parent = None
            driver.location = (0, y, 0)
        else:
            driver.parent = mount
            driver.location = (0, 0, 0)
        self.use(kart, clip)
        return self.use(driver, clip)

    def verify(self):
        results = {}
        for tag, station in self.stations.items():
            _, _, _, _, driver, mount, _ = station
            z, j = self.asset(tag)
            results[tag] = {}
            with np.load(self.data / f'{tag}_anim.npz') as a:
                for clip, fraction in (('idle', 0), ('steer', .75), ('land', .45), ('hit', .35), ('podium_victory', .55)):
                    if clip not in a:
                        continue
                    world = a[clip]
                    frame = round((len(world) - 1) * fraction)
                    self.switch_station(station, clip)
                    self.scene.frame_set(frame)
                    deps = bpy.context.evaluated_depsgraph_get()
                    offset = np.array(driver.evaluated_get(deps).matrix_world)
                    skin = offset @ world[frame] @ np.linalg.inv(z['G'])
                    error = 0.
                    for obj in driver.children:
                        i = obj['source_draw']
                        evaluated = obj.evaluated_get(deps)
                        mesh = evaluated.to_mesh()
                        coords = np.zeros(3 * len(mesh.vertices), dtype=np.float32)
                        mesh.vertices.foreach_get('co', coords)
                        actual = coords.reshape(-1, 3) @ offset[:3, :3].T + offset[:3, 3]
                        evaluated.to_mesh_clear()
                        p, w, indices = z[f'{i}_P'], z[f'{i}_W'], z[f'{i}_J']
                        expected = p @ offset[:3, :3].T + offset[:3, 3]
                        weighted = w.sum(axis=1) > 0
                        norm = w[weighted] / w[weighted].sum(axis=1, keepdims=True)
                        expected[weighted] = np.einsum('vk,vkij,vj->vi', norm, skin[indices[weighted]],
                                                       np.column_stack((p[weighted], np.ones(weighted.sum()))))[:, :3]
                        error = max(error, float(np.linalg.norm(actual - expected, axis=1).max()))
                    results[tag][clip] = {'frame': frame, 'maximum_vertex_error_native_units': round(error, 5)}
            print(f'{tag}: native skinning cross-check {results[tag]}', flush=True)
        (self.args.out / 'blender_skinning_check.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
        if any(sample['maximum_vertex_error_native_units'] > .045 for result in results.values() for sample in result.values()):
            raise ValueError('Blender skinning differs from archive matrices by more than 0.045 native units')

    def render(self, tag, view, output):
        for other, (col, *_rest) in self.stations.items():
            col.hide_render = other != tag
        if getattr(self, 'source_collection', None):
            self.source_collection.hide_render = tag != 'source'
        self.scene.camera = self.cameras[tag, view]
        self.scene.render.filepath = str(output)
        bpy.ops.render.render(write_still=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, default=HERE / 'data')
    p.add_argument('--source', type=Path, help='original model (glb) shown beside the stations; optional')
    p.add_argument('--stations', help='tag=Label,... overrides the default station list (tags need <tag>.npz in --data)')
    p.add_argument('--motion', help='tags rendered in motion/clip shots (default: all stations)')
    p.add_argument('--name', default='CTRNF_Native_Reference', help='.blend file stem')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--resolution', type=int, default=420)
    p.add_argument('--threads', type=int, default=8)
    p.add_argument('--render', action='store_true')
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    args.out.mkdir(parents=True, exist_ok=True)
    lab = Lab(args)
    stations = dict(kv.split('=', 1) for kv in args.stations.split(',')) if args.stations else LAB_STATIONS
    for i, (tag, label) in enumerate(stations.items()):
        if (args.data / f'{tag}.npz').is_file():
            lab.station(tag, label, 255 * i)
    col = lab.collection('Complete native cutscene kart | bind pose')
    cutscene = lab.armature('kart_cutscene', col)
    cutscene.location.y = -255
    cutscene.hide_set(True)
    if args.source:
        lab.add_source(255 * len(stations))
    bpy.data.texts.new('Switch native clip.py').write((HERE / 'switch_clip.py').read_text(encoding='utf-8'))
    lab.verify()
    lab.switch('idle')
    lab.scene.camera = lab.cameras[next(iter(lab.stations)), 'threequarter']
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_location = (0, 255, 65)
            area.spaces.active.region_3d.view_rotation = Vector((-1, -.72, -.40)).to_track_quat('-Z', 'Y')
            area.spaces.active.region_3d.view_distance = 510
            area.spaces.active.clip_end = 6000
            area.spaces.active.overlay.show_extras = False
            area.spaces.active.shading.color_type = 'TEXTURE'
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out / (args.name + '.blend')), compress=True)
    if args.render:
        render_dir = args.out / 'renders'
        render_dir.mkdir(exist_ok=True)
        col.hide_render = True
        for tag in (*lab.stations, *(['source'] if args.source else [])):
            for view in ('front', 'side', 'rear', 'top', 'threequarter', 'face', 'grip'):
                lab.render(tag, view, render_dir / f'{tag}_{view}.png')
        shots = {'steer': (.0, .5, 1.), 'boost': (.2, .55, .85), 'land': (.1, .45, .8), 'hit': (.15, .4, .7),
                 'idle_02': (.15, .45, .75), 'podium_victory': (.2, .5, .78), 'podium_lose': (.24, .5, .78)}
        for clip, fractions in shots.items():
            lab.switch(clip)
            for tag in (args.motion.split(',') if args.motion else lab.stations):
                if tag not in lab.stations or (tag, clip) not in lab.actions:
                    continue
                action = lab.actions[tag, clip]
                for i, fraction in enumerate(fractions):
                    lab.scene.frame_set(round(fraction * (action['clip_frames'] - 1)))
                    view = 'podium' if clip.startswith('podium_') else ('face' if clip == 'idle_02' else 'threequarter')
                    lab.render(tag, view, render_dir / f'{tag}_{clip}_{i}.png')


if __name__ == '__main__':
    main()
