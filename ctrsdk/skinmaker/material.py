"""Read and edit one igGraphicsMaterial in a material-instance .igz in place: bool constants (8 bytes) and the texture its emissive slot shows.
[SDK] Origin: Gin build (build_gin_mod.material_bool), reused by Goku. Status: confirmed it writes the value; whether a flag
changes the look in game is per case (iridescence off on Ami's/Liz's Outfit: no visible washout change was proven).
Live memory toggles of these values do NOT change the render (the GPU reads a packed block built at load): test by file + restart."""
from ctrsdk.native.materials import material_bool, materials, point_slot  # noqa: F401  (this module's interface)

# point_slot(data, material, slot, texture, source=None): make one texture slot of `material` (start of its file name, e.g.
# 'ColorMap,' or 'ColorMapHalfRes') show a texture another material of the same file uses; `source` names that material when
# several match, and may be `material` itself (its composite as its own glow map). No bytes are added.
# Status: offline-verified (KHEPRAX: insect wings on a clear glass material that shipped with default textures).


def list_bools(data):
    """[(material, constant, value)] of every bool constant reachable from each igGraphicsMaterial (read only)"""
    return [(m['name'], n, v) for m in materials(data) if m['type'] == 'igGraphicsMaterial' for n, v in m['bools']]


def texture_slots(data, material):
    """texture file names one material uses (read only)"""
    return [n for m in materials(data) if m['type'] == 'igGraphicsMaterial' and material in (None, m['name']) for n in m['images']]


def set_emissive(data, material, texture):
    """make `material` glow: point its emissive slot (native default: ColorMapHalfRes...default_e) at a texture this file already uses elsewhere
    and switch hasEmissiveMap on. No bytes are added, and nothing is added to TDEP, so the file cannot stop loading over a repeated path.
    texture: part of the file name; it must be one the visible materials do not need. Its red channel is then the glow strength, the glow
    colour is the material's colour map. A file whose name starts with ColorMap is read as sRGB: convert the picture (packkit.to_srgb8);
    NormalMap files take the raw values. Status: decoded offline on Komodo Joe; the same switch glows in game (VOLTRIX, engine lab g2)."""
    if any(texture.lower() in n.lower() for n in texture_slots(data, material)):
        raise ValueError('%s already uses %s for something else' % (material, texture))
    out = point_slot(data, material, 'ColorMapHalfRes', texture)
    flag = next((n for p, n, _ in list_bools(out) if p == material and n and n.endswith('hasEmissiveMap')), None)
    if flag is None:
        raise ValueError('%s has no hasEmissiveMap constant' % material)
    return material_bool(out, material, flag, 1)
