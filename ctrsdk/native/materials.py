"""Material-instance files: what each material shows and its bool constants. Edits keep every byte count."""
from ._serve import call


def materials(data):
    """[{name, type, bools: [[constant, value]], images: [texture file name]}]"""
    return call('render.materials', None, data)[0]


def material_textures(data):
    """{material name: [texture file names]}"""
    return {m['name']: m['images'] for m in materials(data)}


def material_bool(data, material, constant, value):
    return call('render.material_bool', dict(material=material, constant=constant, value=int(value)), data)[1]['file'].tobytes()


def point_slot(data, material, slot, texture, source=None):
    return call('render.point_slot', dict(material=material, slot=slot, texture=texture, source=source), data)[1]['file'].tobytes()
