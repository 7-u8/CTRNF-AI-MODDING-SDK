"""Interface pictures: select screen, HUD portrait, minimap portrait, pit stop."""
import numpy as np

from ._serve import call


def render(native, picture, kind='race'):
    """native: the game's icon texture; picture: upright PIL image or array; kind: 'select', 'race' or 'minimap'.
    -> (new texture file, info)"""
    if isinstance(picture, np.ndarray):
        from PIL import Image
        picture = Image.fromarray(picture)
    a = np.asarray(picture.convert('RGBA'))
    info, files = call('render.icon', dict(w=a.shape[1], h=a.shape[0], kind=kind), native, np.ascontiguousarray(a))
    return files['file'].tobytes(), info


def png(data):
    """an interface texture -> PNG file bytes, upright"""
    return call('render.png', None, data)[1]['file'].tobytes()


def select_slot(index, driver):
    """NN of octane_ui_custo_ico_char_racer_NN, the select-screen picture of a driver"""
    files = [index.find(p) for p in ('looseData/systemData.igz', 'materialinstances/UI/RacerPortraits_materials.igz')]
    if not all(files):
        raise ValueError('the driver table or the portrait materials are not in the game index')
    return call('audio.select_slot', dict(driver=driver), *[f[0].read() for f in files])[0]
