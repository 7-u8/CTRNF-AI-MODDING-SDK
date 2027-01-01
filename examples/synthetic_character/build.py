#!/usr/bin/env python
"""Build Marlo, the example character, from nothing to a checked mod zip (workflows/own_character.md, every step).

  py examples/synthetic_character/build.py --out <dir> [--install]

Needs the SDK configured (`py tools/ctr.py init`): the game, ctrchar, Blender, ffmpeg. Nothing of the game is in this folder: the donor
skeleton, clips, textures and banks are read from your copy. `--install` also installs the zip into that copy and restores it again
(game closed); without it the install is only a dry run. Writes <out>/report.json with one entry per stage, and stops at the first failure.
Every number in the report is measured on the files, most of them on the finished zip. Nothing here shows how it looks in game.
"""
import argparse
import json
import re
import os
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SDK = HERE.parents[1]
sys.path[:0] = [str(HERE), str(SDK), str(SDK / 'templates'), str(SDK / 'tools')]
import design  # noqa: E402

KEY, STEM, CAP = 'coco', 'drivercoco', 'Coco'
SELECT_ICON = '12'                                   # ctrchar audio ui Coco
TEX = 'textures/colormap,textures@!actors!playable!coco!%s`tif,111.igz'
MATS = 'materialinstances/actors/octane/characters/cocodriver_materials.igz'
VFX = 'vfx/ctr/podium/ctr_h100_pod_coco_camflash.igz'
CHAIN = ['Bone_Ponytail', 'Bone_PonytailB', 'Bone_PonytailC', 'Bone_PonytailD', 'Bone_PonytailE',
         'Bone_L_SkirtBack', 'Bone_L_SkirtBackB', 'Bone_R_SkirtBack', 'Bone_R_SkirtBackB']
LOD_SHARE = (1.0, 0.55, 0.38, 0.2, 0.12)
CHECK_CLIPS = ('race_driver_idle', 'race_driver_turn_partial', 'race_driver_jump_loop', 'race_driver_boost_loop')


class Failed(Exception):
    pass


def need(ok, message):
    if not ok:
        raise Failed(message)


