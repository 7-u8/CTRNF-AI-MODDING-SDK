"""The local tracks of a clip. sample(anims.anim(name), frame) -> [(translation metres, rotation xyzw, scale)] in track order."""
from .gamepreview import rows


def sample(clip, frame):
    return rows(clip.anims.sample(clip['name'], frame))
