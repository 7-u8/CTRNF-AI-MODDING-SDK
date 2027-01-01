"""Marlo, the example character: an original courier made only of code (no game art, no third-party content).

The skeleton is the donor driver's, read from the user's game. Only its joint names, parents and positions are used: the joint ANGLES stay
native (the seat pose), the segment lengths are scaled per region (own proportions, inside the native size), and every part below is built
around the resulting joints. Units: x forward, y left, z up, about 1 cm.
"""
import numpy as np

# length scale of the offset from the parent joint, by region
SCALE = dict(legs=0.94, spine=1.02, arms=1.0, head=1.06, hands=1.05, other=1.0)

MATERIALS = ['Coco', 'Coco_Hair']       # host draws of the donor: body, and the glowing parts
PALETTE = dict(skin=(232, 178, 136), jacket=(232, 106, 32), jacket_dark=(170, 70, 24), trousers=(36, 52, 92), boots=(52, 40, 36),
               glove=(60, 66, 74), hair=(40, 150, 148), white=(238, 238, 232), iris=(46, 92, 200), pupil=(14, 14, 22),
               lip=(170, 74, 72), mouth=(70, 20, 24), brow=(28, 84, 84), scarf=(244, 200, 48), metal=(150, 158, 168), glow=(110, 240, 225))
HAIR = {'Bone_Ponytail': (0.7, 0.42), 'Bone_HairFront': (0.92, 0.2)}   # chain: length factor of the root link, of the others
FINGERS = ('Thumb', 'Index', 'Middle', '02_Pinky')


def region(name, parents, i):
    chain = []
    while i >= 0:
        chain.append(name[i]); i = parents[i]
    if len(chain) == 2:                      # hangs on the root: pelvis and the first spine joint sit at one height, which the legs set
        return 'legs'
    if 'Bone_Head' in chain[1:]:
        return 'head'
    if any(c.endswith('_Hand') for c in chain[1:]):
        return 'hands'
    if any(c.endswith('Clavicle') for c in chain):
        return 'arms'
    if chain[0] == 'Bone_Pelvis' or any(c.endswith('_Thigh') for c in chain):
        return 'legs'
    if any(c.startswith('Bone_Spine') or c == 'Bone_Neck' for c in chain):
        return 'spine'
    return 'other'


def joints(names, parents, native):
    """-> (ours [bones, 3], scale [bones]): each joint at its parent plus the native offset times the region's scale; parents come first."""
    s = np.array([SCALE[region(names, parents, i)] for i in range(len(names))])
    # the donor's hair is far bigger than this head: its two chains get a nearer root and shorter links of our own
    for i, n in enumerate(names):
        for chain, (root, link) in HAIR.items():
            if n.startswith(chain):
                s[i] = root if n == chain else link
    ours = np.array(native, float)
    for i, p in enumerate(parents):
        if p >= 0:
            ours[i] = ours[p] + s[i] * (native[i] - native[p])
    return ours, s


class Mesh:
    def __init__(self):
        self.P, self.T, self.W, self.M, self.C, self.PART = [], [], [], [], [], []

    def add(self, points, tris, weights, material, colour, part):
        base = len(self.P)
        self.P += list(points)
        self.W += weights
        self.C += [colour] * len(points)
        self.PART += [part] * len(points)
        for t in tris:
            self.T.append([base + k for k in t])
            self.M.append(MATERIALS.index(material))

    def arrays(self):
        """drop unused and degenerate geometry, make normals -> dict"""
        P = np.array(self.P, float); T = np.array(self.T, int); M = np.array(self.M, int)
        area = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
        T, M = T[area > 1e-4], M[area > 1e-4]
        used = np.unique(T)
        new = np.full(len(P), -1); new[used] = np.arange(len(used))
        P, T = P[used], new[T]
        N = np.zeros_like(P)
        f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        for c in range(3):
            np.add.at(N, T[:, c], f)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        return dict(P=P, N=N, T=T, M=M, W=[self.W[i] for i in used], C=[self.C[i] for i in used], PART=[self.PART[i] for i in used])


def _mix(a, b, t):
    """weights of a ring between bones a and b"""
    if a == b or t <= 0:
        return {a: 1.0}
    return {b: 1.0} if t >= 1 else {a: 1 - t, b: t}