class Build:
    def __init__(self, out):
        from ctrsdk import config
        self.cfg = config.load()
        for k, hint in (('game_dir', 'py tools/ctr.py init --game <dir>'), ('ctrchar', 'py tools/ctr.py init --ctrchar <exe>'),
                        ('blender', 'py tools/ctr.py init --blender <blender.exe>'), ('ffmpeg', 'py tools/ctr.py init --ffmpeg <ffmpeg.exe>')):
            need(self.cfg.get(k) and (k == 'game_dir' or Path(self.cfg[k]).is_file()), '%s is not set: %s' % (k, hint))
        self.out = Path(out).resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        self.report = dict(character='Marlo', donor=CAP, stages=[])
        self.zip = self.out / 'marlo.zip'

    def run(self, argv, **env):
        r = subprocess.run([str(a) for a in argv], capture_output=True, text=True, encoding='utf-8', errors='replace',
                           env=dict(os.environ, **env), stdin=subprocess.DEVNULL, cwd=str(self.out))
        with open(self.out / 'commands.log', 'a', encoding='utf-8') as log:
            log.write('$ %s\n%s\n%s\nexit %d\n' % (' '.join(map(str, argv)), r.stdout[-6000:], r.stderr[-6000:], r.returncode))
        need(r.returncode == 0, '%s failed (exit %d): %s' % (Path(str(argv[1])).name if len(argv) > 1 else argv[0], r.returncode,
                                                             (r.stderr or r.stdout).strip()[-900:]))
        return r.stdout

    def py(self, script, *args, **env):
        return self.run([sys.executable, SDK / script, *args], **env)

    def eng(self, *args):
        out = self.run([self.cfg['ctrchar'], *args])
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            return out

    def stage(self, name, fn):
        t = time.time()
        row = dict(stage=name, ok=False)
        self.report['stages'].append(row)
        print('== %s' % name, flush=True)
        try:
            row['facts'] = fn() or {}
            row['ok'] = True
        except (Failed, Exception, SystemExit) as e:          # every failure goes into the report, then stops the build
            row['error'] = '%s: %s' % (type(e).__name__, e)
        row['seconds'] = round(time.time() - t, 1)
        (self.out / 'report.json').write_text(json.dumps(self.report, indent=1, default=str), encoding='utf-8')
        print('   %s %s' % ('ok' if row['ok'] else 'FAILED', row.get('error') or json.dumps(row['facts'], default=str)[:600]), flush=True)
        if not row['ok']:
            raise SystemExit(1)

    # ------------------------------------------------------------------ stages
    def donor(self):
        from author_clips import Skeleton
        from ctrsdk.native.archives import GameIndex
        from ctrsdk.native.gamepreview import Anims
        from ctrsdk.skinmaker import kit, packkit
        self.ix = GameIndex(packkit.GAME, log=lambda *_: None)
        self.locs, self.models, self.ref, _ = kit.donor(self.ix, r'^archives/driver%s(_|\.pak$)' % KEY, r'(^|/)%s_lod_?\d_stripped' % STEM)
        need(len(self.locs) == 5, 'expected 5 LODs of %s, found %d' % (STEM, len(self.locs)))
        hka = self.ix.find('anims/drivers/%s.hka' % STEM)
        need(hka, 'no .hka of the donor')
        self.native_hka = hka[0].read()
        (self.out / 'native.hka').write_bytes(self.native_hka)
        self.anims = Anims(self.native_hka)
        self.skel = Skeleton(self.anims, self.ref)
        parents = [-1 if p is None else p for p in self.skel.parents]
        native = self.skel.bind[:, :3, 3].copy()
        ours, scale = design.joints(self.skel.names, parents, native)
        self.parents, self.native_joints, self.joints_ours = parents, native, ours
        np.savez(self.out / 'joints.npz', names=np.array(self.skel.names), native=native, ours=ours, scale=scale)
        os.environ['MARLO_JOINTS'] = str(self.out / 'joints.npz')
        return dict(bones=len(self.skel.names), clips=len(self.anims.names), lod_bytes=[len(l[0].read()) for _, l in sorted(self.locs.items())])

    def model(self):
        from ctrsdk.skinmaker import packkit
        J = {n: self.joints_ours[i] for i, n in enumerate(self.skel.names)}
        m = design.build(J)
        colours = {c: design.PALETTE[c] for c in dict.fromkeys(m['C'])}
        atlas, _, rows = packkit.ramp_atlas(colours)
        light = np.clip(0.62 + 0.38 * m['N'][:, 2] + 0.1 * m['N'][:, 0], 0, 1)
        m['UV'] = np.array([[packkit.ramp_u(float(x)), rows[c]] for x, c in zip(light, m['C'])])
        from PIL import Image
        Image.fromarray(atlas).save(self.out / 'atlas.png')
        self.atlas, self.design = atlas, m
        meta = dict(bones=list(self.skel.names), parents=self.parents, joints=self.joints_ours.tolist(), materials=design.MATERIALS, weights=m['W'])
        np.savez(self.out / 'design.npz', P=m['P'], N=m['N'], T=m['T'], M=m['M'], UV=m['UV'], meta=json.dumps(meta))
        glb = self.out / 'marlo.glb'
        made = self.run([self.cfg['blender'], '-b', '--factory-startup', '--python-exit-code', '1', '-P', HERE / 'blender_make.py', '--',
                         self.out / 'design.npz', glb])
        need('@@MADE@@' in made and glb.is_file(), 'Blender did not write the GLB')
        return dict(vertices=len(m['P']), triangles=len(m['T']), colours=len(colours), glb_bytes=glb.stat().st_size)

    def imported(self):
        """GLB -> mesh JSON through the engine, checked against the design"""
        self.eng('geom', 'convert', self.out / 'marlo.glb', self.out / 'lod0.json')
        mesh = json.loads((self.out / 'lod0.json').read_text())
        from scipy.spatial import cKDTree
        P = np.array(mesh['positions'])
        d, at = cKDTree(self.design['P']).query(P)
        need(d.max() < 0.05, 'the imported mesh is not the designed one: %.2f units off' % d.max())
        need(sorted(mesh['materials']) == sorted(design.MATERIALS), 'materials lost in import: %s' % mesh['materials'])
        need(len(mesh['triangles']) == len(self.design['T']), 'triangles changed in import')
        bones = {b for row in mesh['weights'] for b, _ in row}
        want = {b for row in self.design['W'] for b in row}
        need(bones == want, 'bones changed in import: missing %s extra %s' % (sorted(want - bones)[:5], sorted(bones - want)[:5]))
        return dict(vertices=len(P), max_position_error=round(float(d.max()), 4), bones=len(bones))

    def lods(self):
        import fit_character as FC
        from ctrsdk.skinmaker import rigcheck
        from author_clips import native_motion
        tris = len(self.design['T'])
        motion = [native_motion(self.anims, c, self.skel) for c in ('race_driver_idle', 'race_driver_turn_partial', 'race_driver_jump_loop')]
        motion = {n: np.concatenate([m[:, i] for m in motion]) for i, n in enumerate(self.skel.names)}
        facts = []
        for k, (share, (path, _)) in enumerate(zip(LOD_SHARE, sorted(self.locs.items()))):
            src = self.out / ('lod%d.json' % k)
            error = None
            if k:
                error = self.eng('geom', 'reduce', self.out / 'lod0.json', int(tris * share), src)['error_units']
            mesh = json.loads(src.read_text())
            W = [dict(row) for row in mesh['weights']]
            have = {b['name'] for b in self.models[path].bones if b['blend_index'] is not None}
            used = sorted({b for w in W for b in w})
            P = np.array(mesh['positions'])
            centers = {b: P[[b in w for w in W]].mean(0) for b in used}
            fold = rigcheck.fold_bones(used, have, centers, motion) if set(used) - have else {b: b for b in used}
            for i, w in enumerate(W):
                new = {}
                for b, x in w.items():
                    new[fold[b]] = new.get(fold[b], 0) + x
                W[i] = dict(sorted(new.items(), key=lambda t: -t[1])[:4])
                total = sum(W[i].values())
                W[i] = {b: x / total for b, x in W[i].items()}
            names = mesh['materials']
            host = np.array([design.MATERIALS.index(names[i]) for i in mesh['triangle_material']])
            FC.save(self.out / ('lod%d.npz' % k), dict(P=P, N=np.array(mesh['normals']), UV=np.array(mesh['uvs']),
                    T=np.array(mesh['triangles']), M=host, MAT=host, W=W))
            facts.append(dict(triangles=len(host), vertices=len(P), folded_bones=sum(a != b for a, b in fold.items()), error=error))
        need(all(a['triangles'] > b['triangles'] for a, b in zip(facts, facts[1:])), 'LOD triangle counts do not fall')
        return dict(lods=facts)

    def motion(self):
        """every clip of the donor with Marlo's proportions, then lag on the ponytail and coat tails"""
        out = self.py('templates/author_clips.py', KEY, self.out / 'body.hka', '--clips', '.', '--motion', HERE / 'motion.py')
        rep = json.loads(out[out.index('{'):])
        # every clip as plain frames, the lag of the hanging bones laid over them, then one encode from the native file: its
        # per-clip room then holds whole new curves (adding denser curves to body.hka overflows that room)
        frames = self.out / 'frames'
        shutil.rmtree(frames, ignore_errors=True)
        self.eng('anim', 'export', self.out / 'body.hka', 'all', frames)
        sprung = [c for c in rep['clips'] if 'partial' not in c and 'additive' not in c]
        for clip in sprung:
            tail = self.out / 'spring.json'
            self.eng('anim', 'spring', self.out / 'body.hka', clip, tail, '--chain', ','.join(CHAIN), '--stiffness', '0.8', '--damping', '1')
            f = frames / (clip + '.json')
            data = json.loads(f.read_text())
            data['tracks'].update(json.loads(tail.read_text())['tracks'])
            f.write_text(json.dumps(data))
        # the file keeps the native size, so bones that carry no vertex (and carry no bone that does) may be stored loosely
        used = {b for row in self.design['W'] for b in row}
        for i in reversed(range(len(self.skel.names))):
            if self.skel.names[i] in used and self.parents[i] >= 0:
                used.add(self.skel.names[self.parents[i]])
        soft = {b: [40, 40, 40] for b in self.skel.names if b not in used}
        (self.out / 'soft.json').write_text(json.dumps(soft))
        enc = self.eng('anim', 'encode', self.out / 'native.hka', frames, self.out / 'marlo.hka', '--soft', self.out / 'soft.json')
        need((self.out / 'marlo.hka').stat().st_size == len(self.native_hka), 'the .hka changed its size')
        worst = max(enc['clips'], key=lambda c: c['worst_degrees'][0])
        return dict(clips_written=len(enc['clips']), clips_with_spring=len(sprung), bytes=enc['bytes'], native_bytes=len(self.native_hka),
                    worst_encoding_error_degrees=round(worst['worst_degrees'][0], 2), worst_clip=worst['clip'], worst_bone=worst['worst_degrees'][1],
                    bones_stored_loosely=len(soft))

    def group(self, path):
        """(copies of the version the game loads, its bytes)"""
        copies = self.ix.find(path)
        need(copies, 'not in the game: ' + path)
        data = copies[0].read()
        return [c for c in copies if c.read() == data], data

    def materials(self):
        """glow and pulse on the second host material, and a few host flags off; textures for the glow"""
        from ctrsdk.native.texcodec import Texture
        from ctrsdk.skinmaker import material
        copies = [c for c in self.ix.find(MATS) if 'outfit_default_materials' in c.describe().lower()]
        need(copies, 'the default outfit has no ' + MATS)
        data = copies[0].read()
        groups = []
        for c in self.ix.find(MATS):
            b = c.read()
            if b not in groups:
                groups.append(b)
        self.mats_version = groups.index(data)
        off = []
        for name in design.MATERIALS:
            for mat, const, value in material.list_bools(data):
                if mat == name and value and const and const.split('__')[-1] in ('iridescentEnabled', 'parallaxMapping', 'useVertAlphaAsHeight'):
                    data = material.material_bool(data, mat, const, 0)
                    off.append('%s.%s' % (mat, const.split('__')[-1]))
        data = material.set_emissive(data, 'Coco_Hair', 'coco_hairstrands_c')
        (self.out / 'mats_glow.igz').write_bytes(data)
        self.eng('render', 'anim-add', self.out / 'mats_glow.igz', 'Coco_Hair', 'pulse', '2', '1', '1', '1', '0.25', '0.25', '0.25', self.out / 'mats.igz')
        check = self.eng('render', 'check', self.out / 'mats.igz')
        need(not check.get('errors'), 'render check: %s' % check)
        for stem, name, make in (('coco_hair_c', 'hair_c.igz', None), ('coco_hairstrands_c', 'mask.igz', 255)):
            _, old = self.group(TEX % stem)
            t = Texture(old)
            if make is None:
                from PIL import Image
                px = np.asarray(Image.fromarray(self.atlas).resize((t.w, t.h), Image.Resampling.BOX))
            else:
                px = np.full((t.h, t.w, 4), make, np.uint8)
            (self.out / name).write_bytes(t.with_image(px))
        return dict(flags_off=off, emissive='Coco_Hair', animation='pulse 2 s', render_check=check.get('counts', check.get('errors')))

    def effect(self):
        _, old = self.group(VFX)
        (self.out / 'vfx_native.igz').write_bytes(old)
        self.eng('render', 'vfx-set', self.out / 'vfx_native.igz', 'all', 'tint=0.35,1.0,0.9', self.out / 'vfx.igz')
        self.eng('render', 'vfx-check', self.out / 'vfx.igz')
        need((self.out / 'vfx.igz').read_bytes() != old, 'the effect did not change')
        return dict(effect=VFX, copies=len(self.ix.find(VFX)), note='tint of the podium camera flash; other drivers that use this file share it')

    def pictures_and_voices(self):
        from PIL import Image, ImageDraw
        P = design.PALETTE
        im = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        ink = (20, 24, 30, 255)
        d.ellipse((60, 50, 452, 470), fill=P['hair'], outline=ink, width=16)
        d.ellipse((104, 130, 408, 470), fill=P['skin'], outline=ink, width=12)
        for x in (190, 322):
            d.ellipse((x - 44, 225, x + 44, 315), fill=P['white'], outline=ink, width=8)
            d.ellipse((x - 24, 245, x + 24, 300), fill=P['iris'])
            d.ellipse((x - 10, 262, x + 10, 286), fill=P['pupil'])
            d.line((x - 44, 200, x + 44, 188), fill=P['brow'], width=18)
        d.arc((186, 300, 326, 410), 25, 155, fill=P['lip'], width=20)
        d.ellipse((392, 30, 478, 116), fill=P['glow'], outline=ink, width=10)
        d.rectangle((120, 440, 392, 500), fill=P['scarf'], outline=ink, width=10)
        im.resize((256, 256), Image.Resampling.LANCZOS).save(self.out / 'icon.png')
        raw, wavs = self.out / 'tones', self.out / 'wav'
        raw.mkdir(exist_ok=True)
        tones = dict(hurt1=(520, 300, 0.35), hurt2=(460, 240, 0.4), hurt3=(380, 200, 0.45), spin1=(300, 700, 0.7), taunt1=(600, 600, 0.4),
                     boost1=(400, 900, 0.5), boost2=(500, 1000, 0.45), air1=(700, 1100, 0.55), air2=(650, 950, 0.5), pass1=(620, 740, 0.35),
                     pass2=(560, 840, 0.35), item1=(800, 800, 0.25), item2=(900, 700, 0.25), win1=(600, 1200, 0.8), sad1=(420, 180, 0.8),
                     select1=(660, 990, 0.6))
        for name, (f0, f1, sec) in tones.items():
            rate = 44100                                                       # not the game's format on purpose: voice_prep converts
            f = np.linspace(f0, f1, int(rate * sec))
            phase = 2 * np.pi * np.cumsum(f) / rate
            a = (np.sin(phase) + 0.3 * np.sin(2 * phase)) * np.minimum(1, np.minimum(np.arange(len(f)), len(f) - np.arange(len(f))) / (rate * 0.02)) * 0.4
            with wave.open(str(raw / (name + '.wav')), 'wb') as w:
                w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
                w.writeframes(np.repeat((a * 32767).astype('<i2'), 2).tobytes())
        self.py('tools/voice_prep.py', raw, wavs, '--rms', '0.11')
        plan = dict(events={
            'BeenHit': ['hurt1', 'hurt2', 'hurt3'], 'BeenHit_Burned': ['hurt2'], 'BeenHit_Crushed': ['hurt3'], 'BeenHit_Eaten': ['hurt1'],
            'BeenHit_Electrified': ['hurt2'], 'BeenHit_Light': ['hurt1'], 'BeenHit_Ntropied': ['hurt3'], 'SpinningOut': ['spin1'], 'ShieldedHit': ['taunt1'],
            'Boosting': ['boost1', 'boost2'], 'BigAir': ['air1', 'air2'], 'PassingRacer': ['pass1', 'pass2'], 'ItemUse': ['item1', 'item2'],
            'ItemDrop': ['item2', 'item1'], 'Positive': ['boost1', 'win1'], 'Negative': ['sad1'], 'Win': ['win1'], 'Lose': ['sad1'],
            'Selected': ['select1'], 'Podium_Lose': ['sad1'], 'Podium_Victory': ['win1']}, line_rates=True, podium={}, clean_voice=True)
        # the donor's bank may have more events than the common ones (outfit podium lines): every family needs a line
        from ctrsdk.audio import event_family
        bank = json.loads(self.py('tools/ctr.py', '--json', 'voice-bank', KEY))
        for e in bank['events']:
            plan['events'].setdefault(event_family(e['event']), ['sad1' if 'Lose' in e['event'] else 'win1'])
        (self.out / 'voice_plan.json').write_text(json.dumps(plan, indent=1))
        self.py('tools/ctr.py', '--json', 'voice-plan', self.out / 'voice_plan.json')
        return dict(icon='icon.png', voice_lines=len(tones))

    def pack(self):
        comp = self.ix.search(r'^textures/composite3halfres,textures@!\{default_b`png,actors!playable!coco!coco_g`tif')
        norm = self.ix.search(r'^textures/normalmap,textures@!actors!playable!coco!coco_n`tif')
        need(len(comp) == 1 and len(norm) == 1, 'composite or normal map of the donor not found')
        extra = ['anims/drivers/%s.hka#0=%s' % (STEM, self.out / 'marlo.hka'), '%s#%d=%s' % (MATS, self.mats_version, self.out / 'mats.igz'),
                 '%s#0=%s' % (TEX % 'coco_hair_c', self.out / 'hair_c.igz'), '%s#0=%s' % (TEX % 'coco_hairstrands_c', self.out / 'mask.igz'),
                 '%s#0=%s' % (VFX, self.out / 'vfx.igz')]
        self.py('templates/build_character.py', '--driver', KEY, '--outfit', STEM,
                '--lod', *[self.out / ('lod%d.npz' % k) for k in range(5)], '--host', *design.MATERIALS,
                '--colormap', TEX % 'coco_c', '--atlas', self.out / 'atlas.png', '--composite', next(iter(comp)), '--normalmap', next(iter(norm)),
                '--icon', self.out / 'icon.png', '--select-icon', SELECT_ICON, '--voice', self.out / 'voice_plan.json', self.out / 'wav',
                *[x for e in extra for x in ('--extra', e)], '--name', 'Marlo (example character)', '--out', self.zip)
        need(self.zip.is_file(), 'no zip')
        return dict(zip=self.zip.name, bytes=self.zip.stat().st_size)

    def validate(self):
        v = json.loads(self.py('tools/ctr.py', '--json', 'mod-validate', self.zip))
        need(v.get('ok'), 'mod-validate: %s' % v)
        a = self.eng('atlas', 'validate', self.zip)
        (self.out / 'atlas_validate.json').write_text(json.dumps(a, indent=1))
        text = json.dumps(a)
        need(a.get('ok', a.get('verdict') != 'fail') and not a.get('errors'), 'atlas validate: %s' % text[:800])
        unpack = self.out / 'unpacked'
        shutil.rmtree(unpack, ignore_errors=True)
        self.eng('runtime', 'unpack', self.zip, unpack)
        self.unpacked = unpack
        budget = self.eng('runtime', 'budget', CAP, 'mod=%s' % self.zip)
        (self.out / 'budget.json').write_text(json.dumps(budget, indent=1))
        return dict(mod_validate=v.get('summary', v.get('ok')), atlas=a.get('summary') or {k: a[k] for k in list(a)[:4]})

    def unpacked_file(self, suffix):
        hits = [p for p in self.unpacked.rglob('*') if p.is_file() and p.name.lower().endswith(suffix.lower())]
        need(hits, 'the zip holds no file ending ' + suffix)
        return hits[0]

    def measured(self):
        """geometry, weights, proportions, hands, face and every clip, all read back from the finished zip"""
        from ctrsdk.native.gamepreview import Anims
        lods = []
        for k in range(5):
            f = self.unpacked_file('%s_lod%d_stripped.igz' % (STEM, k))
            info = self.eng('geom', 'model', f)
            bad = info.get('vertices_outside_skin_box', 0)
            need(not bad, 'LOD%d: %s vertices outside the skin box' % (k, bad))
            self.eng('geom', 'export', f, self.out / ('made%d.json' % k))
            m = json.loads((self.out / ('made%d.json' % k)).read_text())
            lods.append(m)
        m = lods[0]
        P = np.array(m['positions'])
        W = [dict(row) for row in m['weights']]
        sums = np.array([sum(w.values()) for w in W])
        need(max(len(w) for w in W) <= 4 and np.abs(sums - 1).max() < 0.02, 'weights: more than 4 or not summing to 1')
        fingers = {'Bone_%s_%s%s' % (s, f, x) for s in 'LR' for f in design.FINGERS for x in ('', 'B', 'C')}
        weighted = {b for w in W for b, x in w.items() if x > 0.2}
        need(fingers <= weighted, 'finger bones without vertices: %s' % sorted(fingers - weighted))
        index = self.skel.index
        inverse = np.linalg.inv(self.skel.bind)
        bones = sorted({b for w in W for b in w})
        X = np.array([[w.get(b, 0) for b in bones] for w in W])
        Ph = np.c_[P, np.ones(len(P))]

        def skin(world):
            mats = np.stack([world[b] @ inverse[index[b]] for b in bones])
            return np.einsum('vb,bij,vj->vi', X, mats, Ph, optimize=True)[:, :3]

        made, native = Anims(self.unpacked_file('%s.hka' % STEM).read_bytes()), self.anims
        need(sorted(made.names) == sorted(native.names), 'clip list changed')
        # proportions: seated height of the body in the driving idle, against the donor's own model
        first = sorted(self.locs.items())[0][1][0].read()
        (self.out / 'native_lod0.igz').write_bytes(first)
        self.eng('geom', 'export', self.out / 'native_lod0.igz', self.out / 'native0.json')
        n = json.loads((self.out / 'native0.json').read_text())
        nb = sorted({b for row in n['weights'] for b, _ in row})
        nX = np.array([[dict(row).get(b, 0) for b in nb] for row in n['weights']])
        wn = native.world('race_driver_idle', 0)
        nmats = np.stack([wn[b] @ inverse[index[b]] for b in nb])
        nP = np.einsum('vb,bij,vj->vi', nX, nmats, np.c_[np.array(n['positions']), np.ones(len(n['positions']))], optimize=True)[:, :3]
        wm = made.world('race_driver_idle', 0)
        mine = skin(wm)
        # hair and ears are shape, not size: both bodies are measured without the vertices that mostly hang on them
        def height(Q, weights, names):
            loose = [i for i, b in enumerate(names) if any(k in b for k in ('Pony', 'Hair', '_Ear', 'Antenna'))]
            z = Q[weights[:, loose].sum(1) < 0.5, 2]
            return float(z.max() - z.min())
        ratio = height(mine, X, bones) / height(nP, nX, nb)
        need(0.85 < ratio < 1.12, 'seated height is %.2f of the donor: outside the native range' % ratio)
        # every clip: finite, moving, hands where the native hands are
        clips, worst_hand, face = {}, (0.0, ''), dict(lid=0.0, jaw=0.0, eye=0.0)
        head_part = {b: X[:, bones.index(b)] > 0.9 for b in ('Bone_Head',)}['Bone_Head']
        groups = dict(lid=[b for b in bones if 'lid' in b], jaw=['Bone_jaw'], eye=['Bone_L_eye', 'Bone_R_eye'])
        masks = {k: (X[:, [bones.index(b) for b in v]].sum(1) > 0.6) for k, v in groups.items()}
        tail = X[:, bones.index('Bone_PonytailE')] > 0.5
        tail_move = coat_move = 0.0
        coat = X[:, bones.index('Bone_L_SkirtBackB')] > 0.5
        for name in made.names:
            frames = made.clips[name]['nframes']
            take = sorted(set(range(0, frames, max(frames // 24, 1))) | {frames - 1})
            poses = []
            for f in take:
                w = made.world(name, f)
                v = skin(w)
                need(np.isfinite(v).all(), '%s frame %d: broken numbers' % (name, f))
                head = w['Bone_Head'] @ inverse[index['Bone_Head']]
                local = (np.c_[v, np.ones(len(v))] @ np.linalg.inv(head).T)[:, :3]          # seen from the head
                poses.append((v, local))
                if 'additive' not in name:                                      # the coat tails, seen from the chest
                    seen = (np.c_[v[coat], np.ones(coat.sum())] @ np.linalg.inv(w['Bone_Spine1'] @ inverse[index['Bone_Spine1']]).T)[:, :3]
                    if f == take[0]:
                        coat_first = seen
                    coat_move = max(coat_move, float(np.linalg.norm(seen - coat_first, axis=1).max()))
                if name.startswith('race_driver_') and 'additive' not in name:
                    nw = native.world(name, f)
                    for s in 'LR':
                        d = float(np.linalg.norm(w['Bone_%s_Hand' % s][:3, 3] - nw['Bone_%s_Hand' % s][:3, 3]))
                        if d > worst_hand[0]:
                            worst_hand = (d, '%s frame %d' % (name, f))
            V = np.stack([p[0] for p in poses])
            L = np.stack([p[1] for p in poses])
            clips[name] = round(float(np.linalg.norm(V - V[0], axis=2).max()), 2)
            if 'additive' in name:
                continue                                                       # a difference to add, not a pose of its own
            for k, mask in masks.items():
                face[k] = max(face[k], float(np.linalg.norm(L[:, mask] - L[:1, mask], axis=2).max()))
            tail_move = max(tail_move, float(np.linalg.norm(L[:, tail] - L[:1, tail], axis=2).max()))
        still = [c for c, d in clips.items() if d < 0.5 and 'additive' not in c]
        need(not still, 'clips with no motion: %s' % still)
        need(face['lid'] > 2.0 and face['jaw'] > 1.0 and face['eye'] > 0.3, 'the face does not move: %s' % face)
        need(worst_hand[0] < 4.0, 'a hand is %.1f units from the native hand (%s)' % worst_hand)
        need(tail_move > 2.0, 'the ponytail does not move against the head')
        need(coat_move > 2.0, 'the coat tails do not move against the chest')
        # what the zip replaces besides the models: icons of the three places, voice samples, the effect
        paths = [str(f['path']) for f in json.loads((self.unpacked / 'manifest.json').read_text())['files']]
        holds = {what: sum(bool(re.search(rx, p, re.I)) for p in paths) for what, rx in (
            ('select_icon', 'custo_ico_char_racer_' + SELECT_ICON), ('race_icon', 'hud_racerportrait_' + KEY), ('minimap_icon', 'minimaps_portrait_' + KEY),
            ('voice_samples', 'vo_%s_race' % KEY), ('effect', 'camflash'), ('clip_file', r'%s[.]hka' % STEM))}
        need(all(holds.values()), 'missing in the zip: %s' % holds)
        (self.out / 'clips.json').write_text(json.dumps(clips, indent=1))
        return dict(clips_in_file=len(made.names), clips_checked=len(clips), least_motion=min(clips.items(), key=lambda kv: kv[1]),
                    seated_height_vs_donor=round(ratio, 3), worst_hand_offset=[round(worst_hand[0], 2), worst_hand[1]],
                    face_motion_units={k: round(v, 2) for k, v in face.items()}, ponytail_motion_units=round(tail_move, 2), coat_motion_units=round(coat_move, 2), zip_replaces=holds,
                    weighted_finger_bones=len(fingers), lod_triangles=[len(x['triangles']) for x in lods], head_vertices=int(head_part.sum()))

    def motion_checks(self):
        hka = self.unpacked_file('%s.hka' % STEM)
        rep = {}
        for cmd in (('check', hka, self.out / 'native.hka'), ('quality', hka, self.out / 'native.hka'), ('signs', hka)):
            r = self.eng('anim', *cmd)
            (self.out / ('anim_%s.json' % cmd[0])).write_text(json.dumps(r, indent=1) if not isinstance(r, str) else r)
            if cmd[0] == 'check':
                errors = r.get('errors', [])
                need(not errors, 'anim check: %s' % json.dumps(errors)[:800])
                rep['warnings'] = r.get('warnings', 0)
        # hands on the wheel of a native kart while steering: the same command on the donor's file and on ours, in metres
        self.eng('get', 'update.pak:archives/KartSpeed.pak>anims/Karts/KartSpeed.hka', self.out / 'kart.hka')
        ours, theirs = [self.eng('anim', 'hands', f, self.out / 'kart.hka')['rows'] for f in (hka, self.out / 'native.hka')]
        off = max(float(np.linalg.norm(np.subtract(a[s], b[s]))) for a, b in zip(ours, theirs) for s in ('left', 'right'))
        need(off < 0.05, 'a hand is %.3f m from where the donor holds the wheel' % off)
        rep.update(wheel_positions=len(ours), hands_from_donor_grip_m=round(off, 3))
        return rep

    def views(self):
        """pictures of the finished zip; look at them: a correct number with a broken figure is a failure"""
        made = []
        for name, args in (('front_side', ['clip=race_driver_idle', 'times=0', 'angles=0,45,90,180', 'size=512']),
                           ('steer', ['clip=race_driver_turn_partial', 'times=0,1.5,4.5', 'angles=0,150', 'pitch=20']),
                           ('podium', ['clip=race_podium_victory', 'times=1,3,5', 'angles=0,40']),
                           ('face', ['clip=race_driver_idle', 'times=0,0.45', 'angles=0,30', 'bone=Bone_Head', 'zoom=4', 'size=512']),
                           ('lod0', ['clip=race_driver_idle', 'times=0', 'angles=0,180', 'lod=0'])):
            out = self.out / ('view_%s.png' % name)
            self.eng('view', CAP, out, 'mod=%s' % self.zip, *args)
            need(out.is_file(), 'no picture ' + out.name)
            made.append(out.name)
        return dict(pictures=made)

    def install(self, real):
        name = 'marlo_example'
        dry = json.loads(self.py('tools/ctr.py', '--json', 'install', self.zip, '--name', name, '--dry-run'))
        conflicts = dry.get('conflicts')
        need(conflicts == 0, 'dry run: %s' % json.dumps(dry)[:600])
        facts = dict(dry_run_entries=len(dry.get('entries', [])), conflicts=conflicts)
        if real:
            self.py('tools/ctr.py', '--json', 'install', self.zip, '--name', name)
            on = json.loads(self.py('tools/ctr.py', '--json', 'status', '--name', name))
            self.py('tools/ctr.py', '--json', 'restore', '--name', name)
            off = json.loads(self.py('tools/ctr.py', '--json', 'status', '--name', name))
            need(set(on['counts']) == {'ours'} and set(off['counts']) == {'original'}, 'install/restore: %s then %s' % (on['counts'], off['counts']))
            facts.update(installed=on['counts'], restored=off['counts'])
        return facts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', required=True)
    ap.add_argument('--install', action='store_true', help='install into the configured game and restore it again')
    a = ap.parse_args()
    b = Build(a.out)
    (b.out / 'commands.log').unlink(missing_ok=True)
    for name, fn in (('donor', b.donor), ('model', b.model), ('import', b.imported), ('lods', b.lods), ('motion', b.motion),
                     ('materials', b.materials), ('effect', b.effect), ('icons_voices', b.pictures_and_voices), ('pack', b.pack),
                     ('validate', b.validate), ('measured', b.measured), ('motion_checks', b.motion_checks), ('views', b.views),
                     ('install', lambda: b.install(a.install))):
        b.stage(name, fn)
    print('done: %s (report.json, view_*.png beside it)' % b.zip)


if __name__ == '__main__':
    main()
