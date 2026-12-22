"""Native vertex tangents from atlas geometry, with a stable degenerate-UV basis."""

import inspect

import numpy as np


def atlas_tangents(positions, normals, uv, triangles):
    e1 = positions[triangles[:, 1]] - positions[triangles[:, 0]]
    e2 = positions[triangles[:, 2]] - positions[triangles[:, 0]]
    d1 = uv[triangles[:, 1]] - uv[triangles[:, 0]]
    d2 = uv[triangles[:, 2]] - uv[triangles[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    area = np.linalg.norm(np.cross(e1, e2), axis=1)
    deriv = d2[:, 1, None] * e1 - d1[:, 1, None] * e2
    deriv *= (np.sign(det) * area / np.maximum(np.linalg.norm(deriv, axis=1), 1e-10))[:, None]
    tangent = np.zeros_like(positions)
    np.add.at(tangent, triangles.ravel(), np.repeat(deriv, 3, axis=0))
    tangent -= normals * np.einsum('ij,ij->i', tangent, normals)[:, None]
    length = np.linalg.norm(tangent, axis=1)
    bad = length < 1e-8
    axis = np.eye(3)[np.abs(normals[bad]).argmin(axis=1)]
    tangent[bad] = np.cross(normals[bad], axis)
    return tangent / np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-10)


def install_writer():
    # The SDK composes its multi-material writer from the installed Skin Maker
    # source. Retain that API and replace only the tangent-generation block.
    from ctrskin import model
    original = model.build_lod
    source = inspect.getsource(original)
    start = source.index('        tang = np.cross(nrm,')
    end = source.index('\n        def put(', start)
    source = (source[:start] +
              '        tang = atlas_tangents(p, nrm, uv, inv.reshape(-1, 3))\n'
              + source[end:])
    filename = '<Dante Skin Maker tangent writer>'
    import linecache
    lines = source.splitlines(keepends=True)
    linecache.cache[filename] = (len(source), None, lines, filename)
    namespace = dict(original.__globals__, atlas_tangents=atlas_tangents)
    exec(compile(source, filename, 'exec'), namespace)
    model.atlas_tangents = atlas_tangents
    model.build_lod = namespace['build_lod']
