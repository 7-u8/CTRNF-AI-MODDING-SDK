"""Every clip of the screen on Hasty's skeleton -> out/BAD.hka. One bone carries the picture; its axes are x to the viewer's right, y up, z to the
viewer behind the kart, its place the middle of the picture. Bone rule of the engine (p8.m.scale.1): a child's offset is turned but NOT scaled by its parent."""
import os
import sys, time, json
sys.path.insert(0, os.environ['SLOT_BASE'])
from base import *
from ctrsdk.native.gamepreview import _trs
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
OUT = Path(__file__).parent / 'out'; FPS = 30; TAU = 2 * np.pi; CARRY = 'Bone_Spine2'; NEXT = 'Bone_Spine3'; WIDE, HIGH = 92., 69.
SCREEN = np.array([[0, 0, -1.], [-1, 0, 0], [0, 1, 0]])                            # columns = the picture's axes in the kart (x ahead, y left, z up)
SEAT, FLOOR = np.array([3., 0, 24.]), np.array([0., 0, 14.])                      # middle of the lower edge: on the seat, on the podium
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
class Act:
    """controls of one clip. px py pz place; pitch + top leans back, yaw + to its left, roll + top to its right (degrees), all about the lower edge; spin: turns about its own upright middle line, flip: head over heels about its middle (degrees)"""
    def __init__(s, N, stand, loop): s.N, s.T, s.stand, s.loop, s.f, s.c = N, max(N - 1, 1), stand, loop, np.arange(N, dtype=float), {}
    def __call__(s, k): return np.broadcast_to(np.asarray(s.c.get(k, 0.), float), s.N) + 0.
    def add(s, **k): [s.c.__setitem__(a, s(a) + v) for a, v in k.items()]; return s
    def k(s, *p): x, y = np.array(p, float).T; return PchipInterpolator(x, y)(np.clip(s.f, x[0], x[-1]))
    def pulse(s, a, b, c, d): return sm(s.f, a, b) * (1 - sm(s.f, c, d))
    def w(s, hz, ph=0.): n = max(1, round(hz * s.T / FPS)) if s.loop else hz * s.T / FPS; return np.sin(TAU * n * (s.f if s.loop else s.f - s.T) / s.T + ph)
def solve(a):
    """-> place of the middle and turn of the picture, per frame"""
    R = lambda ax, deg: Rot.from_rotvec(np.radians(np.broadcast_to(deg, (a.N,)))[:, None] * np.asarray(ax, float)); up = R((0, 0, 1), a('yaw')) * R((0, 1, 0), -a('pitch')) * R((1, 0, 0), a('roll'))
    p = (FLOOR if a.stand else SEAT) + np.stack([a('px'), a('py'), a('pz')], -1) + up.apply([0, 0, HIGH / 2]); return p, (up * R((0, 0, 1), a('spin')) * R((0, 1, 0), -a('flip')) * Rot.from_matrix(SCREEN))
