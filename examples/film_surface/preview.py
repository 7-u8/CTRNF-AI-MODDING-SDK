"""the packaged clips and the film as the effect plays it, on the kart, with the sound -> out/preview.mp4"""
import os
import subprocess, sys
from motion import *
from bank import FF
SHOW = (('idle', 90), ('start_accel_loop', 20), ('accel_loop', 45), ('boost_in', 9), ('boost_loop', 40), ('turn_partial', 0), ('jump_in', 9), ('jump_loop', 26), ('land', 14), ('accel_loop_02', 60), ('spinout_left', 49), ('collision_f', 19), ('explosion', 87), ('reverse_loop', 40), ('finish_win_01', 92))
if __name__ == '__main__':
    An = Anims((OUT / 'BAD.hka').read_bytes()); M = []; full = {short(k): k for k in KEYS}
    for s, n in SHOW:
        k = full[s]; N = An.anim(k)['nframes']; L = [round(90 + 88 * np.sin(TAU * i / 80)) for i in range(80)] if s == 'turn_partial' else [i % (N - 1) if 'loop' in s or s == 'idle' else min(i, N - 1) for i in range(n)]
        for f in L: p, q, sc = played(An, k, f)[CARRY]; m = np.eye(4); m[:3, :3] = q.as_matrix(); m[:3, 3] = p; M.append(m)
    np.save(OUT / 'pv.npy', np.array(M)); (OUT / 'pv').mkdir(exist_ok=True); [f.unlink() for f in (OUT / 'pv').glob('*.png')]; n = len(M); BL = os.environ['BLENDER']; ps = [subprocess.Popen([BL, '-b', '--factory-startup', '-P', str(Path(__file__).parent / 'pv_bl.py'), '--', str(i), '3'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace') for i in range(3)]
    for q in ps: o = q.communicate()[0]; assert 'DONE' in o, o[-1500:]
    r = subprocess.run([FF, '-y', '-loglevel', 'error', '-r', '15', '-i', str(OUT / 'pv/%04d.png'), '-ss', '14', '-i', str(OUT / 'music.mp3'), '-t', str(n / 30), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '20', '-c:a', 'libmp3lame', str(OUT / 'preview.mp4')], capture_output=True, text=True); assert r.returncode == 0, r.stderr; print(n, 'frames', n / 30, 's')
