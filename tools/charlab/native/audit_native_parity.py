"""Compare the approved CTR:NF V3 preview with the installed test archive and distance LODs."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from measure_reference import influences, pose, read  # noqa: E402


LOD = re.compile(r'/babycrash_lod(\d)_stripped\.igz$')
HKA = 'anims/drivers/driverbabycrash.hka'
CLIPS = ('idle', 'steer', 'boost', 'land', 'hit', 'idle_02', 'podium_victory', 'podium_lose',
         'lab_inertia_course')
REGIONS = {'head': r'(head|snout|muzzle|ear|hair|eye|lid|brow)',
           'hair_and_ears': r'(hair|_ear)',
           'face': r'(snout|muzzle|eye|lid|brow|mouth)',
           'hands': r'(hand|thumb|index|middle|pinky|ring)'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def payloads(package, Pak):
    outer, inner = {}, {}
    with ZipFile(package) as archive:
        manifest = json.loads(archive.read('mod.json'))
        for entry in manifest['operations']:
            path = entry['asset'].casefold()
            raw = archive.read(entry['payload'])
            if entry['archive'].casefold() != 'update2.pak' or digest(raw) != entry['patched_sha256']:
                raise ValueError(f'Unexpected archive or invalid payload: {path}')
            if path in outer:
                raise ValueError(f'Duplicate archive asset: {path}')
            outer[path] = raw
            if path.endswith('.pak'):
                with Pak(raw) as pak:
                    for item in pak.entries:
                        key = path, item.path.casefold()
                        if key in inner:
                            raise ValueError(f'Duplicate nested asset: {key}')
                        inner[key] = pak.extract(item)
    return manifest, outer, inner


def lod_payloads(inner):
    result = {}
    for (_, name), raw in inner.items():
        if match := LOD.search(name):
            level = int(match[1])
            if level in result:
                raise ValueError(f'Duplicate LOD {level}')
            result[level] = raw
    if set(result) != set(range(5)):
        raise ValueError('Expected LOD0 through LOD4')
    return result


def assert_approved_draws(Model, raw, baseline):
    metadata = json.loads((baseline / 'data/v3.json').read_text(encoding='utf-8'))
    if metadata['sha256'] != digest(raw):
        raise ValueError('Approved Blender render source differs from the packaged LOD1')
    model = Model(raw)
    names = [bone['name'] for bone in model.bones]
    if names != metadata['bones']:
        raise ValueError('Approved Blender source has different bone ordering')
    with np.load(baseline / 'data/v3.npz') as arrays:
        np.testing.assert_array_equal(model.bind_matrices(), arrays['G'])
        for i, draw in enumerate(d for d in model.draws if len(d['triangles'])):
            for label, values in (('P', draw['positions']), ('N', draw['normals'][:, :3]),
                                  ('UV', draw['uvs']), ('T', draw['triangles'])):
                np.testing.assert_array_equal(arrays[f'{i}_{label}'], values)
            for indices, weights, skin in zip(arrays[f'{i}_J'], arrays[f'{i}_W'], draw['skin'], strict=True):
                stored = {names[j]: round(float(w) * 255) for j, w in zip(indices, weights) if w > 0}
                if stored != {name: weight for name, weight in skin.items() if weight > 0}:
                    raise ValueError('Approved Blender source has different skin weights')
    return len(model.draws)


def mesh(model):
    names = [bone['name'] for bone in model.bones]
    index = {name: i for i, name in enumerate(names)}
    body = [d for d in model.draws if d['material'] == 'Body']
    vertices = np.vstack([d['positions'] for d in body])
    skin = [s for d in body for s in d['skin']]
    columns = max(map(len, skin))
    indices = np.zeros((len(skin), columns), dtype=np.int32)
    weights = np.zeros((len(skin), columns), dtype=np.float64)
    for i, row in enumerate(skin):
        for j, (name, weight) in enumerate(row.items()):
            indices[i, j], weights[i, j] = index[name], weight
    weights /= np.maximum(weights.sum(axis=1, keepdims=True), 1)
    return {'p': vertices, 'j': indices, 'w': weights, 'names': names,
            'parents': [b['parent'] for b in model.bones], 'inverse': np.linalg.inv(model.bind_matrices())}


def distances(reference, candidate):
    if not len(reference) or not len(candidate):
        return None
    distance = np.r_[cKDTree(candidate).query(reference)[0], cKDTree(reference).query(candidate)[0]]
    return {'p95': round(float(np.percentile(distance, 95)), 4), 'max': round(float(distance.max()), 4)}


def measure_lod(raw, Model, reference, poses):
    model = Model(raw)
    target = mesh(model)
    indices = [reference['names'].index(name) for name in target['names']]
    source_masks = {name: (influences(reference, pattern=pattern) >= .25) & (reference['mats'] == 'Body')
                    for name, pattern in REGIONS.items()}
    target_masks = {name: influences(target, pattern=pattern) >= .25 for name, pattern in REGIONS.items()}
    source_masks['body'] = reference['mats'] == 'Body'
    target_masks['body'] = np.ones(len(target['p']), dtype=bool)
    samples = {}
    for clip, matrices in poses.items():
        worst = {region: None for region in source_masks}
        for frame, matrices_at_frame in matrices:
            approved = pose(reference, matrices_at_frame)
            proposed = pose(target, matrices_at_frame[indices])
            for region, source in source_masks.items():
                result = distances(approved[source], proposed[target_masks[region]])
                if result and (worst[region] is None or result['p95'] > worst[region]['p95']):
                    worst[region] = {**result, 'frame': frame}
        samples[clip] = worst
    return {'bytes': len(raw), 'vertices': int(len(target['p'])), 'bones': len(target['names']),
            'triangles': sum(len(d['triangles']) for d in model.draws if d['material'] == 'Body'),
            'native_seat_triangles': sum(len(d['triangles']) for d in model.draws if d['material'] == 'Seat'),
            'samples': samples}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sdk', required=True, type=Path)
    cli.add_argument('--skinmaker', required=True, type=Path)
    cli.add_argument('--baseline', required=True, type=Path)
    cli.add_argument('--game', required=True, type=Path)
    cli.add_argument('--trial', type=Path)
    cli.add_argument('--output', required=True, type=Path)
    args = cli.parse_args()
    sys.path[:0] = [str(args.sdk), str(args.skinmaker)]
    from ctrsdk.pak import Pak
    from ctrskin.model import Model
    from ctrskin.gamepreview import Anims

    approved_path = args.baseline / 'Heimerdinger_V3_Motion_Candidate.zip'
    manifest, outer, inner = payloads(approved_path, Pak)
    lods = lod_payloads(inner)
    draws = assert_approved_draws(Model, lods[1], args.baseline)
    with Pak(args.game / 'archives/update2.pak') as pak:
        installed = {path: digest(pak.extract(pak.get(path))) == digest(raw) for path, raw in outer.items()}
    if not all(installed.values()):
        raise ValueError('Staged archive does not match the approved V3 package')
    animation_data, = [raw for (_, name), raw in inner.items() if name == HKA]
    animation = Anims(animation_data)
    provenance = json.loads((args.baseline / 'data/provenance.json').read_text(encoding='utf-8'))
    approved_hka = provenance['assets']['v2_animation']['sha256']
    if digest(animation_data) != approved_hka:
        raise ValueError('Staged native animation differs from the archive used for the preview')
    reference = read(args.baseline / 'data', 'v3')
    with np.load(args.baseline / 'data/v3_anim.npz') as tracks:
        poses = {}
        for name in CLIPS:
            track = tracks[name]
            poses[name] = [(int(i), track[i]) for i in np.linspace(0, len(track) - 1, 7).astype(int)]
    output = {'version': manifest['version'], 'archive_bytes_verified': installed,
              'approved_lod1_verified_draws': draws, 'native_hka_sha256': digest(animation_data),
              'native_hka_clips': animation.names, 'experimental_clip_in_native_hka': 'lab_inertia_course' in animation.names,
              'metric': 'Symmetric nearest-vertex distance in game units, worst p95 across seven sampled poses per clip. Includes vertex density differences.',
              'approved_lods': {level: measure_lod(raw, Model, reference, poses) for level, raw in lods.items()}}
    if args.trial:
        trial_manifest, trial_outer, trial_inner = payloads(args.trial, Pak)
        if trial_outer.keys() != outer.keys() or trial_inner.keys() != inner.keys():
            raise ValueError('Trial changed the set of packaged assets')
        changes = [key for key in inner if trial_inner[key] != inner[key]]
        direct_changes = [path for path in outer if not path.endswith('.pak') and outer[path] != trial_outer[path]]
        if direct_changes or len(changes) != 2 or {int(LOD.search(name)[1]) for _, name in changes if LOD.search(name)} != {3, 4}:
            raise ValueError(f'Unexpected changes outside the distance LODs: {changes}, {direct_changes}')
        limits = json.loads((args.baseline / 'review/candidate_package_audit.json').read_text(encoding='utf-8'))['lods']
        trial_lods = lod_payloads(trial_inner)
        measurements = {}
        for level in (3, 4):
            maximum = limits[f'actors_stripped/drivers/babycrash_lod{level}_stripped.igz']['native_bytes']
            if len(trial_lods[level]) > maximum:
                raise ValueError(f'LOD{level} exceeds the native size limit')
            measurements[level] = {**measure_lod(trial_lods[level], Model, reference, poses), 'native_byte_limit': maximum}
        output['distance_lod_trial'] = {'version': trial_manifest['version'], 'changes': changes, 'lods': measurements}
    args.output.write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
    print(f'Verified {len(installed)} installed payloads, {draws} approved LOD1 draws, and {len(animation.names)} native clips.')
    if args.trial:
        print('Distance trial changed only LOD3 and LOD4. Both fit their native byte limits.')


if __name__ == '__main__':
    main()
