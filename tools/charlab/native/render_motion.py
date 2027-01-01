"""Render matched timeline samples from the saved Blender reference."""
import argparse
import sys
from pathlib import Path

import bpy


def station_scene(tag, clip):
    scene = bpy.context.scene
    driver = next(obj for obj in scene.objects if obj.type == 'ARMATURE' and obj.get('asset_tag') == tag)
    mount = bpy.data.objects[f'Rider mount | {tag}']
    driver_col = driver.users_collection[0]
    y = driver_col['station_y']
    station = next(col for col in scene.collection.children if driver_col.name in col.children)
    for collection in scene.collection.children:
        collection.hide_render = collection not in (station, bpy.data.collections['Cameras and lighting'])
    podium = clip.startswith('podium_')
    driver.parent = None if podium else mount
    driver.location = (0, y if podium else 0, 0)
    action = bpy.data.actions[f'{tag} | {clip}']
    activate(driver, action)
    kart_col = next(col for col in station.children if col.name.startswith('Native race kart'))
    kart_col.hide_render = podium
    kart = next(obj for obj in kart_col.objects if obj.type == 'ARMATURE')
    activate(kart, bpy.data.actions.get(f'kart | {clip}') or bpy.data.actions['kart | idle'])
    view = 'podium' if podium else ('face' if clip == 'idle_02' else 'threequarter')
    scene.camera = bpy.data.objects[f'{tag} | {view}']
    return action['clip_frames']


def activate(rig, action):
    anim = rig.animation_data or rig.animation_data_create()
    anim.action, anim.action_slot = action, action.slots[0]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path)
    cli.add_argument('--tags', default='v2,v3', help='comma list of station tags to render (first = baseline)')
    cli.add_argument('--lab-tag', default=None, help='tag used for lab_* experiment clips (default: last of --tags)')
    args = cli.parse_args(sys.argv[sys.argv.index('--') + 1:])
    all_tags = tuple(args.tags.split(','))
    scene = bpy.context.scene
    scene.render.resolution_x = scene.render.resolution_y = 272
    scene.cycles.samples = 4
    # 15 fps video samples, with a clean end-point for every clip.
    clips = {'steer': (0, 180, 6), 'boost': (0, 25, 2), 'land': (0, 13, 1), 'hit': (0, 17, 1),
             'idle_02': (0, 105, 4), 'podium_victory': (15, 235, 8), 'podium_lose': (10, 135, 5),
             'lab_inertia_course': (0, 252, 6)}
    for clip, (start, stop, step) in clips.items():
        tags = (args.lab_tag or all_tags[-1],) if clip.startswith('lab_') else all_tags
        for tag in tags:
            if f'{tag} | {clip}' not in bpy.data.actions:  # lab_* clips exist only after secondary_motion.py
                continue
            frames = station_scene(tag, clip)
            directory = args.out / clip / tag
            directory.mkdir(parents=True, exist_ok=True)
            for frame in range(start, min(stop + 1, frames), step):
                scene.frame_set(frame)
                scene.render.filepath = str(directory / f'{frame:04}.png')
                bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
