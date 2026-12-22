"""Change CLIP and press Alt-P while this text is open in Blender."""
import bpy

CLIP = 'idle'

scene = bpy.context.scene
end = 0
for rig in scene.objects:
    if rig.type != 'ARMATURE' or 'asset_tag' not in rig:
        continue
    tag = rig['asset_tag']
    action = bpy.data.actions.get(f'{tag} | {CLIP}') or bpy.data.actions.get(f'{tag} | idle')
    if not action:
        continue
    anim = rig.animation_data or rig.animation_data_create()
    anim.action, anim.action_slot = action, action.slots[0]
    end = max(end, action['clip_frames'] - 1)
    if tag == 'kart':
        for collection in rig.users_collection:
            collection.hide_render = collection.hide_viewport = CLIP.startswith('podium_')
        continue
    mount = bpy.data.objects.get(f'Rider mount | {tag}')
    if mount:
        y = rig.users_collection[0].get('station_y', 0)
        rig.parent = None if CLIP.startswith('podium_') else mount
        rig.location = (0, y if rig.parent is None else 0, 0)
scene.frame_end = end
scene.frame_set(0)
