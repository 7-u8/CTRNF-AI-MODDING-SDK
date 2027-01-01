"""Draws the diagrams and charts of docs/images. Diagrams are SVG text made here; charts read the public registry files.
    py docs/make_figures.py [--sim <folder>]
--sim: folder with the engine project's own output for made-up assets (sim.json, bones.json, particles.json); without it those pictures stay as they are.
Needs matplotlib and Pillow (Arial for measuring text). Photos and renders are not made here: docs/SHOWCASE.md says where they come from."""
import argparse
import json
import sys
from html import escape
from pathlib import Path

import numpy as np
from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / 'docs/images'
BG, CARD, LINE, INK, DIM = '#0f1524', '#1b2438', '#3b4a6b', '#e8edf7', '#9fb0cc'
SDK, ENG, GAME, WARN = '#4cc9f0', '#f8961e', '#b388ff', '#90be6d'


def width(text, size, bold):
    return ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf', size).getlength(text)


class Svg:
    def __init__(self, w, h, title, sub=''):
        self.w, self.h, self.title, self.o = w, h, title, []
        self.text(28, 42, title, 22, INK, True)
        if sub:
            self.text(28, 66, sub, 13.5, DIM)

    def text(self, x, y, t, size=14, colour=INK, bold=False, mid=False, room=None):
        got = width(t, round(size), bold)
        limit = room if room is not None else self.w - 20 - (x if not mid else 0)
        assert got <= limit, f'{self.title}: "{t}" needs {got:.0f} of {limit}'
        self.o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}"{" font-weight=\"700\"" if bold else ""}{" text-anchor=\"middle\"" if mid else ""}>{escape(t)}</text>')

    def box(self, x, y, w, h, head, lines=(), colour=SDK, dash=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{CARD}" stroke="{colour}" stroke-width="1.6"{" stroke-dasharray=\"6 5\"" if dash else ""}/>')
        n = len(lines)
        top = y + (h - (18 + 18 * n)) / 2 + 14
        self.text(x + w / 2, top, head, 15, INK, True, True, w - 12)
        for i, l in enumerate(lines):
            self.text(x + w / 2, top + 20 + 18 * i, l, 12.5, DIM, False, True, w - 12)

    def frame(self, x, y, w, h, label, colour, dash=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{colour}" stroke-width="1.4" opacity=".75"{" stroke-dasharray=\"7 6\"" if dash else ""}/>')
        self.text(x + 14, y + 22, label, 13, colour, True, room=w - 20)

    def arrow(self, *points, colour=DIM, dash=False):
        d = 'M' + ' L'.join(f'{x} {y}' for x, y in points)
        self.o.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="1.8" marker-end="url(#a)"{" stroke-dasharray=\"5 5\"" if dash else ""}/>')

    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.title)}" '
                f'font-family="Arial, Helvetica, sans-serif"><title>{escape(self.title)}</title><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{DIM}"/></marker></defs><rect width="{self.w}" height="{self.h}" rx="16" fill="{BG}"/>')
        (OUT / name).write_text(head + '\n' + '\n'.join(self.o) + '\n</svg>\n', encoding='utf-8', newline='\n')


def overview():
    s = Svg(1000, 520, 'How the SDK fits together', 'Everything inside the blue frame is in this repository. The orange part is the separate character engine, needed for building.')
    s.box(30, 96, 200, 74, 'You', ['a model, voices, an idea'], WARN)
    s.box(30, 206, 200, 92, 'AI coding agent', ['reads CLAUDE.md or', 'AGENTS.md in this folder'], WARN)
    s.arrow((130, 170), (130, 206))
    s.frame(262, 88, 480, 330, 'CTRNF AI Modding SDK', SDK)
    s.box(282, 126, 210, 80, '39 skills, 3 workflows', ['steps, checks, recovery'])
    s.box(512, 126, 210, 80, 'Knowledge base', ['claims, findings, lessons'])
    s.box(282, 226, 210, 80, 'Tools', ['ctr.py, sm.py, Blender scripts'])
    s.box(512, 226, 210, 80, 'ctrsdk library', ['archives, models, clips, audio'])
    s.box(282, 326, 440, 74, 'One mod zip', ['validated, conflict check, named backup, restore'])
    s.arrow((230, 236), (282, 166)); s.arrow((492, 166), (512, 166)); s.arrow((387, 206), (387, 226)); s.arrow((492, 266), (512, 266)); s.arrow((502, 306), (502, 326))
    s.box(774, 126, 196, 180, 'ctrchar (Rust)', ['separate engine project', 'deep inspection, exact', 'clip encoder, atlas,', 'previews, ctr-sim', 'needed to build'], ENG, True)
    s.arrow((774, 250), (722, 250), colour=ENG, dash=True)
    s.box(282, 440, 440, 58, 'Your own copy of the game, v1.21', ['only written by ctr.py install and restore'], GAME)
    s.arrow((502, 400), (502, 440))
    s.save('overview.svg')


