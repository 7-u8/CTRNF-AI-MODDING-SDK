"""Synthetic test data (no game files): IGA v13 paks with stored entries, nested paks, FSB5 samples, a tiny skinned GLB."""
import json
import struct
import zipfile

import numpy as np

from ctrsdk.pak import fnv1a, sha256


def make_pak(entries, sector=0x800):
    """entries: [(path, bytes)] -> pak bytes (stored, sorted by fnv1a like the game's)"""
    ents = sorted(entries, key=lambda e: fnv1a(e[0]))
    n = len(ents)
    toc_end = 56 + n * 20
    al = lambda x: (x + sector - 1) // sector * sector
    pos, offs = al(toc_end), []
    for _, d in ents:
        offs.append(pos)
        pos = al(pos + len(d))
    names_off = pos
    nt, tbl = bytearray(), []
    for p, _ in ents:
        tbl.append(n * 4 + len(nt))
        nt += ('full/' + p).encode() + b'\0' + p.encode() + b'\0'
    names = struct.pack('<%dI' % n, *tbl) + nt
    out = bytearray(names_off + len(names))
    struct.pack_into('<4s9IQII', out, 0, b'IGA\x1a', 13, toc_end - 56, n, sector, 0xffffffff // max(n, 1), 0, 0, 0, 0, names_off, len(names), 1)
    struct.pack_into('<%dI' % n, out, 56, *[fnv1a(p) for p, _ in ents])
    for i, ((p, d), o) in enumerate(zip(ents, offs)):
        struct.pack_into('<4I', out, 56 + n * 4 + i * 16, o & 0xffffffff, 0x1100 | (o >> 32), len(d), 0xffffffff)
        out[o:o + len(d)] = d
    out[names_off:] = names
    return bytes(out)


def make_fsb5(pcm, rate_index=9, name='line'):
    pcm = np.asarray(pcm, '<i2').tobytes()
    frames = len(pcm) // 2
    shdr = struct.pack('<Q', (rate_index << 1) | (0 << 7) | (frames << 34))
    nm = name.encode() + b'\0'
    names = struct.pack('<I', 4) + nm
    names += b'\0' * (-len(names) % 4)
    hdr = b'FSB5' + struct.pack('<6I', 1, 1, len(shdr), len(names), len(pcm), 2) + b'\0' * 32
    assert len(hdr) == 60
    return b'PAD!' + hdr + shdr + names + pcm


def make_mod(path, ops):
    """ops: [(archive, asset, original_bytes, new_bytes)]; asset '' = the whole archive"""
    with zipfile.ZipFile(path, 'w') as z:
        rows = []
        for i, (a, asset, orig, new) in enumerate(ops):
            pl = 'assets/%d.bin' % i
            z.writestr(pl, new)
            rows.append(dict(kind='archive_asset' if asset else 'archive_file', archive=a, asset=asset, payload=pl, original_sha256=sha256(orig), patched_sha256=sha256(new)))
        z.writestr('mod.json', json.dumps(dict(schemaVersion=2, id='test', name='test', operations=rows)))
    return path


def make_glb(path):
    """two-bone skinned quad strip, metres, Y up"""
    P = np.array([[0, 0, 0], [0.2, 0, 0], [0, 1, 0], [0.2, 1, 0], [0, 1.8, 0], [0.2, 1.8, 0]], np.float32)
    I = np.array([0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4], np.uint16)
    J = np.array([[0, 0, 0, 0]] * 2 + [[0, 1, 0, 0]] * 2 + [[1, 0, 0, 0]] * 2, np.uint8)
    W = np.array([[1, 0, 0, 0]] * 2 + [[.5, .5, 0, 0]] * 2 + [[1, 0, 0, 0]] * 2, np.float32)
    IB = np.array([np.eye(4).T.ravel(), np.array([[1, 0, 0, 0], [0, 1, 0, -1], [0, 0, 1, 0], [0, 0, 0, 1]], np.float32).T.ravel()], np.float32)
    blobs = [P.tobytes(), I.tobytes(), J.tobytes(), W.tobytes(), IB.tobytes()]
    views, off, b = [], 0, b''
    for x in blobs:
        x += b'\0' * (-len(x) % 4)
        views.append(dict(buffer=0, byteOffset=off, byteLength=len(x)))
        b += x
        off += len(x)
    js = dict(asset=dict(version='2.0', generator='sdk-test'), scene=0, scenes=[dict(nodes=[0, 2])],
              nodes=[dict(name='mixamorig:Hips', children=[1]), dict(name='mixamorig:Head', translation=[0, 1, 0]), dict(name='body', mesh=0, skin=0)],
              meshes=[dict(name='body', primitives=[dict(attributes=dict(POSITION=0, JOINTS_0=2, WEIGHTS_0=3), indices=1, material=0)])],
              materials=[dict(name='skin', alphaMode='BLEND', emissiveTexture=dict(index=0), pbrMetallicRoughness=dict(metallicFactor=0))],
              textures=[dict(source=0)], images=[dict(name='tiny', uri='tiny.png')],
              skins=[dict(joints=[0, 1], inverseBindMatrices=4)],
              accessors=[dict(bufferView=0, componentType=5126, count=6, type='VEC3', min=[0, 0, 0], max=[0.2, 1.8, 0]),
                         dict(bufferView=1, componentType=5123, count=12, type='SCALAR'),
                         dict(bufferView=2, componentType=5121, count=6, type='VEC4'),
                         dict(bufferView=3, componentType=5126, count=6, type='VEC4'),
                         dict(bufferView=4, componentType=5126, count=2, type='MAT4')],
              bufferViews=views, buffers=[dict(byteLength=len(b))])
    j = json.dumps(js).encode()
    j += b' ' * (-len(j) % 4)
    out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(j) + 8 + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b
    open(path, 'wb').write(out)
    return path
