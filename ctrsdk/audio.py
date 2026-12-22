"""Voice audio of CTR NF 1.21: FSB5 samples inside sound_samples/*.igz and the per-driver voice bank
sounds/banks/characters/char_driv_<driver>_bank_lv.igz (CSound events -> lists of subsound pointers).

USA 1.21: samples are FSB5; native lines are codec 11 (MPEG), replacements are written as codec 2 (PCM16 mono), which the game plays.
The frequency index in
the sample header: 9=48000 7=32000 6=24000 5=22050 4=16000 3=11025 (8=44100, 2=11025 seen in tables);
frames = header u64 >> 34. CSound object: +96 -> list object (count +12, data +32) of u64 subsound pointers;
CSound +132 = `_cooldown` in seconds (the executable's own field name; BigAir/Boosting 30, PassingRacer 40, items 10, Positive 3).
It starts only when a voice really starts and is kept per sound.
"""
import hashlib
import re
import struct
import wave
from collections import Counter, defaultdict

import numpy as np

from .igz import Igz

RATE_BY_INDEX = {9: 48000, 8: 44100, 7: 32000, 6: 24000, 5: 22050, 4: 16000, 3: 11025, 2: 11025}
INDEX_BY_RATE = {48000: 9, 32000: 7, 24000: 6, 22050: 5, 16000: 4, 11025: 3}
CODEC = {1: 'PCM8', 2: 'PCM16', 3: 'PCM24', 4: 'PCM32', 5: 'PCMFLOAT', 6: 'GCADPCM', 7: 'IMAADPCM', 9: 'XMA', 11: 'MPEG', 15: 'VORBIS', 16: 'FADPCM', 19: 'OPUS'}


class Fsb5:
    """one FSB5 block (first sample only: CTR voice files carry one sample each)"""

    def __init__(self, data, at=None):
        i = data.find(b'FSB5') if at is None else at
        if i < 0:
            raise ValueError('no FSB5 block')
        self.at = i
        (self.version, self.nsamples, self.shdr_size, self.names_size, self.data_size, self.codec) = struct.unpack_from('<6I', data, i + 4)
        base = i + 60 if self.version == 1 else i + 64
        self.base = base
        w = struct.unpack_from('<Q', data, base)[0]
        self.rate_index = (w >> 1) & 15
        self.channels = 2 if (w >> 5) & 1 else 1
        self.data_offset = ((w >> 7) & ((1 << 27) - 1)) * 16
        self.frames = (w >> 34) & ((1 << 30) - 1)
        self.rate = RATE_BY_INDEX.get(self.rate_index)
        nm = data[base + self.shdr_size + 4:base + self.shdr_size + self.names_size]
        self.name = nm.split(b'\0')[0].decode('latin1') if self.names_size else ''
        start = base + self.shdr_size + self.names_size + self.data_offset
        self.payload = data[start:start + self.data_size]

    @property
    def duration(self):
        return self.frames / self.rate if self.rate else None

    def pcm16(self):
        if self.codec != 2:
            raise ValueError('codec %s is not PCM16' % CODEC.get(self.codec, self.codec))
        return np.frombuffer(self.payload[:self.frames * 2 * self.channels], '<i2')

    def info(self):
        pcm = self.pcm16() if self.codec == 2 else None
        if pcm is not None:
            peak = float(np.abs(pcm.astype(np.int32)).max()) / 32768 if len(pcm) else 0.0
            silent = peak < 0.003
        else:                                   # native lines are MPEG (not decoded here): only very short ones count as silent
            peak, silent = None, (self.duration or 0) < 0.05
        return dict(name=self.name, codec=CODEC.get(self.codec, self.codec), rate=self.rate, channels=self.channels, frames=self.frames,
                    seconds=round(self.duration or 0, 3), peak=None if peak is None else round(peak, 3), silent=silent,
                    md5=hashlib.md5(self.payload).hexdigest()[:12])


def write_wav(path, pcm, rate):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.asarray(pcm, '<i2').tobytes())


def bank_events(bank_bytes):
    """[{event, slots:[subsound name], cooldown}] of a driver voice bank"""
    z = Igz(bank_bytes)
    out = []
    for o in z.objects:
        if o['type'] != 'CSound':
            continue
        lst = z.u64(o['offset'], 96)
        n = z.u32(lst, 12)
        data = z.u64(lst, 32) if n else 0
        slots = [z.u64(data, 8 * k) for k in range(n)]
        names = [z.by_offset.get(s, {}).get('name', '?%x' % s) for s in slots]
        try:
            cool = round(z.f32(o['offset'], 132), 3)
        except Exception:
            cool = None
        out.append(dict(event=o.get('name', '?'), slots=names, slot_offsets=slots, cooldown_s=cool))
    return out


