"""the thin dark sheet between the two pictures (casts the shadow, closes the side; black for every outfit, only the film shows pictures), in every LOD file -> out/lod/*.igz; the one menu picture -> out/still_*.png"""
from motion import *
from PIL import Image
from ctrsdk.skinmaker import drawpack
from bank import ff, FILM
STILL = dict.fromkeys(("default", "alt_01", "alt_02", "alt_03", "p1"), 5); HOST = dict(default='FAY_Body', p1='Body'); HALF = .5
def path(kind, i): rx = f'driverfay_lod{i}_stripped' if kind == 'default' else f'skin_fay_p1_lod{i}_stripped'; return NAT / sorted({r[2] for r in json.load(open(NAT / 'files.json')) if rx in r[0].lower()})[0]
def slab():
    """in the picture's axes; both big faces show the still the right way round, u right and v down as in a picture file"""
    x, y, h = WIDE / 2 - .15, HIGH / 2 - .15, HALF; P, N, U, T = [], [], [], []
    def quad(o, a, b, uv): n = np.cross(a, b); n = n / np.linalg.norm(n); i = len(P); [(P.append(np.array(o) + s * np.array(a) + t * np.array(b)), N.append(n), U.append(w)) for (s, t), w in zip(((0, 0), (1, 0), (1, 1), (0, 1)), uv)]; T.extend([[i, i + 1, i + 2], [i, i + 2, i + 3]])
    full, edge = ((0, 1), (1, 1), (1, 0), (0, 0)), ((.002, .002),) * 4
    quad((-x, -y, h), (2 * x, 0, 0), (0, 2 * y, 0), full); quad((x, -y, -h), (-2 * x, 0, 0), (0, 2 * y, 0), full); quad((x, -y, h), (0, 0, -2 * h), (0, 2 * y, 0), edge); quad((-x, -y, -h), (0, 0, 2 * h), (0, 2 * y, 0), edge); quad((-x, y, h), (2 * x, 0, 0), (0, 0, -2 * h), edge); quad((-x, -y, -h), (2 * x, 0, 0), (0, 0, 2 * h), edge)
    return np.array(P, float), np.array(N, float), np.array(U, float), np.array(T)
if __name__ == '__main__':
    for o, k in STILL.items(): ff('-ss', str(.75 + k * 2780 / 64 / 30), '-i', FILM, '-vframes', '1', '-vf', 'crop=1440:1080:240:0,scale=512:384,format=gray', str(OUT / f'still_{o}.png'))
    P, N, U, T = slab(); B = NB[CARRY]; P = P @ B[:3, :3].T + B[:3, 3]; N = N @ B[:3, :3].T; (OUT / 'lod').mkdir(exist_ok=True); assert abs(np.linalg.det(B[:3, :3]) - 1) < 1e-3
    for o in HOST:
        ref = Model(path(o, 0).read_bytes())
        for i in range(5):
            tpl = path(o, i).read_bytes(); out, rep = drawpack.build_lod_islands(tpl, dict(P=P, N=N, UV=U, T=T, W=[{CARRY: 1.}] * len(P), M=np.zeros(len(T), int), G=np.zeros(len(T), int)), [HOST[o]], ref.bones, packkit.PROTECT, relax=True, stats={}); assert rep['fusiones'] == 0
            q = Model(out); d = [d for d in q.draws if len(d['triangles'])]; got = np.vstack([d_['positions'] for d_ in d]); assert sum(len(d_['triangles']) for d_ in d) == 12 and all(np.abs(P - p).sum(1).min() < .1 for p in got) and all(s == {CARRY: 255} for d_ in d for s in d_['skin']), (o, i); (OUT / f'lod/{o}_{i}.igz').write_bytes(bytes(out)); print(o, i, len(tpl), '->', len(out), [x['material'] for x in d])