# ================================================================= the clips
B = 138 / 60 / 2                                                                    # half the beat of the song: the picture nods with it
def alive(a, q=1.): return a.add(pitch=2.2 * q * a.w(B), roll=2.4 * q * a.w(B / 2, .6), pz=.9 * q * np.abs(a.w(B / 2)))
def hop(a, t, n=20, h=10, **k): x = np.clip((a.f - t) / n, 0, 1); u = 4 * x * (1 - x); return a.add(pz=h * u, pitch=-5 * a.pulse(t - 6, t - 1, t, t + 5) - 6 * a.pulse(t + n - 3, t + n + 1, t + n + 2, t + n + 10), **{i: v * u for i, v in k.items()})
def idle(a): alive(a); u = a.pulse(20, 38, 60, 78) - a.pulse(100, 118, 140, 160); a.add(yaw=11 * u, roll=-5 * u)
def idle_02(a): alive(a, .7); u = a.pulse(16, 34, 150, 180); a.add(roll=11 * u * a.w(B / 2), py=3.5 * u * a.w(B / 2), pitch=3 * u)
def idle_03(a): alive(a, .7); hop(a, 40, 18, 12); hop(a, 62, 22, 17); a.add(spin=360 * sm(a.f, 63, 83)); hop(a, 130, 16, 8, roll=12)
def drive(a, u=1.): return a.add(pitch=5 * u + 1.2 * u * a.w(2.2), roll=1.3 * u * a.w(1.6, 1), pz=.4 * u * a.w(3.7))
def accel_loop(a): drive(a)
def accel_loop_02(a): drive(a); u = a.pulse(14, 30, 42, 54) - a.pulse(54, 68, 78, 92); a.add(roll=9 * u, yaw=6 * u)
def accel_loop_03(a): drive(a)
def accel_in(a): drive(a, sm(a.f, 0, a.T))
def start_accel_loop(a): a.add(pitch=7 + 1.2 * a.w(4), roll=1.5 * a.w(4, 1), px=-1.5)
def break_loop(a): a.add(pitch=-11 + .8 * a.w(4), px=2, roll=.8 * a.w(4, 1))
def boost(a, u): return a.add(pitch=15 * u + 1.4 * u * a.w(3.5), px=-3 * u + .8 * u * a.w(4.6), roll=1.8 * u * a.w(3.5, 1))
def boost_in(a): boost(a, sm(a.f, 0, a.T)); a.add(pitch=9 * a.pulse(0, 3, 3, 8))
def boost_loop(a): boost(a, 1.)
def boost_pad_in(a): boost(a, sm(a.f, 0, a.T * .9)); a.add(pitch=9 * a.pulse(0, 4, 4, 12))
def boost_pad_loop(a): boost(a, 1.); a.add(roll=6 * a.w(.7))
def boost_pad_out(a): boost(a, 1 - sm(a.f, 0, a.T))
def reverse(a, u): return a.add(yaw=22 * u, roll=-6 * u, pitch=4 * u)
def reverse_in(a): reverse(a, sm(a.f, 0, a.T))
def reverse_loop(a): alive(a, .6); reverse(a, 1.)
def air(a, u): return a.add(pz=7 * u + 1. * u * a.w(1.), pitch=8 * u + 3 * u * a.w(.9), roll=5 * u * a.w(.7, 1))
def jump_in(a): air(a, sm(a.f, 0, a.T))
def jump_loop(a): air(a, 1.)
def jump_out(a): air(a, 1 - sm(a.f, 0, a.T))
def fall(a): air(a, 1.); a.add(roll=8 * a.w(1.2), pitch=-15 + 3 * a.w(1.2, 1))
def hop_in(a): u = a.k((0, 0), (6, 1), (14, 1), (26, 0), (61, 0)); air(a, .8 * u); a.add(pitch=-6 * a.pulse(20, 27, 28, 44))
def hop_loop(a): air(a, .8)
def hop_out(a): air(a, .8 * (1 - sm(a.f, 0, 9))); a.add(pitch=-6 * a.pulse(5, 9, 9, 15))
def land(a): a.add(pz=-3 * a.pulse(0, 4, 4, 13), pitch=-11 * a.pulse(0, 4, 5, 13))
def collision_f(a): a.add(px=5 * a.pulse(0, 4, 5, 16), pitch=-19 * a.pulse(0, 4, 5, 15) + 6 * a.pulse(8, 13, 14, 17))
def explosion(a): u = a.pulse(0, 8, 40, 66); a.add(pz=34 * a.k((0, 0), (12, 1), (24, .9), (42, 0), (87, 0)), flip=360 * sm(a.f, 3, 42), roll=16 * u * np.sin(a.f * .30), yaw=12 * u * np.sin(a.f * .23)); a.add(pitch=-9 * a.pulse(40, 45, 46, 58) + 5 * a.pulse(52, 60, 62, 76))
def spin(a, s): a.add(spin=720 * s * sm(a.f, 0, a.T - 5), pz=8 * a.pulse(2, 12, a.T - 22, a.T - 8), roll=8 * s * a.pulse(0, 8, a.T - 16, a.T) * np.cos(a.f * .4))
def spinout_left(a): spin(a, 1)
def spinout_right(a): spin(a, -1)
def shakeoff(a): u = a.pulse(0, 5, 13, 20); a.add(roll=13 * u * np.sin(a.f * 1.05), yaw=9 * u * np.sin(a.f * 1.05 + 1))
def tnt_shakeoff(a): a.add(roll=9 * a.w(3.3), yaw=7 * a.w(3.3, 1), pitch=-3)
def finish_win_01(a): alive(a, .6); hop(a, 14, 18, 14); hop(a, 38, 22, 20); a.add(spin=-360 * sm(a.f, 39, 59)); hop(a, 68, 14, 8)
def finish_lose_01(a): u = a.k((0, 0), (14, .25), (44, -1.1), (56, -.9), (70, -1), (110, -1)); a.add(pitch=24 * u, roll=9 * -u, pz=3 * u)
def vlap45_win_01(a): alive(a, .6); hop(a, 12, 24, 20); a.add(spin=360 * sm(a.f, 13, 35)); a.add(roll=12 * a.pulse(46, 54, 60, 68) - 12 * a.pulse(60, 68, 74, 84))
def victory(a):
    alive(a); hop(a, 20, 22, 34, roll=6); a.add(spin=360 * sm(a.f, 21, 41)); u = a.pulse(56, 70, 128, 150); a.add(pz=16 * u, roll=11 * u * a.w(B / 2)); hop(a, 160, 24, 42); a.add(flip=-360 * sm(a.f, 162, 182))
    if a.T > 225: hop(a, 200, 20, 20, roll=-9)