def workflow():
    s = Svg(1000, 400, 'From an idea to a character in the game', 'The default method: your body and your motion, carried by the bones of an existing driver. Every step has a pass mark in workflows/own_character.md.')
    steps = [('1  Slot', 'compare 68 drivers'), ('2  Design', 'picture for the user'), ('3  Parts', 'pick carrier bones'), ('4  Models', '5 detail levels'), ('5  Look', 'maps, materials, glow'),
             ('10  Watch', 'select, race, podium'), ('9  Install', 'backup, conflict check'), ('8  Offline gate', '9 checks and renders'), ('7  Sound, names', 'voices, icons, text'), ('6  Motion', 'clips at native size')]
    for i, (a, b) in enumerate(steps):
        x, y = 30 + (i % 5) * 190, 100 + (i // 5) * 140
        s.box(x, y, 170, 80, a, [b], WARN if a.startswith('10') else SDK)
        if i < 4: s.arrow((x + 170, y + 40), (x + 190, y + 40))
        if i in (6, 7, 8, 9): s.arrow((x, y + 40), (x - 20, y + 40))
    s.arrow((875, 180), (875, 240))
    s.arrow((115, 320), (115, 352), (685, 352), (685, 320), dash=True)
    s.text(400, 378, 'something looks wrong: fix the cause in its own step, then build again', 13, DIM, mid=True, room=500)
    s.save('character_workflow.svg')


def loading():
    s = Svg(1000, 500, 'How the game loads one racer', 'Read in the executable and measured in the files. Not a recording of the running game.')
    s.box(30, 100, 180, 76, 'Roster row', ['driver key and skin'], GAME)
    s.box(250, 92, 220, 92, 'Archive search', ['added paks, then update2,', 'then update, then nested paks'], GAME)
    s.arrow((210, 138), (250, 138))
    y = 216
    for x, a, b in ((30, 'Driver package', ['skeleton, clips, graph,', 'data, own voice bank']), (270, 'Skin package', ['models: LOD1-4 in a race,', 'LOD0 in cutscenes']), (510, 'Material packages', ['materials, textures,', 'pictures of the skin']), (750, 'Audio package', ['voice samples, one', 'group per language'])):
        s.box(x, y, 220, 92, a, b, GAME)
        s.arrow((360, 184), (360, 200), (x + 110, 200), (x + 110, y))
    s.frame(30, 336, 940, 92, 'heroData pool of this racer: 26 MiB for all four together', SDK)
    for x in (140, 380, 620, 860): s.arrow((x, 308), (x, 336))
    s.text(48, 386, 'Full pool: the file fails to load, no other pool is tried. The old packages of a slot are released before the new ones load.', 13, DIM)
    s.text(48, 408, 'Textures, materials and effects are shared by path between racers: with two versions of one path, the first loaded wins.', 13, DIM)
    s.text(30, 462, 'What it means for a mod: replace every copy of a file, stay inside the free memory of the heaviest skin,', 13.5, INK)
    s.text(30, 482, 'and never list one path twice in a dependency list (the whole driver then stays invisible).', 13.5, INK)
    s.save('resource_loading.svg')


def sim():
    s = Svg(1000, 520, 'ctr-sim: one frame of the simulated world', 'Order as read in the engine. Runs on made-up assets only; it takes no character and draws no picture.')
    a = [('Kart values', ['speed, steering, ground']), ('Driver graph', ['states, cross-fades, layers']), ('Bones', ['clip decoding, composition']), ('Attachment', ['driver on the kart']), ('Hide box', ['worked out from the bones'])]
    b = [('Memory', ['load, share, release']), ('Outfit change', ['files come and go']), ('Materials, order', ['moving textures, sorting']), ('Effects, half 2', ['particles on final bones']), ('Effects, half 1; events', ['start effects and sounds'])]
    for i, (h, l) in enumerate(a):
        s.box(30 + i * 190, 112, 170, 84, h, l, ENG)
        if i < 4: s.arrow((200 + i * 190, 154), (220 + i * 190, 154))
    for i, (h, l) in enumerate(b):
        s.box(30 + i * 190, 256, 170, 84, h, l, ENG)
        if i < 4: s.arrow((220 + i * 190, 298), (200 + i * 190, 298))
    s.arrow((875, 196), (875, 256))
    s.frame(20, 82, 960, 126, '', SDK)
    s.text(500, 230, 'Blue frame: the joined result equals the game\'s own functions run one after another (450 frames, made-up assets)', 13, SDK, mid=True, room=960)
    s.text(30, 384, 'Compared one by one with the game\'s functions, not in the joined run: graph rules, events, particles, sounds, memory.', 13.5, INK)
    s.text(30, 410, 'Assumed, and written into every output: bolt speed from the frame before; a stopped clip resets its events; when an event\'s effect', 13, DIM)
    s.text(30, 429, 'first moves; the picture test of the hide box; sound distance; one memory pool for kart and driver; one material clock.', 13, DIM)
    s.text(30, 466, 'Use it to ask "what else changes when I change this?" It is not a preview of a mod and no proof of what the game shows.', 13.5, WARN)
    s.save('ctr_sim.svg')


def audio():
    s = Svg(1000, 470, 'From a game event to a voice line', 'Every step can silence the line. Steps read in the executable; group limit and ducking also compared by running the game\'s own functions.')
    row = [('Game event', ['hit, boost, overtake'], GAME), ('Voice script', ['condition, event name'], GAME), ('Voice bank', ['slots, volume, pitch,', 'cooldown, chance'], SDK), ('Pick a slot', ['random, never the', 'same twice in a row'], GAME)]
    for i, (h, l, c) in enumerate(row):
        s.box(30 + i * 240, 100, 200, 92, h, l, c)
        if i < 3: s.arrow((230 + i * 240, 146), (270 + i * 240, 146))
    row = [('Output', ['two compressors'], GAME), ('Mixer bus', ['reverb or echo, pitch;', 'baby drivers play high'], GAME), ('Group limit', ['player lines: 1 at a time,', 'a newcomer is dropped'], '#ef476f'), ('Sample', ['your recording,', 'one per language'], SDK)]
    for i, (h, l, c) in enumerate(row):
        s.box(30 + i * 240, 252, 200, 92, h, l, c)
        if i < 3: s.arrow((270 + i * 240, 298), (230 + i * 240, 298))
    s.arrow((850, 192), (850, 252))
    s.text(30, 388, 'Blue: what a mod changes. The mixer is shared by the whole game and stays as it is.', 13.5, SDK)
    s.text(30, 412, 'The cooldown runs even when the line is dropped, so one long line can silence the next three. Keep lines about as long as native ones.', 13.5, INK)
    s.text(30, 436, 'Win and Lose lines push music and effects down while they sound (to about two thirds at native loudness).', 13.5, DIM)
    s.save('audio_flow.svg')


def style():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'figure.facecolor': BG, 'axes.facecolor': CARD, 'savefig.facecolor': BG, 'text.color': INK, 'axes.labelcolor': INK, 'axes.edgecolor': LINE, 'xtick.color': DIM, 'ytick.color': DIM,
                         'grid.color': LINE, 'grid.alpha': .5, 'font.family': 'Arial', 'font.size': 11, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'legend.facecolor': CARD, 'legend.edgecolor': LINE})
    return plt