def tube(mesh, pts, radii, weights, colour, part, material='Coco', n=10, cap=True, flat=1.0):
    """a closed tube along the points; radii per point, weights per point; flat < 1 squeezes the second cross axis"""
    pts = np.array(pts, float); P, W, T = [], [], []
    prev = None
    for k, p in enumerate(pts):
        d = pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]
        d /= np.linalg.norm(d)
        u = prev - d * (prev @ d) if prev is not None else np.cross(d, [1.0, 0, 0] if abs(d[0]) < 0.9 else [0, 1.0, 0])
        u /= np.linalg.norm(u); v = np.cross(d, u); prev = u
        for j in range(n):
            a = 2 * np.pi * j / n
            P.append(p + radii[k] * (np.cos(a) * u + flat * np.sin(a) * v)); W.append(weights[k])
    for k in range(len(pts) - 1):
        for j in range(n):
            a, b, c, d_ = k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j
            T += [[a, b, c], [a, c, d_]]
    if cap:
        for k, flip in ((0, True), (len(pts) - 1, False)):
            m = len(P); P.append(pts[k]); W.append(weights[k])
            for j in range(n):
                a, b = k * n + j, k * n + (j + 1) % n
                T.append([m, b, a] if flip else [m, a, b])
    mesh.add(P, T, W, material, colour, part)


def limb(mesh, bones, at, radii, colour, part, **kw):
    """a tube through joints at[0..], ring weights blended near the joints; bones[i] rules the segment at[i] -> at[i+1]"""
    pts, rr, ww = [], [], []
    for i in range(len(at) - 1):
        for t in (0.0, 0.2, 0.5, 0.8) if i < len(at) - 2 else (0.0, 0.2, 0.5, 0.8, 1.0):
            pts.append(at[i] + t * (at[i + 1] - at[i])); rr.append(radii[i] + t * (radii[i + 1] - radii[i]))
            if t < 0.25 and i:
                ww.append(_mix(bones[i - 1], bones[i], 0.5 + t * 2))
            elif t > 0.75 and i + 1 < len(bones):
                ww.append(_mix(bones[i], bones[i + 1], (t - 0.75) * 2))
            else:
                ww.append({bones[i]: 1.0})
    tube(mesh, pts, rr, ww, colour, part, **kw)


def blob(mesh, centre, radii, weights, colour, part, material='Coco', nu=12, nv=8, keep=None, turn=None):
    """ellipsoid; weights: a dict or a function of the point; keep(point) cuts it open; turn: 3x3 rotation"""
    centre = np.array(centre, float); R = np.eye(3) if turn is None else turn
    P, T = [], []
    for i in range(nv + 1):
        th = np.pi * i / nv
        for j in range(nu):
            ph = 2 * np.pi * j / nu
            P.append(centre + R @ (np.array(radii) * [np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]))
    for i in range(nv):
        for j in range(nu):
            a, b, c, d = i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j
            for t in ([a, d, c], [a, c, b]):
                if keep is None or all(keep(P[k]) for k in t):
                    T.append(t)
    mesh.add(P, T, [weights(p) if callable(weights) else weights for p in P], material, colour, part)


