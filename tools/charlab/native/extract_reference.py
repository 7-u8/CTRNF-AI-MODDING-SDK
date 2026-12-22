"""Extract the USA 1.21 kart, native drivers and packaged Heimerdinger for Blender."""
import argparse
import hashlib
import json
import re
import sys
import zipfile
from shutil import copyfile
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image


DRIVER_CLIPS = {
    'idle': 'idle', 'idle_02': 'idle_02', 'idle_03': 'idle_03', 'steer': 'turn_partial',
    'accelerate': 'accel_loop', 'brake': 'break_loop', 'boost': 'boost_loop',
    'drift_reference': 'turn_partial', 'hop_in': 'hop_in', 'hop': 'hop_loop',
    'hop_out': 'hop_out', 'jump': 'jump_loop', 'land': 'land', 'hit': 'collision_f',
    'spin': 'spinout_left', 'spin_right': 'spinout_right', 'finish_win': 'finish_win_01',
    'finish_lose': 'finish_lose_01', 'podium_victory': 'race_podium_victory',
    'podium_lose': 'race_podium_lose',
}
KART_CLIPS = {
    'idle': ('race_kartbase_idle',),
    'steer': ('race_kartbase_steeringwheel_turns_partial', 'race_kartbase_wheels_turn_partial'),
    'hop': ('race_kartbase_hop_loop',),
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2), encoding='utf-8')