def save(plt, fig, name):
    from PIL import Image
    import io
    b = io.BytesIO(); fig.savefig(b, dpi=130, format='png'); plt.close(fig)
    Image.open(b).convert('RGB').quantize(128).save(OUT / name, optimize=True)


def evidence(plt):
    from collections import Counter
    n = Counter(r['level'] for r in json.loads((ROOT / 'knowledge/registry/engine_findings.json').read_text(encoding='utf-8'))['findings'])
    rows = [('game', 'seen in the running game', GAME), ('exec', "game's own function run beside our copy", SDK), ('code', 'read in the executable or a shader', '#4895ef'), ('file', 'measured in files or by a test', WARN), ('exp', 'built, result unknown', ENG), ('assume', 'open question or inference', '#ef476f')]
    fig, ax = plt.subplots(figsize=(8.6, 3.5))
    for i, (k, t, c) in enumerate(rows):
        ax.barh(i, n[k], color=c, height=.62); ax.text(n[k] + 3, i, f'{n[k]}   {t}', va='center', fontsize=10.5)
    ax.set_yticks(range(6), [f'[{r[0]}]' for r in rows]); ax.invert_yaxis(); ax.set_xlim(0, 360); ax.set_xticks([]); ax.spines[:].set_visible(False)
    ax.set_title(f'{sum(n.values())} engine findings by kind of proof'); fig.tight_layout(); save(plt, fig, 'evidence.png')