def build(J):
    """J: {bone name: our joint position} -> mesh dict (P N T M W, C colour name per vertex, PART name per vertex)"""
    m = Mesh()
    head = J['Bone_Head']
    # torso and hips
    spine = ['Bone_Pelvis', 'Bone_Spine1', 'Bone_Spine2', 'Bone_Spine3', 'Bone_Spine4', 'Bone_Neck']
    limb(m, spine[:-1], [J[b] for b in spine], [10.5, 9.5, 10.5, 13.0, 12.0, 6.0], 'jacket', 'torso', n=14, flat=1.0)
    blob(m, J['Bone_Pelvis'] + [0, 0, -1], (9.5, 11.5, 8.0), {'Bone_Pelvis': 1.0}, 'trousers', 'hips')
    tube(m, [J['Bone_Spine1'] + [0, 0, -2], J['Bone_Spine1'] + [0, 0, 1.5]], [11.2, 11.2], [{'Bone_Spine1': 1.0}] * 2, 'boots', 'belt', n=14, cap=False)
    # glowing lantern badge and antenna bulb (material Coco_Hair)
    blob(m, J['Bone_Spine3'] + [12.4, 0, 3], (2.0, 4.5, 4.5), {'Bone_Spine3': 1.0}, 'glow', 'badge', material='Coco_Hair')
    for s in 'LR':
        a = [J['Bone_%s_%s' % (s, b)] for b in ('Thigh', 'Calf', 'Foot')]
        limb(m, ['Bone_%s_Thigh' % s, 'Bone_%s_Calf' % s], a, [7.0, 5.2, 3.8], 'trousers', 'leg')
        toe = J['Bone_%s_Toe0' % s]
        limb(m, ['Bone_%s_Foot' % s], [a[2] + [-1, 0, -2], toe + [5, 0, -0.5]], [5.2, 4.4], 'boots', 'boot', flat=0.85)
        tube(m, [a[2] + [0, 0, 8], a[2] + [0, 0, -2]], [5.0, 5.4], [{'Bone_%s_Calf' % s: 1.0}, {'Bone_%s_Foot' % s: 1.0}], 'boots', 'boot')
        # arm
        arm = [J['Bone_%s_%s' % (s, b)] for b in ('UpperArm', 'Forearm', 'Hand')]
        blob(m, arm[0], (5.4, 5.4, 5.4), {'Bone_%s_Clavicle' % s: 0.5, 'Bone_%s_UpperArm' % s: 0.5}, 'jacket', 'shoulder', nu=10, nv=6)
        tube(m, [J['Bone_%s_Clavicle' % s], arm[0]], [4.5, 5.0], [{'Bone_Spine4': 1.0}, {'Bone_%s_Clavicle' % s: 1.0}], 'jacket', 'shoulder')
        limb(m, ['Bone_%s_UpperArm' % s, 'Bone_%s_Forearm' % s], arm, [4.4, 3.5, 2.7], 'jacket', 'arm')
        tube(m, [arm[1] + 0.75 * (arm[2] - arm[1]), arm[2]], [3.6, 3.4], [{'Bone_%s_Forearm' % s: 1.0}] * 2, 'jacket_dark', 'cuff', cap=False)
        # hand: palm and four fingers of three joints
        h = arm[2]
        roots = [J['Bone_%s_%s' % (s, f)] for f in FINGERS[1:]]
        palm = (h + sum(roots)) / 4
        tube(m, [h, palm, sum(roots) / 3], [2.6, 3.2, 2.6], [{'Bone_%s_Hand' % s: 1.0}] * 3, 'glove', 'palm', flat=0.55)
        for f in FINGERS:
            b = ['Bone_%s_%s%s' % (s, f, x) for x in ('', 'B', 'C')]
            p = [J[x] for x in b]
            p.append(p[2] + 0.8 * (p[2] - p[1]))
            if f == 'Thumb':
                p = [h + 0.3 * (p[0] - h)] + p
                b = ['Bone_%s_Hand' % s] + b
            limb(m, b, p, list(np.linspace(1.45, 0.8, len(p))), 'glove', 'finger', n=7)
    # neck, scarf
    up = head - J['Bone_Neck']                                    # a high scarf: the donor's neck is longer than this head hides
    tube(m, [J['Bone_Neck'] + [0, 0, -2.5], J['Bone_Neck'] + 0.25 * up, J['Bone_Neck'] + 0.5 * up], [7.0, 6.0, 5.4], [{'Bone_Neck': 1.0}] * 3, 'scarf', 'scarf', n=14)
    # head: skull, ears, nose
    eye = {s: J['Bone_%s_eye' % s] for s in 'LR'}
    ez, ey, ex = eye['L'][2], abs(eye['L'][1]), eye['L'][0]
    skull = np.array([ex - 7.5, 0, ez + 2.5])
    face_x = ex + 2.2
    front = face_x - skull[0]
    blob(m, skull, (front, ey + 8.0, 17.0), {'Bone_Head': 1.0}, 'skin', 'head', nu=22, nv=18)
    # the neck ends inside the skull, so that no clip opens a gap
    tube(m, [J['Bone_Neck'] + [0, 0, -2], skull + [-2, 0, -11]], [4.2, 4.2], [{'Bone_Neck': 1.0}, {'Bone_Head': 1.0}], 'skin', 'neck')
    for s, side in (('L', 1), ('R', -1)):
        blob(m, skull + [-1, side * (ey + 8.0), -2], (2.4, 1.8, 4.0), {'Bone_Head': 1.0}, 'skin', 'ear', nu=8, nv=6)
        # eyes: white, iris and pupil on the eye bone; lids above and below on their own bones; brow
        e = np.array([face_x - 1.0, side * ey, ez])
        blob(m, e, (2.0, 3.6, 3.4), {'Bone_%s_eye' % s: 1.0}, 'white', 'eye', nu=12, nv=10)
        blob(m, e + [1.9, -side * 0.5, -0.2], (0.6, 2.0, 2.2), {'Bone_%s_eye' % s: 1.0}, 'iris', 'eye', nu=10, nv=6)
        blob(m, e + [2.4, -side * 0.5, -0.2], (0.4, 0.9, 1.1), {'Bone_%s_eye' % s: 1.0}, 'pupil', 'eye', nu=8, nv=6)
        for bone, dz, part in (('lid2_up', 3.6, 'lid_up'), ('lid2_low', -3.6, 'lid_low')):
            tube(m, [e + [1.6, y, dz * (1 - 0.35 * (y / 4.0) ** 2)] for y in (-4.0, -2.0, 0.0, 2.0, 4.0)], [0.5, 0.9, 1.0, 0.9, 0.5],
                 [{'Bone_%s_%s' % (s, bone): 1.0}] * 5, 'skin' if dz < 0 else 'jacket_dark', part, n=6, flat=0.6)
        tube(m, [e + [1.2, side * y, 6.4 + z] for y, z in ((-3.4, 0), (0, 1.0), (3.6, 0.2))], [0.6, 0.9, 0.6],
             [{'Bone_%s_brow2' % s: 1.0}] * 3, 'brow', 'brow', n=6)
    blob(m, [face_x + 0.6, 0, ez - 5.0], (2.2, 1.9, 2.0), {'Bone_Head': 1.0}, 'skin', 'nose', nu=8, nv=6)
    # mouth: dark inside on the head, upper lip on the mouth bones, lower lip and chin on the jaw
    mz = ez - 10.0
    surf = lambda y, z: skull[0] + front * np.sqrt(max(1 - (y / (ey + 8.0)) ** 2 - ((z - skull[2]) / 17.0) ** 2, 0.05))
    blob(m, [surf(0, mz - 0.5) - 0.5, 0, mz - 0.5], (1.0, 4.6, 2.2), {'Bone_Head': 1.0}, 'mouth', 'mouth', nu=12, nv=8)
    for dz, part, colour, bones in ((0.9, 'lip_up', 'lip', ('Bone_R_mouth_up', 'Bone_mouth_up', 'Bone_L_mouth_up')),
                                    (-1.2, 'lip_low', 'lip', ('Bone_jaw', 'Bone_jaw', 'Bone_jaw'))):
        ys = (-5.0, -2.5, 0.0, 2.5, 5.0)
        tube(m, [[surf(y, mz + dz) + 0.4, y, mz + dz * (1 - 0.5 * (y / 5.0) ** 2)] for y in ys], [0.4, 0.8, 0.9, 0.8, 0.4],
             [{bones[0 if y < -1 else 2 if y > 1 else 1]: 1.0} for y in ys], colour, part, n=6, flat=0.8)
    blob(m, [surf(0, mz - 4.5) - 1.6, 0, mz - 4.6], (2.4, 4.0, 2.4), {'Bone_jaw': 0.7, 'Bone_Head': 0.3}, 'skin', 'chin', nu=10, nv=6)
    # hair: cap, front tuft, ponytail (three secondary chains of the donor as carriers)
    blob(m, skull + [-1.0, 0, 1.6], (front + 0.6, ey + 9.0, 17.4), {'Bone_Head': 1.0}, 'hair', 'hair', nu=22, nv=16,
         keep=lambda p: p[2] > skull[2] + 8.5 or (p[0] < skull[0] - 1.5 and p[2] > skull[2] - 8))
    tuft = ['Bone_HairFront', 'Bone_HairFrontB', 'Bone_HairFrontC']
    t = [J[b] for b in tuft]; t.append(t[2] + (t[2] - t[1]))
    limb(m, tuft, [skull + [front * 0.55, 0, 14.0]] + t[1:], [3.6, 2.8, 1.8, 0.4], 'hair', 'tuft', n=8)
    tail = ['Bone_Ponytail', 'Bone_PonytailB', 'Bone_PonytailC', 'Bone_PonytailD', 'Bone_PonytailE']
    q = [J[b] for b in tail]; q.append(q[4] + (q[4] - q[3]))
    limb(m, tail, q, [4.2, 5.0, 4.6, 3.6, 2.4, 0.5], 'hair', 'ponytail', n=9)
    tube(m, [q[0] + 0.1 * (q[1] - q[0]), q[0] + 0.3 * (q[1] - q[0])], [5.4, 5.4], [{'Bone_Ponytail': 1.0}] * 2, 'scarf', 'band')
    # antenna with a glowing bulb
    top = skull + [-2, 0, 16.5]
    tube(m, [top, top + [-2.5, 0, 9]], [0.7, 0.5], [{'Bone_Head': 1.0}] * 2, 'metal', 'antenna', n=6)
    blob(m, top + [-2.9, 0, 10.5], (2.4, 2.4, 2.4), {'Bone_Head': 1.0}, 'glow', 'bulb', material='Coco_Hair', nu=10, nv=8)
    # jacket tails: two flat strips on the skirt chains (secondary motion)
    for s, side in (('L', 1), ('R', -1)):
        chain = ['Bone_%s_SkirtBack' % s, 'Bone_%s_SkirtBackB' % s]
        a, b = J[chain[0]], J[chain[1]]
        pts = [J['Bone_Spine1'] + [-8.5, side * 5, -2], a + [-3, 0, 0], b + [-3, 0, 0], b + (b - a) * 0.7 + [-3, 0, 0]]
        tube(m, pts, [5.0, 5.6, 5.2, 3.5], [{'Bone_Spine1': 1.0}, {chain[0]: 1.0}, {chain[1]: 1.0}, {chain[1]: 1.0}], 'jacket_dark', 'coat', n=8, flat=0.22)
    return m.arrays()