class Reference:
    def __init__(self, index, output, backup, package):
        self.index, self.output = index, output
        self.backup, self.package = backup, package
        self.notes = []
        self.textures = {}
        self.sources = {}
        self.overlay = {}
        self.output.mkdir(parents=True, exist_ok=True)
        (self.output / 'tex').mkdir(exist_ok=True)
        mf = backup / 'manifest.json' if backup else None
        # no backup folder = the donor is unmodified in the live game, so live bytes are pristine
        self.originals = json.loads(mf.read_text(encoding='utf-8'))['entries'] if mf and mf.is_file() else {}

    def get(self, path, pristine=False, preferred=None):
        if not pristine and path.casefold() in self.overlay:
            return self.overlay[path.casefold()]
        items = self.index.find(path)
        if preferred:
            items = [item for item in items if preferred.lower() in item.describe().lower()]
        if not items:
            raise LookupError(path)
        loc = items[0]
        original = self.originals.get(f'{loc.top}|{loc.entry.path}')
        if pristine and original:
            raw = (self.backup / original['original_file']).read_bytes()
            if digest(raw) != original['original_sha256']:
                raise ValueError(f'Original backup hash mismatch: {loc.entry.path}')
            if loc.nested:
                with TemporaryDirectory(prefix='ctr_original_') as tmp:
                    file = Path(tmp) / 'original.pak'
                    file.write_bytes(raw)
                    pak = ctr_pak.Pak(file)
                    raw = pak.extract(next(e for e in pak.entries if e.path.casefold() == path.casefold()))
            return raw, loc.describe() + ' [verified original backup]'
        return loc.read(), loc.describe()

    def texture(self, name, pristine=False, preferred=None):
        key = (name, pristine, preferred)
        if key in self.textures:
            return self.textures[key]
        try:
            raw, origin = self.get('textures/' + name + '.igz', pristine, preferred)
        except LookupError:
            if preferred:
                return self.texture(name, pristine)
            self.notes.append(f'Missing texture {name}')
            return None
        tex = Texture(raw)
        pixels = np.asarray(tex.decode())
        digest_key = digest(raw)
        stem = re.sub(r'[^A-Za-z0-9]+', '_', name.split('!')[-1])[:60]
        filename = f'{name.split(",")[0]}_{stem}_{digest_key[:10]}.png'
        Image.fromarray(pixels).save(self.output / 'tex' / filename)
        self.textures[key] = filename
        self.sources[filename] = {'location': origin, 'sha256': digest_key, 'texture_header': str(getattr(tex, 'fmt', '')),
                                  'size': list(pixels.shape[:2][::-1]), 'channels': pixels.shape[-1],
                                  'mean_rgba': pixels.reshape(-1, pixels.shape[-1]).mean(axis=0).round(2).tolist()}
        return filename

    def materials(self, asset, model, pristine, preferred):
        result = {}
        for name in sorted(set(model.material_files.values())):
            entries = self.index.search(r'^materialinstances/.*/' + re.escape(name.casefold()) + r'(?:,[^/]*)?\.igz$')
            if not entries:
                self.notes.append(f'{asset}: missing material instance {name}')
                continue
            hint = Path(asset).stem.replace('_stripped', '').casefold()
            key = min(entries, key=lambda k: (hint not in k, ',' in Path(k).name, entries[k][0].rank(), k))
            raw, origin = self.get(key, pristine)
            self.sources[f'{asset}|{name}'] = {'location': origin, 'sha256': digest(raw)}
            for material, names in material_textures(raw).items():
                slots = {}
                for value in names:
                    slot = value.split(',')[0]
                    if 'fibermap' in value.casefold():
                        slot = 'Fiber'
                    texture = self.texture(value, pristine, preferred)
                    if texture:
                        slots.setdefault(slot, texture)
                result[material.casefold()] = slots
        return result

    def model(self, tag, path, pristine=False, preferred=None):
        raw, origin = self.get(path, pristine, preferred)
        model = StaticModel(raw)
        bones = [b['name'] for b in model.bones]
        parents = [b['parent'] for b in model.bones]
        G = np.asarray(model.bind_matrices()) if bones else np.empty((0, 4, 4))
        mats = self.materials(path, model, pristine, preferred)
        arr, draws = {'G': G}, []
        bone_index = {name: i for i, name in enumerate(bones)}
        for i, draw in enumerate(model.draws):
            if not len(draw['triangles']):
                continue
            n = len(draws)
            influences = max((len(weights) for weights in draw['skin']), default=1)
            j = np.zeros((draw['nv'], max(1, influences)), dtype=np.int32)
            w = np.zeros_like(j, dtype=np.float32)
            for v, weights in enumerate(draw['skin']):
                for k, (name, weight) in enumerate(weights.items()):
                    j[v, k], w[v, k] = bone_index[name], weight / 255
            for label, values in (('P', draw['positions']), ('N', draw['normals'][:, :3]), ('UV', draw['uvs']),
                                  ('T', draw['triangles']), ('J', j), ('W', w)):
                arr[f'{n}_{label}'] = values
            mat = draw['material']
            draws.append({'material': mat, 'tex': mats.get(mat.casefold(), {}),
                          'file': model.material_files.get(mat), 'vertices': draw['nv'],
                          'triangles': len(draw['triangles']), 'index': i})
        np.savez_compressed(self.output / f'{tag}.npz', **arr)
        data = {'bones': bones, 'parents': parents, 'draws': draws, 'location': origin, 'sha256': digest(raw)}
        self.sources[tag] = {'location': origin, 'sha256': digest(raw)}
        write_json(self.output / f'{tag}.json', data)
        print(f'{tag}: {len(bones)} bones, {len(draws)} draws, {sum(d["vertices"] for d in draws)} vertices', flush=True)
        return bones, parents, G

    def animation(self, tag, path, rig, pristine=False):
        raw, origin = self.get(path, pristine)
        a = Anims(raw)
        names, parents, G = rig
        if tag == 'kart':
            clips = KART_CLIPS
        else:
            clips = {key: (value if value.startswith('race_') else 'race_driver_' + value,)
                     for key, value in DRIVER_CLIPS.items() if key != 'drift_reference'}
        sk = a.sk
        idx = {name: i for i, name in enumerate(sk['bones'])}
        ref = np.array([_trs(*r[:3]) for r in sk['ref']])
        inverses = np.linalg.inv(G)
        matrices, info = {}, {}
        for key, paths in clips.items():
            if not all(a.has(p) for p in paths):
                self.notes.append(f'{tag}: clip {paths} missing')
                continue
            tracks = [a.anim(p) for p in paths]
            first = tracks[0]
            zero = ref.copy()
            if key == 'steer':
                idle = a.anim('race_kartbase_idle' if tag == 'kart' else 'race_driver_idle')
                set_tracks(zero, idx, idle, 0)
            # 30 Hz scene playback using the native clip duration, including both endpoints.
            frames = max(1, 1 + round(first['duration'] * 30))
            if key == 'accelerate' and frames > 91:
                frames = 91
            values = np.zeros((frames, len(names), 4, 4), np.float32)
            for f in range(frames):
                local = zero.copy()
                for track in tracks:
                    source_frame = min(1., f / max(1, round(first['duration'] * 30))) * (track['nframes'] - 1)
                    set_tracks(local, idx, track, source_frame)
                world = local.copy()
                for i, p in enumerate(sk['parents']):
                    if p >= 0:
                        world[i] = world[p] @ local[i]
                for i, name in enumerate(names):
                    parent = parents[i]
                    if name in idx:
                        values[f, i] = world[idx[name]]
                    elif parent is not None and parent >= 0:
                        values[f, i] = values[f, parent] @ inverses[parent] @ G[i]
                    else:
                        values[f, i] = G[i]
            if not np.isfinite(values).all():
                raise ValueError(f'{tag}: non-finite transforms in {key}')
            matrices[key] = values
            info[key] = {'files': list(paths), 'seconds': first['duration'], 'source_frames': first['nframes'], 'baked_frames_30fps': frames}
        np.savez_compressed(self.output / f'{tag}_anim.npz', **matrices)
        metadata = {'location': origin, 'sha256': digest(raw), 'inventory': a.names, 'clips': info,
                    'hka_hierarchy': dict(zip(sk['bones'], sk['parents'])),
                    'missing_mesh_bones': [name for name in names if name not in idx]}
        self.sources[f'{tag}_animation'] = metadata
        print(f'{tag}: {len(matrices)} native clips baked at 30 fps', flush=True)