def atlas(plt):
    D = json.loads((ROOT / 'knowledge/registry/character_atlas.json').read_text(encoding='utf-8'))['drivers']
    rows = [(d['name'] or k, d['height'], d['rig_bones'], d['free_hero_data'] / 2**20) for k, d in D.items() if d.get('height') and d.get('rig_bones') and d.get('free_hero_data')]
    h, b, f = (np.array([r[i] for r in rows], float) for i in (1, 2, 3))
    fig, ax = plt.subplots(figsize=(9, 5))
    p = ax.scatter(h, b, c=f, cmap='viridis', s=52, edgecolor=BG); fig.colorbar(p, label='free memory on the heaviest skin (MiB)')
    near = []
    for i in sorted({*np.argsort(h)[[0, 1, -2, -1]], *np.argsort(b)[[0, -2, -1]], *np.argsort(f)[[0, -1]]}):
        if any(abs(h[i] - h[j]) < 12 and abs(b[i] - b[j]) < 6 for j in near): continue  # two labels on one spot
        near.append(i)
        ax.annotate(rows[i][0], (h[i], b[i]), xytext=(6, 5), textcoords='offset points', fontsize=9.5)
    ax.set(xlabel='height in the bind pose (model units)', ylabel='bones in the animation rig', title=f'Character Atlas: {len(rows)} drivers as possible slots'); ax.grid(True); ax.margins(x=.1, y=.08)
    fig.tight_layout(); save(plt, fig, 'atlas_slots.png')


def curves(plt):
    from ctrsdk.skinmaker import packkit
    x = np.arange(256); g = lambda l: packkit.screen(np.repeat(x[None, :, None], 3, 2).astype(np.uint8), light=l)[0, :, 0]
    fig, (a, c) = plt.subplots(1, 2, figsize=(10.5, 4.1), gridspec_kw={'width_ratios': [1, 1.15]})
    for l, k in ((3, '#4895ef'), (7.65, SDK), (14, WARN)): a.plot(x, g(l), color=k, lw=2.2, label=f'light {l}')
    a.plot(x, x, color=DIM, ls=':', lw=1, label='unchanged'); a.set(xlabel='value in the colour map', ylabel='value on the screen', title="The shader's tone curve"); a.legend(fontsize=9); a.grid(True)
    base = np.array([[210, 60, 50], [230, 160, 40], [60, 150, 80], [50, 90, 200], [225, 185, 160], [60, 60, 66]], np.uint8)[None]
    rows = [('what the artist painted', base), ('painted colours used as they are', packkit.screen(base)), ('through to_srgb8(light=7.65)', packkit.screen(packkit.to_srgb8(base, light=7.65)))]
    for i, (t, r) in enumerate(rows):
        c.imshow(r, extent=(0, 6, 2 - i + .06, 2 - i + .74), aspect='auto'); c.text(0, 2 - i + .8, t, fontsize=10.5)
    c.set(xlim=(0, 6), ylim=(0, 3.02), title='Why colour maps are converted'); c.axis('off')
    fig.tight_layout(); save(plt, fig, 'material_tone_curve.png')