def podium_lose(a): u = a.k((0, 0), (12, -.07), (34, 1.02), (39, .94), (45, 1), (155, 1)); alive(a, .4 * (1 - sm(a.f, 0, 30))); a.add(pitch=62 * u, px=10 * u, pz=4 * u); a.add(pitch=2 * a.pulse(84, 98, 102, 122) * np.sin(a.f * .4))
def turn_partial(a, rev=False):
    x = np.clip((a.f - 90) / 90, -1, 1); y = np.sign(x) * np.abs(x) ** .85; (reverse(a, 1.) if rev else a.add(pitch=5)); a.add(yaw=(13 if not rev else 9) * y, roll=(-14 if not rev else -7) * y)
def reverse_turn_partial(a): turn_partial(a, True)
KEYS = list(A.names); short = lambda k: k.replace('race_driver_', '').replace('race_', '')
def control(k):
    s = short(k); a = Act(A.anim(k)['nframes'], STAND(k), '_loop' in s or s in ('idle', 'idle_02', 'idle_03', 'fall')); (victory if 'victory' in s else globals()[s])(a)
    if a.loop:
        for n, v in list(a.c.items()):
            if np.ndim(v) and n not in ('spin', 'flip'): a.c[n] = v - (a.f / a.T) * (v[-1] - v[0])
    return a
# ================================================================= bones: p, q, s as the engine composes them
prs = lambda m: (m[:3, 3], Rot.from_matrix(m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)), np.linalg.norm(m[:3, :3], axis=0))
ROOT = {False: prs(RESTL['Bone_Root']), True: prs(REFL['Bone_Root'])}; LREF = {b: prs(REFL[b]) for b in BN}
def engine(L):
    """model places from locals {bone: (p, Rotation, s)}"""
    W = {}
    for i, b in enumerate(BN): p, q, s = L[b]; W[b] = (p, q, s) if PAR[i] < 0 else (W[BN[PAR[i]]][0] + W[BN[PAR[i]]][1].apply(p), W[BN[PAR[i]]][1] * q, W[BN[PAR[i]]][2] * s)
    return W
chain = lambda b: [] if IX[b] < 0 else ([b] + (chain(BN[PAR[IX[b]]]) if PAR[IX[b]] >= 0 else []))
assert BN[PAR[IX[NEXT]]] == CARRY and PAR[IX['Bone_Root']] < 0
def under(stand): return engine(dict(LREF, Bone_Root=ROOT[stand]))[BN[PAR[IX[CARRY]]]]                      # the still bone the carrier hangs on
# what the game hangs on the head (TNT, bubble) sits on the upper edge, upright
def next_local(stand):
    W = engine(dict(LREF, Bone_Root=ROOT[stand])); n, h = W[NEXT], W['Bone_Head']; up = Rot.from_matrix(SCREEN); at = up.apply([0, HIGH / 2 + 3, 0]); return up.inv().apply(n[0] - h[0] + at), up.inv() * n[1], n[2]
