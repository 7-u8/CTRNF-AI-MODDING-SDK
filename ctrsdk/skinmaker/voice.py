"""Voice replacement on a driver's own voice events (generalised from the Goku Black voices v3, USA 1.21, seen/heard in game).

Method (confirmed): each line is stored ONCE per language in a 'host' sample of the driver (one existing race sample per line);
every bank event slot is repointed to a host's subsound; every other race sample holds a few ms of silence (sizes must not grow:
total bytes per language group <= native; a group = one language inside one nested pak, or in the whole archive when the samples lie
directly in it, as Komodo Joe's do). Sample rate is the highest of 48/32/24/22.05/16/11.025 kHz that fits every group; with
"line_rates": true in the plan each line is then raised on its own while its group still fits (up to 32 kHz).
Plan rules learned in game: no silent slots on frequent events (a silent pick still burns the cooldown: "only four voices"),
events heard close together (Boosting/PassingRacer, BigAir/Boosting) share no line, more distinct lines on Boosting/BigAir.
Plan JSON: {"events": {"BeenHit": ["002","004"], ...}, "hosts": {"002": "BeenHit_02", ...} (optional), "silence_host": "Boosting_01" (optional),
            "podium": {"<regex of podium sample>": "<clip id>"} (optional),
            "line_rates": true (optional),
            "clean_voice": true (optional: drop the slot's own voice pitch, see `clean`),
            "native_sample_events": ["Podium_Victory"] (optional, with direct sample replacements)}
Event keys are families (VO1_PLR_BigAir_VO -> BigAir) or exact event names. A plan list shorter than the slots is cycled.
"""
import re
import wave

import numpy as np

from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin import voices as v  # noqa: E402

S = 'silence'


def pcm48(path):
    """16-bit mono 48 kHz WAV (tools/voice_prep.py makes them)"""
    with wave.open(str(path), 'rb') as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getframerate() != 48000:
            raise SystemExit('%s: needs 48 kHz mono 16-bit (run tools/voice_prep.py)' % path)
        return np.frombuffer(w.readframes(w.getnframes()), '<i2')