def scale(plt):
    from ctrsdk import hkmath
    names = ['Root', 'Pelvis', 'Spine', 'Chest', 'Neck', 'Head', 'ArmL', 'HandL', 'ArmR', 'HandR', 'LegL', 'FootL', 'LegR', 'FootR']
    par = [-1, 0, 1, 2, 3, 4, 3, 6, 3, 8, 1, 10, 1, 12]
    off = np.array([[0, 0], [0, 58], [0, 14], [0, 18], [0, 16], [0, 14], [17, 8], [30, -22], [-17, 8], [-30, -22], [9, -6], [2, -50], [-9, -6], [-2, -50]], float)
    k = .65

    def pose(join):
        W = []
        for i, p in enumerate(par):
            m = np.eye(4); m[[0, 2], 3] = off[i] * (k if i else 1); m[:3, :3] *= k if i == 0 else 1
            W.append(m if p < 0 else join(W[p], m))
        return np.array([w[[0, 2], 3] for w in W])
    fig, ax = plt.subplots(1, 2, figsize=(9.4, 4.6), sharey=True, sharex=True)
    good = pose(hkmath.compose)
    for a, q, t, c in ((ax[0], pose(lambda p, l: p @ l), 'before 1.11.0: matrix product', '#ef476f'), (ax[1], good, "since 1.11.0: the engine's rule", SDK)):
        for i, p in enumerate(par):
            if p >= 0:
                a.plot(*good[[p, i]].T, color=DIM, lw=1.4, ls=':'); a.plot(*q[[p, i]].T, color=c, lw=3.4, solid_capstyle='round')
        a.scatter(*q.T, color=INK, s=22, zorder=3); a.set_title(t, fontsize=12); a.set_aspect('equal'); a.set_axis_off()
    fig.suptitle('One clip, root scale 0.65: what the preview showed and what the engine does', x=.02, ha='left', fontweight='bold')
    fig.text(.02, .03, "Made-up skeleton, computed with ctrsdk/hkmath.py. Native clips store limb offsets already scaled, so a plain product shrinks them twice.", color=DIM, fontsize=9.5)
    fig.subplots_adjust(left=.02, right=.98, top=.84, bottom=.1); save(plt, fig, 'bone_scale_before_after.png')


def moving():
    """Moving textures of a material on a picture made here: scroll, spin, pulse, colour."""
    from PIL import Image, ImageDraw
    n, N = 150, 30
    y, x = np.mgrid[0:n, 0:n] / n
    font = ImageFont.truetype('arialbd.ttf', 14)
    tile = lambda u, v: (.5 + .5 * np.sin(2 * np.pi * (3 * u + .35 * np.sin(2 * np.pi * v)))) ** 4 + .55 * ((np.abs((v * 4) % 1 - .5) < .05))
    frames = []
    for i in range(N):
        t = i / N; S = Image.new('RGB', (4 * n + 50, n + 44), BG); d = ImageDraw.Draw(S)
        a = 2 * np.pi * t; cx, cy = x - .5, y - .5
        lit = .5 + .5 * np.sin(2 * np.pi * t)
        for j, (name, m, col) in enumerate((('scroll', tile(x + t, y), (76, 201, 240)), ('spin', tile(cx * np.cos(a) - cy * np.sin(a), cx * np.sin(a) + cy * np.cos(a)), (248, 150, 30)), ('pulse', tile(x, y) * (.25 + .75 * lit), (144, 190, 109)),
                                             ('color', tile(x, y), tuple(int(p * lit + q * (1 - lit)) for p, q in zip((179, 136, 255), (239, 71, 111)))))):
            im = np.clip(m, 0, 1)[..., None] * np.array(col) + 22
            S.paste(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), (10 + j * (n + 10), 34)); d.text((12 + j * (n + 10), 10), name, fill=INK, font=font)
        frames.append(S)
    frames[0].save(OUT / 'animated_materials.webp', save_all=True, append_images=frames[1:], duration=66, loop=0, quality=60, method=6)