def set_tracks(local, indices, clip, frame):
    for track_name, trs in zip(clip['annot'], hkx.sample(clip, frame)):
        i = indices.get(track_name)
        if i is not None:
            local[i] = _trs(*trs)


def package_model(lab, path, tag, live_comparison=False, donor='babycrash', lod=1):
    skin = f'archives/driver{donor}_outfit_default_skins.pak'
    materials = f'archives/driver{donor}_outfit_default_materials.pak'
    cutscene = f'archives/driver{donor}_outfit_default_cutscene_skins.pak'
    with zipfile.ZipFile(path) as archive, TemporaryDirectory(prefix='ctr_candidate_') as tmp:
        ops = {op['asset'].lower(): op for op in json.loads(archive.read('mod.json'))['operations']}
        # The live archives may have a different candidate installed. Package
        # material dependencies can also be direct entries in update*.pak.
        for key, op in ops.items():
            if key.startswith(('textures/', 'materialinstances/')):
                raw = archive.read(op['payload'])
                if digest(raw) != op['patched_sha256']:
                    raise ValueError(f'{path.name}: payload hash mismatch for {key}')
                lab.overlay[key] = (raw, f'{path.name} > {op["archive"]} > {op["asset"]}')
        for key in (materials, cutscene, skin):
            if key == cutscene and key not in ops:
                continue
            raw = archive.read(ops[key]['payload'])
            if digest(raw) != ops[key]['patched_sha256']:
                raise ValueError(f'{path.name}: payload hash mismatch for {key}')
            if live_comparison:
                live, origin = lab.get(key)
                lab.sources[key] = {'location': origin, 'sha256': digest(live), 'byte_matches_v2_package': live == raw}
            tmp_pak = Path(tmp) / Path(key).name
            tmp_pak.write_bytes(raw)
            pak = ctr_pak.Pak(tmp_pak)
            for e in pak.entries:
                lab.overlay[e.path.casefold()] = (pak.extract(e), f'{path.name} > {key} > {e.path}')
        # the package's own animation file (gesture removals, face channels, root scale): a direct entry or inside any packaged pak
        hka_key = f'anims/drivers/driver{donor}.hka'
        for key, op in ops.items():
            if key == hka_key:
                lab.overlay[hka_key] = (archive.read(op['payload']), f'{path.name} > {op["archive"]} > {op["asset"]}')
            elif key.endswith('.pak') and hka_key not in lab.overlay:
                tmp_pak = Path(tmp) / ('hka_' + Path(key).name)
                tmp_pak.write_bytes(archive.read(op['payload']))
                pak = ctr_pak.Pak(tmp_pak)
                e = next((e for e in pak.entries if e.path.casefold() == hka_key), None)
                if e is not None:
                    lab.overlay[hka_key] = (pak.extract(e), f'{path.name} > {key} > {e.path}')
        mesh_key = f'actors_stripped/drivers/{donor}_lod{lod}_stripped.igz'
        if mesh_key not in lab.overlay:
            raise LookupError(f'{path.name}: missing candidate model {mesh_key}')
        rig = lab.model(tag, mesh_key)
        lab.package_hka = lab.overlay.get(hka_key)
        lab.overlay.clear()
    return rig


