"""Prepare the user's voice recordings for the game: any audio ffmpeg reads -> 48 kHz mono 16-bit WAV, trimmed (leading /
trailing quiet), loudness-matched on the voiced part (RMS 0.21, the level that sat well next to native lines), soft-clipped,
8 ms fades. Also reports durations, near-duplicates (same line exported twice) and very long lines.
Generalised from the Goku/Gojo/Yuji make_wavs.py. Vocal separation (Demucs) is NOT done here: run it yourself first if
the clips have music under them (Yuji's needed it).

  py tools/voice_prep.py <input folder> <output folder> [--id-regex REGEX] [--rms 0.21] [--json]
--id-regex picks the clip id from the file name (default: the file stem). Output names are <id>.wav.
--rms: level of the voiced part. The default is about 6 dB above native lines (measured median -19 LUFS); 0.11 matches them (83 native lines: median 0.107).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ctrsdk import audio, config  # noqa: E402

R = 48000
EXT = {'.wav', '.mp3', '.ogg', '.flac', '.m4a', '.aac', '.opus', '.wma'}


def decode(ffmpeg, f):
    out = subprocess.run([ffmpeg, '-v', 'error', '-i', str(f), '-f', 's16le', '-ac', '1', '-ar', str(R), '-'], capture_output=True)
    if out.returncode:
        raise RuntimeError(out.stderr.decode(errors='replace')[:300])
    return np.frombuffer(out.stdout, '<i2').astype(np.float32) / 32768


def clean(a, level=.21):
    raw = len(a) / R
    if not len(a) or np.abs(a).max() < 1e-4:
        return None, dict(raw_s=round(raw, 3), error='silent')
    env = np.convolve(np.abs(a), np.ones(480) / 480, 'same')
    on = np.where(env > .02 * env.max())[0]
    a = a[max(0, on[0] - 960):on[-1] + 2400]
    env = np.convolve(np.abs(a), np.ones(480) / 480, 'same')
    v = a[env > .15 * env.max()]
    rms = float(np.sqrt((v ** 2).mean()))
    pk = float(np.abs(a).max())
    a = a * min(level / rms, 0.95 / pk * 2)
    if np.abs(a).max() > .95:
        a = np.tanh(a * 1.05) / np.tanh(1.05)
    a = np.clip(a, -.97, .97)
    k = int(.008 * R)
    a[:k] *= np.linspace(0, 1, k)
    a[-k:] *= np.linspace(1, 0, k)
    return a, dict(raw_s=round(raw, 3), out_s=round(len(a) / R, 3), rms_in=round(rms, 3), peak_in=round(pk, 3))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--id-regex')
    ap.add_argument('--rms', type=float, default=.21)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    ff = config.load().get('ffmpeg') or shutil.which('ffmpeg')
    if not ff:
        raise SystemExit('ffmpeg not found: install it (https://ffmpeg.org) and put it on PATH, or ctr.py init --ffmpeg <exe>')
    dst = Path(a.dst)
    dst.mkdir(parents=True, exist_ok=True)
    rows, fps = [], {}
    for f in sorted(p for p in Path(a.src).iterdir() if p.suffix.lower() in EXT):
        cid = f.stem
        if a.id_regex:
            m = re.search(a.id_regex, f.name)
            if not m:
                rows.append(dict(file=f.name, skipped='id regex did not match'))
                continue
            cid = m.group(1) if m.groups() else m.group(0)
        try:
            pcm, info = clean(decode(ff, f), a.rms)
        except RuntimeError as e:
            rows.append(dict(file=f.name, error=str(e)))
            continue
        if pcm is None:
            rows.append(dict(file=f.name, **info))
            continue
        q = (pcm * 32767).astype('<i2')
        audio.write_wav(dst / (cid + '.wav'), q, R)
        fps[cid] = (audio.audio_fingerprint(q, R), info['out_s'])
        warn = []
        if info['out_s'] > 3.5:
            warn.append('long line (>3.5 s): frequent events cut each other; it also costs sample space')
        rows.append(dict(file=f.name, id=cid, **info, warnings=warn))
    rep = dict(out=str(dst), clips=rows, near_duplicates=audio.near_duplicates(fps),
               note='listen to every clip and transcribe it (whisper works) before assigning events: names lie')
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