def event_family(name):
    """VO1_PLR_BigAir_VO -> BigAir (PLR/NPC copies collapse; the plan is per family)"""
    n = re.sub(r'^(VO\d*_)?(PLR|NPC)_', '', name)        # also PLR_Selected_VO, NPC_Podium_Lose_VO
    return re.sub(r'(_\d\d)?_VO$', '', n)


# --------------------------------------------------------------------------- distribution analysis
FREQUENT = ('Boosting', 'BigAir', 'ItemUse', 'ItemDrop', 'PassingRacer')
UNPLAYED = ('Positive', 'Negative')          # in every bank, but no script of the game starts them
FOLLOWS = {'Boosting': 'PassingRacer', 'BigAir': 'Boosting'}
COOLDOWN = dict(Boosting=30, BigAir=30, PassingRacer=40, ItemUse=10, ItemDrop=10, BeenHit=3, SpinningOut=0)
MOMENTS = dict(Boosting=6, BigAir=15, PassingRacer=25, ItemUse=22, ItemDrop=40, BeenHit=45, SpinningOut=70)


def analyse_plan(events, silence='silence'):
    """events {family: [clip id | 'silence']} -> problems that were seen in game (Goku/Gojo) and their numbers"""
    issues, clips = [], Counter()
    for ev, lst in events.items():
        for c in lst:
            if c != silence:
                clips[c] += 1
        if ev in FREQUENT and silence in lst:
            issues.append(dict(kind='silent_slot_on_frequent_event', event=ev, detail='a silent pick still uses the event cooldown: the voice is heard less (Goku v2 "only four voices")'))
        if len(lst) > 1 and len(set(lst)) == 1:
            issues.append(dict(kind='single_line_event', event=ev, detail='every slot plays the same line'))
        dup = [c for c, k in Counter(lst).items() if k > 1 and c != silence]
        if dup:
            issues.append(dict(kind='duplicate_in_event', event=ev, clips=dup))
    for a, b in FOLLOWS.items():
        if a in events and b in events:
            sh = (set(events[a]) & set(events[b])) - {silence}
            if sh:
                issues.append(dict(kind='shared_with_follow_up', event=a, follow_up=b, clips=sorted(sh), detail='these events often come close together: the same line twice'))
    never = {c for e in UNPLAYED for c in events.get(e, [])} - {c for e, l in events.items() if e not in UNPLAYED for c in l} - {silence}
    if never:
        issues.append(dict(kind='line_never_heard', clips=sorted(never), detail='only on Positive/Negative, which no script plays: use it on another event too'))
    return dict(issues=issues, clip_use=dict(clips.most_common()), distinct_clips=len(clips))


def simulate_race(events, n=3000, seconds=180, seed=7, silence='silence'):
    """rough race model (event rates and cooldowns above; random slot, no immediate repeat of a slot). Use it to COMPARE plans."""
    import random
    r = random.Random(seed)
    runs = []
    for _ in range(n):
        t = {k: r.expovariate(1 / v) for k, v in MOMENTS.items() if k in events}
        ready = dict.fromkeys(t, 0.0)
        busy, last, heard = 0.0, {}, []
        while t:
            k = min(t, key=t.get)
            now = t[k]
            if now > seconds:
                break
            t[k] = now + r.expovariate(1 / MOMENTS[k])
            if now < ready[k] or now < busy:
                continue
            sl = [i for i in range(len(events[k])) if i != last.get(k)] or [0]
            i = last[k] = r.choice(sl)
            ready[k] = now + COOLDOWN.get(k, 3)
            c = events[k][i]
            if c != silence:
                heard.append(c)
                busy = now + 2.5
        runs.append(heard)
    tot = Counter(c for q in runs for c in q)
    s = sum(tot.values()) or 1
    avg = lambda f: round(sum(map(f, runs)) / n, 2)
    return dict(lines_per_race=avg(len), distinct_per_race=avg(lambda q: len(set(q))),
                same_twice_pct=avg(lambda q: 100 * sum(a == b for a, b in zip(q, q[1:])) / max(len(q) - 1, 1)),
                busiest=[(c, round(100 * k / s, 1)) for c, k in tot.most_common(5)], used=len(tot))


def audio_fingerprint(pcm, rate, bins=64):
    """coarse loudness envelope used to find near-duplicate recordings (same line exported twice)"""
    a = np.abs(np.asarray(pcm, float))
    if not len(a):
        return np.zeros(bins)
    hop = max(1, len(a) // bins)
    env = np.array([a[i * hop:(i + 1) * hop].mean() if i * hop < len(a) else 0 for i in range(bins)])
    return env / (np.linalg.norm(env) or 1)


def near_duplicates(fps, threshold=0.985):
    """fps {name: (fingerprint, seconds)} -> [(a, b, similarity)] with similar length and envelope"""
    names = sorted(fps)
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            (fa, la), (fb, lb) = fps[a], fps[b]
            if la and lb and abs(la - lb) / max(la, lb) < 0.08:
                s = float(fa @ fb)
                if s >= threshold:
                    out.append((a, b, round(s, 4)))
    return out