def candidate(lab, path, tag, donor='babycrash', lod=1):
    rig = package_model(lab, path, tag, donor=donor, lod=lod)
    base = lab.output / f'{donor}.json'
    ref = json.loads(base.read_text(encoding='utf-8')) if base.is_file() else None
    if getattr(lab, 'package_hka', None):          # animate with the package's own .hka, not the donor's pristine one
        hka_key = f'anims/drivers/driver{donor}.hka'
        lab.overlay[hka_key] = lab.package_hka
        lab.animation(tag, hka_key, rig, False)
        lab.overlay.clear()
        lab.sources[f'{tag}_animation']['package_hka'] = True
    elif ref is None or rig[0] != ref['bones'] or rig[1] != ref['parents']:
        lab.animation(tag, f'anims/drivers/driver{donor}.hka', rig, True)
    else:
        copyfile(lab.output / f'{donor}_anim.npz', lab.output / f'{tag}_anim.npz')
        lab.sources[f'{tag}_animation'] = {'same_native_hka_sample_order_as': f'{donor}_animation'}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--game', required=True, type=Path)
    cli.add_argument('--skinmaker', required=True, type=Path)
    cli.add_argument('--package', type=Path, help='legacy: the approved package shown as tag v2 (optional)')
    cli.add_argument('--out', required=True, type=Path)
    cli.add_argument('--candidate', type=Path)
    cli.add_argument('--candidate-tag', default='v3')
    cli.add_argument('--candidate-lod', type=int, choices=range(4), default=1)
    cli.add_argument('--candidate-extra-lods', type=int, nargs='*', choices=range(4), default=[])
    cli.add_argument('--candidate-donor', default='babycrash', help='driver key the candidate package replaces')
    cli.add_argument('--backups', type=Path, help='folder with manifest.json of pristine donor originals (only if the live donor is modded)')
    cli.add_argument('--donors', default='babycrash,babycoco,polar,pura,babycortex', help='native donors to cache: tag[:stem[:anim]] list')
    args = cli.parse_args()
    if b'CUSA13795' not in (args.game / 'sce_sys/param.sfo').read_bytes() or b'01.21' not in (args.game / 'sce_sys/param.sfo').read_bytes():
        raise ValueError('Expected USA CUSA13795 01.21')
    sys.path.insert(0, str(args.skinmaker))
    global Texture, Anims, ctr_pak, hkx, _trs, material_textures, StaticModel
    from ctrskin import hkx
    from ctrskin.archives import GameIndex
    from ctrskin.gamepreview import Anims, _trs
    from ctrskin.igzfile import ctr_pak
    from ctrskin.materials import material_textures
    from ctrskin.model import Model, ModelError
    from ctrskin.texcodec import Texture

    class StaticModel(Model):
        def _bones(self):
            try:
                return super()._bones()
            except ModelError as exc:
                if str(exc) != 'El modelo no tiene esqueleto':
                    raise
                return []

    index = GameIndex(args.game)
    keys = {d.split(':')[0] for d in args.donors.split(',')} | {args.candidate_donor}
    index.open_nested(r'^archives/driver(?:%s)(?:\.pak|_outfit_default)' % '|'.join(sorted(keys)))
    lab = Reference(index, args.out, args.backups, args.package)
    if args.candidate:
        provenance = json.loads((args.out / 'provenance.json').read_text(encoding='utf-8'))
        lab.sources.update(provenance['assets'])
        candidate(lab, args.candidate, args.candidate_tag, args.candidate_donor, args.candidate_lod)
        for lod in args.candidate_extra_lods:
            if lod != args.candidate_lod:
                candidate(lab, args.candidate, f'{args.candidate_tag}_lod{lod}', args.candidate_donor, lod)
        provenance['notes'] = sorted(set(provenance['notes'] + lab.notes))
        write_json(args.out / 'provenance.json', provenance)
        index.close()
        return
    kart = lab.model('kart', 'actors/karts/kartbase/kartbase_lod0.igz')
    lab.model('kart_cutscene', 'actors/karts/kartcrash/kartbasecutscene.igz')
    for side in 'lr':
        lab.model(f'wheel_{side}', f'models/karts/wheels/kartcrash_wheel_{side}_lod0.igz')
    lab.animation('kart', 'anims/karts/kartcrash.hka', kart)
    plan = []
    for d in args.donors.split(','):
        t, st, an = (d.split(':') + [None, None])[:3]
        plan.append((t, st or ('driver' + t if t in ('polar', 'pura') else t), an or t))
    if args.package:
        plan.append(('v2', 'babycrash', 'babycrash'))
    for tag, stem, anim in plan:
        path = f'actors_stripped/drivers/{stem}_lod1_stripped.igz'
        hka = f'anims/drivers/driver{anim}.hka'
        if not index.find(path) or not index.find(hka):
            lab.notes.append(f'{tag}: no race mesh and animation pair; UI hits: {list(index.search(tag))[:12]}')
            continue
        pristine = tag == 'babycrash' and bool(lab.originals)
        preferred = f'driver{anim}_outfit_default_skins.pak' if tag in ('babycrash', 'babycoco', 'v2') else None
        if tag == 'v2':
            rig = package_model(lab, args.package, tag, live_comparison=True)
        elif tag == 'babycrash':
            rig = lab.model(tag, path, pristine, preferred)
        else:
            rig = lab.model(tag, path)
        lab.animation(tag, hka, rig, tag in ('babycrash', 'v2'))
    write_json(args.out / 'provenance.json', {'build': 'CUSA13795 01.21', 'assets': lab.sources, 'notes': sorted(set(lab.notes))})
    index.close()


if __name__ == '__main__':
    main()