def resample(a, rate):
    from scipy.signal import resample_poly
    g = np.gcd(48000, rate)
    b = resample_poly(a.astype(float), rate // g, 48000 // g) if rate != 48000 else a
    return np.clip(np.round(b), -32768, 32767).astype('<i2').tobytes()


def family(n):
    from ctrsdk.audio import event_family
    return event_family(n)


def auto_hosts(sub_names, clips, drv):
    """one distinct race subsound per clip + one for silence, in bank order"""
    pool = [n for n in sub_names if re.match(r'VO_%s_Race_' % drv, n, re.I)]
    if len(pool) < len(clips) + 1:
        raise SystemExit('only %d race samples for %d lines: drop lines' % (len(pool), len(clips)))
    return {c: re.sub(r'^VO_[A-Za-z]+_Race_|_SubSound$', '', pool[i]) for i, c in enumerate(sorted(clips) + [S])}


def bank(data, plan, hosts, drv_cap, log, native_sample_events=()):
    e = v.Edit(data)
    ev, name = v._events(e)
    sub = {n: o for o, n in name.items() if n and n.endswith('_SubSound')}
    host = {c: sub['VO_%s_Race_%s_SubSound' % (drv_cap, h)] for c, h in hosts.items()}
    report = []
    for o, ptr, lst in ev:
        n = o.get('name') or ''
        key = family(n)
        k = plan.get(n) or plan.get(key)
        if not k:
            raise SystemExit('voice event without lines in the plan: %s (family %s)' % (n, family(n)))
        if n in native_sample_events or key in native_sample_events:
            continue
        fill = [k[i % len(k)] for i in range(len(lst))]
        for i in range(len(lst)):
            e.write(ptr + i * 8, '<Q', host[fill[i]])
        report.append((n, len(lst), fill))
    log('  voice bank: %d events repointed, %d kept their native sample slots' % (len(report), len(ev) - len(report)))
    return e.finish(), report


def clean(data):
    """-> (bank, cents before). Baby drivers speak through *_BABY mixer buses (+330 cents player, +730 rivals) and some banks add a pitch per event
    (Baby Cortex +600, Baby N. Tropy +800), so a new voice in such a slot plays high and fast. Puts every event on the same bus without _BABY and
    sets its pitch to neutral; only this driver's bank changes. Offline-verified, not heard in game yet"""
    e = v.Edit(data)
    most = 0
    for o in e.z.objects:
        if o['type'] == 'CSound':
            a = o['offset']; bus = e.z.fixups['TSTR'][e.read(a + 0x78)]; p = e.read(a + 0x3f, '<B')
            most = max(most, abs((p - 127) * 10 + (0 if not bus.endswith('_BABY') else 730 if 'NPC' in bus else 330)))
            e.write(a + 0x3f, '<B', 127); e.write(a + 0x78, '<Q', e.string(bus.removesuffix('_BABY')))
    return e.finish(), most


def line_rates(cap, lines, pcm, start, steps, samples):
    """{line: (rate, FSB5 index, bytes)} for one language group of `samples` samples: all lines at `start`, then each raised while the group fits"""
    out = {c: (*start, resample(pcm[c], start[0])) for c in set(lines)}
    size = 2700 * samples + 480 * (samples - len(lines)) + sum(len(out[c][2]) for c in lines)
    for r, i in steps:
        for c in sorted(out):
            if out[c][0] < r:
                a = resample(pcm[c], r); grow = (len(a) - len(out[c][2])) * lines.count(c)
                if size + grow <= cap:
                    out[c] = (r, i, a); size += grow
    return out


def replacements(ix, drv, plan_json, wav_dir, prefix='mod', log=print):
    """ix: ctrskin GameIndex. -> {Location: bytes}"""
    from pathlib import Path
    drv_l = drv.lower()
    ix.open_nested(r'^archives/driver%s' % drv_l)
    plan = plan_json['events']
    native_sample_events = set(plan_json.get('native_sample_events', ()))
    podium = plan_json.get('podium') or {}
    if native_sample_events and not podium:
        raise SystemExit('native_sample_events requires direct podium sample replacements')
    clips = sorted({c for key, lines in plan.items() if key not in native_sample_events for c in lines if c != S})
    banks = ix.find('sounds/banks/characters/char_driv_%s_bank_lv.igz' % drv_l)
    if not banks:
        raise SystemExit('no voice bank for ' + drv)
    e0 = v.Edit(banks[0].read())
    _, name0 = v._events(e0)
    m = next((re.match(r'VO_([A-Za-z]+)_Race_', n) for n in name0.values() if n and re.match(r'VO_([A-Za-z]+)_Race_', n)), None)
    drv_cap = m.group(1) if m else drv.capitalize()
    subsounds = [n for n in name0.values() if n and n.endswith('_SubSound')]
    available_hosts = auto_hosts(subsounds, clips, drv_cap)
    hosts = dict(plan_json.get('hosts') or available_hosts)
    if S not in hosts:
        unused = (h for h in available_hosts.values() if h not in hosts.values())
        hosts[S] = plan_json.get('silence_host') or next(unused, None)
    if not hosts[S] or set(hosts) != {*clips, S}:
        raise SystemExit('voice hosts must cover all race clips and one silent sample')
    if len(set(hosts.values())) != len(hosts):
        raise SystemExit('two lines share one host sample: %s' % hosts)
    repl, done = {}, {}
    for l in banks:
        d = l.read()
        if d not in done:
            done[d] = bank(d, plan, hosts, drv_cap, log, native_sample_events)[0]
            cleaned, cents = clean(done[d])
            if cents and plan_json.get('clean_voice'):
                done[d] = cleaned
            elif cents:
                log('  WARNING: this slot plays voices up to %d cents higher; add "clean_voice": true to the plan' % cents)
        repl[l] = done[d]
    host_of = {('vo_%s_race_%s' % (drv_cap, h)).lower(): c for c, h in hosts.items()}
    bank_id = 'char_driv_%s_bank_lv' % drv_l
    race_sample = re.compile(r'^sound_samples/.*/vo/([^/]+)/.*(vo_%s_race_[a-z_]+_\d\d),([^,]+),'
                             % re.escape(drv_cap.lower()))
    groups = {}
    for p, L in ix.by_path.items():
        mm = race_sample.search(p)
        if not mm or mm.group(3) != bank_id:
            continue
        for l in L:
            groups.setdefault((l.top, l.entry.path if l.entry.path.lower().endswith('.pak') else '', mm.group(1)), []).append((l, l.read(), host_of.get(mm.group(2))))
    if not groups:
        raise SystemExit('no race voice samples found for ' + drv)
    for group, samples in groups.items():
        missing = set(hosts) - {c for _, _, c in samples}
        if missing:
            raise SystemExit('missing voice hosts in %s: %s' % (group, sorted(missing)))
    pcm = {c: pcm48(Path(wav_dir) / (c + '.wav')) for c in clips}
    for rate, idx in v.RATES:
        enc = {c: resample(a, rate) for c, a in pcm.items()}
        enc[S] = bytes(480)
        if all(sum(len(d) for _, d, _ in lst) >= sum(2700 + len(enc.get(c or S, enc[S])) for _, _, c in lst) for lst in groups.values()):
            break
    else:
        worst = max(groups.items(), key=lambda kv: sum(2700 + len(enc.get(c or S, enc[S])) for _, _, c in kv[1]) - sum(len(d) for _, d, _ in kv[1]))
        cap = sum(len(d) for _, d, _ in worst[1]); need = sum(2700 + len(enc.get(c or S, enc[S])) for _, _, c in worst[1])
        raise SystemExit('lines do not fit even at 11 kHz: shorten them (%s: %d bytes free, %d needed, ~%.1f s too long at %d Hz)'
                         % (worst[0][1], cap, need, (need - cap) / (2.0 * rate), rate))
    steps = sorted((r, i) for r, i in v.RATES if rate <= r <= 32000) if plan_json.get('line_rates') else []
    cache, n, used = {}, 0, {}
    for k, lst in groups.items():
        tot = 0
        lines = line_rates(sum(len(d) for _, d, _ in lst), [c for _, _, c in lst if c and c != S], pcm, (rate, idx), steps, len(lst))
        used[k[2]] = sorted({r for r, _, _ in lines.values()})
        for l, d, c in lst:
            real = c and c != S
            r_, i_, a_ = lines[c] if real else (0, 9, enc[S])
            q = (hash(d), c, r_)
            if q not in cache:
                cache[q] = v.replace_sample(d, ('%s_%s' % (prefix, c)) if real else 'silence', a_, i_)
            repl[l] = cache[q]
            tot += len(cache[q])
            n += 1
        if tot > sum(len(d) for _, d, _ in lst):
            raise SystemExit('language group %s grew: %d > %d' % (k, tot, sum(len(d) for _, d, _ in lst)))
    log('  voices: %d lines at %s Hz written into %d samples (%d language groups)' % (len(clips), used if steps else rate, n, len(groups)))
    podium_pcm = {c: pcm48(Path(wav_dir) / (c + '.wav')) for c in set(podium.values())}
    for rx, c in podium.items():
        matches = ix.search(rx)
        if not matches:
            raise SystemExit('podium sample did not match: ' + rx)
        for p, L in matches.items():
            for l in L:
                o = l.read()
                q, ix_, r, cut = v.fit_slot('%s_podium' % prefix, podium_pcm[c].tobytes(), v.slot_size(o))
                repl[l] = v.replace_sample(o, '%s_podium' % prefix, q, ix_)
                log('  podium %s -> %s (%d Hz%s)' % (l.describe(), c, r, ', cut' if cut else ''))
    return repl, dict(rate=rate, hosts=hosts, samples=n, groups=len(groups))