def simulated(plt, folder):
    """Pictures from the engine project's output on made-up assets."""
    F = json.loads((folder / 'sim.json').read_text())['frames']
    t = np.array([f['real'] for f in F]); d = [next(a for a in f['actors'] if a['name'] == 'driver') for f in F]
    fig, ax = plt.subplots(4, 1, figsize=(10.5, 7.2), sharex=True, gridspec_kw={'height_ratios': [2.1, 1, 1, 1]})
    for clip, c in (('idle', DIM), ('drive', SDK), ('fall', '#ef476f'), ('land', ENG), ('turn', WARN), ('cheer', GAME)):
        w = [max((p['weight'] for p in a['playing'] if p['clip'] == clip), default=0) for a in d]; ax[0].plot(t, w, color=c, lw=2, label=clip)
    ax[0].legend(ncol=6, fontsize=9, loc='upper center', bbox_to_anchor=(.5, 1.02)); ax[0].set(ylim=(-.05, 1.35), yticks=(0, .5, 1), title='ctr-sim: eight seconds of a made-up kart and driver', ylabel='clip weight')
    files = ['sparks', 'comet', 'dust']
    for i, n in enumerate(files): ax[1].fill_between(t, i, [i + .8 * any(e['file'] == n for e in f['effects']) for f in F], step='mid', color=(SDK, GAME, ENG)[i])
    ax[1].set_yticks([.4, 1.4, 2.4], files); ax[1].set_ylabel('effects')
    groups = ['Kart', 'Voices']
    for i, n in enumerate(groups): ax[2].fill_between(t, i, [i + .8 * any(v['group'] == n for v in f['sounds']['voices']) for f in F], step='mid', color=(WARN, '#ef476f')[i])
    ax[2].set_yticks([.4, 1.4], groups); ax[2].set_ylabel('sounds')
    ax[3].plot(t, [f['memory']['used'] / 1024 for f in F], color=SDK, lw=2); ax[3].set(ylabel='pool (KiB)', xlabel='seconds')
    for a in ax:
        a.grid(True, axis='x')
        for x, n in ((2.5, 'outfit change'), (7, 'pause')):
            a.axvline(x, color=INK, lw=.8, ls=':')
            if a is ax[3]: a.annotate(n, (x, a.get_ylim()[0]), xytext=(4, 5), textcoords='offset points', fontsize=9, color=DIM)
    fig.align_ylabels(); fig.tight_layout(); save(plt, fig, 'ctr_sim_timeline.png')

    B = json.loads((folder / 'bones.json').read_text()); fig = plt.figure(figsize=(10.5, 3.3))
    for j, (i, n) in enumerate(((30, 'idle, 0.5 s'), (110, 'drive, 1.8 s'), (178, 'steer, 3.0 s'), (210, 'cheer, 3.5 s'), (345, 'land, 5.75 s'))):
        a = fig.add_subplot(1, 5, j + 1, projection='3d', facecolor=BG); P = np.array(B['frames'][i])
        for q, p in enumerate(B['parents']):
            if p >= 0: a.plot(*P[[p, q]].T, color=SDK, lw=3.4, solid_capstyle='round')
        a.scatter(*P.T, color=INK, s=16); a.set(xlim=(-.35, .35), ylim=(-.35, .35), zlim=(0, .75)); a.set_box_aspect((1, 1, 1.05), zoom=1.45); a.view_init(12, 35); a.set_axis_off(); a.set_title(n, fontsize=11, loc='center')
    fig.suptitle('Six made-up bones after graph, cross-fades and layers', x=.02, ha='left', fontweight='bold'); fig.subplots_adjust(left=0, right=1, top=.82, bottom=0, wspace=0); save(plt, fig, 'ctr_sim_skeleton.png')
    from PIL import Image
    P = json.loads((folder / 'particles.json').read_text()); frames = []
    import io
    for f in P[60:180:3]:
        fig, a = plt.subplots(figsize=(4.4, 3.2)); age = np.array([p[0] for p in f]); q = np.array([p[1] for p in f])
        a.scatter(q[:, 0], q[:, 2] + .25 * q[:, 1], s=46 * (1 - .6 * age), c=age, cmap='plasma_r', vmin=0, vmax=1.05, lw=0); a.set(xlim=(-95, 95), ylim=(-25, 75)); a.set_axis_off(); fig.subplots_adjust(0, 0, 1, 1)
        b = io.BytesIO(); fig.savefig(b, dpi=90); plt.close(fig); frames.append(Image.open(b).convert('RGB'))
    frames[0].save(OUT / 'particles.webp', save_all=True, append_images=frames[1:], duration=50, loop=0, quality=60, method=6)


def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--sim', type=Path); a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    for f in (overview, workflow, loading, sim, audio): f()
    plt = style()
    for f in (evidence, atlas, curves, scale): f(plt)
    moving()
    if a.sim: simulated(plt, a.sim)


if __name__ == '__main__':
    main()