NL = {s: next_local(s) for s in (False, True)}
def tracks(k):
    """-> per bone of the clip (metres, quaternion, scale)"""
    a = A.anim(k); N = a['nframes']
    if 'additive' in k: s = lambda b: np.array([[1.] * 3, [.3 if b == 'Bone_Head' and 'tnt' in k else 1.] * 3]); return {b: (np.zeros((2, 3)), np.tile([0, 0, 0, 1.], (2, 1)), s(b)) for b in a['annot']}
    st = STAND(k); p, r = solve(control(k)); U = under(st); o = {}
    for b in a['annot']:
        if b not in IX: continue
        if b == CARRY: t, q, s = U[1].inv().apply(p - U[0]), (U[1].inv() * r).as_quat(), np.tile(1 / U[2], (N, 1))
        else: x = ROOT[st] if b == 'Bone_Root' else NL[st] if b == NEXT else LREF[b]; t, q, s = np.tile(x[0], (N, 1)), np.tile(x[1].as_quat(), (N, 1)), np.tile(x[2], (N, 1))
        q = q.copy(); q[1:] *= np.cumprod(np.where((q[1:] * q[:-1]).sum(1) < 0, -1., 1.))[:, None]; o[b] = (t / 39.3701, q, s)
    assert CARRY in o, k; return o
def played(An, k, f):
    """engine-composed bones of a clip of a file; a layer lies on the loop under it"""
    st = STAND(k); L = dict(LREF, Bone_Root=ROOT[st])
    for c, g_ in (((f"race_driver_{'reverse' if 'reverse' in k else 'accel'}_loop", 0),) if 'partial' in k else ()) + ((k, f),):
        a = An.anim(c); L.update({n: (np.array(s[0]) * 39.3701, Rot.from_quat(s[1]), np.array(s[2])) for n, s in zip(a['annot'], g.hkx.sample(a, g_)) if n in IX})
    return engine(L)
if __name__ == '__main__':
    from ctrsdk.skinmaker import hka_spline
    x = g.hkx.sample(A.anim(KEYS[0]), 0)[1]; m = _trs(*x); print('unit check', np.round(m[:3, 3] / np.array(x[0]), 3)); t = time.time(); C = {k: tracks(k) for k in KEYS}; print('tracks', round(time.time() - t, 1), flush=True)
    new, lv = hka_spline.repack(RAW, C, last=[k for k in KEYS if STAND(k)], first=('race_driver_idle', PART), workers=8, tolerance=True); (OUT / 'BAD.hka').write_bytes(new); print(len(new), len(RAW), {short(k): v for k, v in lv.items()} if len(set(lv.values())) > 1 else set(lv.values()), round(time.time() - t), 's')
    N_ = Anims(new); worst = []
    for k in KEYS:
        if 'additive' in k: continue
        a = control(k); p, r = solve(a); e = []
        for f in range(0, a.N, max(1, a.N // 12)): W = played(N_, k, f)[CARRY]; c = np.array([[x, y, 0] for x in (-46, 46) for y in (-34.5, 34.5)]); e.append(np.linalg.norm(W[1].apply(c * W[2]) + W[0] - r[f].apply(c) - p[f], axis=1).max())
        c = np.stack([r.apply(np.tile(v, (a.N, 1))) + p for v in ([-46, -34.5, 0], [46, -34.5, 0], [-46, 34.5, 0], [46, 34.5, 0])], 1); worst.append((round(max(e), 2), short(k), 'loop gap', round(float(np.abs(c[0] - c[-1]).max()), 2) if a.loop else '-', 'fastest', round(float(np.linalg.norm(np.diff(c, axis=0), axis=2).max()), 1), 'lowest', round(float(c[..., 2].min()), 1)))
    for w in sorted(worst, reverse=True): print(*w)
