"""A driver's or kart's .hka: skeleton, clips and poses. Anims(bytes).names / .sk / .anim(name) / .has(name) / .world(name, frame).
The file is read by the engine (`anim.open`, `anim.sample`); native/hkx.sample(clip, frame) gives a clip's local tracks."""
import numpy as np
from scipy.spatial.transform import Rotation

from ctrsdk import hkmath

from ._serve import call

U = 39.3701             # clip units (metres) -> game units


def _trs(t, q, s):
    """4x4 matrix in game units of one local transform as sample() gives it (metres, xyzw, scale on the columns)"""
    M = np.eye(4)
    M[:3, :3] = Rotation.from_quat(np.asarray(q, float)[:4]).as_matrix() * np.asarray(s, float)[:3]
    M[:3, 3] = np.asarray(t, float)[:3] * U
    return M


def rows(trs):
    """[tracks, 10] -> [(t, q, s)] per track"""
    return [(r[:3], r[3:7], r[7:]) for r in trs]


class Clip(dict):
    """one clip: name, annot (bone of every track), nframes, duration (seconds) and where it lies in the file"""


class Anims:
    def __init__(self, data):
        self.data = bytes(data)
        v, a = call('anim.open', {}, self.data)
        self.sk = dict(name=v['name'], bones=v['bones'], parents=v['parents'], ref=rows(a['ref']))
        self.data_base = v['data']              # file offset of the packfile's __data__ section
        self.clips = {c['name']: c for c in v['clips']}
        self.names = [c['name'] for c in v['clips']]
        self._frames, self._between = {}, {}

    def has(self, name):
        return name in self.clips

    def anim(self, name):
        if name not in self.clips:
            raise KeyError('no clip %s' % name)
        c = Clip(self.clips[name])
        c.anims = self
        return c

    def samples(self, name):
        """[frames, tracks, 10] at the integer frames: translation (metres), rotation xyzw, scale"""
        if name not in self._frames:
            self._frames[name] = call('anim.sample', dict(clip=name), self.data)[1]['trs']
        return self._frames[name]

    def sample(self, name, frame):
        """[tracks, 10] at any frame, evaluated as the game does"""
        k = int(round(frame))
        if abs(frame - k) < 1e-6 and 0 <= k < self.clips[name]['nframes']:
            return self.samples(name)[k]
        if (name, frame) not in self._between:
            self._between[name, frame] = call('anim.sample', dict(clip=name, frame=float(frame)), self.data)[1]['trs'][0]
        return self._between[name, frame]

    def world(self, name, frame):
        """{bone: 4x4 world matrix in game units}: the clip's tracks over the reference pose, joined as the engine does"""
        bones = self.sk['bones']
        index = {b: i for i, b in enumerate(bones)}
        local = [_trs(*r) for r in self.sk['ref']]
        for bone, r in zip(self.clips[name]['annot'], rows(self.sample(name, frame))):
            if bone in index:
                local[index[bone]] = _trs(*r)
        return dict(zip(bones, hkmath.worlds(local, self.sk['parents'])))

from . import hkx  # noqa: E402,F401  (older scripts reach it as gamepreview.hkx)
