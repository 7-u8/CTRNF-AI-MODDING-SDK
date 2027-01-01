"""The soundtrack as an event of Hasty's podium bank (loaded with the driver in every mode, one file for all languages) -> out/bank.igz, out/music.igz, out/silent_*.igz"""
import json, os, subprocess
from effect import run, patch, OUT as FX, SECONDS
OUT = FX.parent; FF = os.environ['FFMPEG']; FILM = os.environ['FILM']
BANK = 'CHAR_Driv_Hasty_Podium_bank'; PAK = 'update2.pak:archives/DriverFAY.pak>'; SMP = f'sound_samples/wavs/Podium/%s,{BANK},NoLoc,48000,40,0,0'; HOST = PAK + SMP % 'Hasty_Podium_Victory' + '.igz'
# The sound of a particle is asked for once, at its birth; a voice refused or stopped is not asked for again. So it is asked for again at these seconds of the film, each time from
# that second of the track. The group plays 2 voices and refuses more (no native sound uses it); the mute Hold takes one, so there is never a second soundtrack.
MARKS = (0, 1, 2, 3, 4, 6, 8, 10, 13, 16, 20, 25, 30, 40, 50, 60, 75); GROUP = 'VO_Stream_PA'; EVENTS = {'Hold': 0., **{f'BadApple_{t:02}': float(t) for t in MARKS}}
def ff(*a): r = subprocess.run([FF, '-y', '-loglevel', 'error', *a], capture_output=True, text=True); assert r.returncode == 0, r.stderr
if __name__ == '__main__':
    # .75 s of the recording are its own play button; .034 s more = the delay of the MP3 coder
    # no bit reservoir: every frame of the game's own samples stands alone
    ff('-ss', '0.784', '-t', str(SECONDS - .05), '-i', FILM, '-vn', '-af', 'volume=14dB', '-ar', '48000', '-c:a', 'libmp3lame', '-b:a', '128k', '-reservoir', '0', str(OUT / 'music.mp3'))
    ff('-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '0.12', '-c:a', 'libmp3lame', '-b:a', '32k', str(OUT / 'silent.mp3'))
    s = json.loads(run('audio', 'sample-set', HOST, OUT / 'music.mp3', OUT / 'music.igz', '--name', 'BadApple'))['sample']; print(s['seconds'], 's of', round(SECONDS, 3), s['file_bytes'], 'bytes')
    S = lambda o, f, v: dict(op='set', object=o, field=f, value=v); cp = lambda i, c: dict(op='add_object', id=i, copy=c)
    E = [cp('smp', 'b11'), S('smp', '_fileName', '.\\wavs\\Podium\\BadApple.wav'), dict(op='name_object', object='smp', name='BadApple_SubSound'), dict(op='add_object', id='spk', **{'class': 'CSpeakerVolumes'}), S('spk', '_leftFrontVolume', 1.), S('spk', '_rightFrontVolume', 1.), dict(op='add_dependency', name=f'BadApple,{BANK},NoLoc,48000,40,0,0', path='<build>data:/' + SMP % 'BadApple' + '.igz')]
    for n, t in EVENTS.items():
        i = lambda k: f'{k}_{n}'
        E += [cp(i('snd'), 'b6'), cp(i('inst'), 'b7'), cp(i('dyn'), 'b8'), dict(op='add_object', id=i('sub'), **{'class': 'CSubSoundList'}), dict(op='list_add', object=i('sub'), value={'ref': 'smp'})]
        E += [S(i('snd'), f, {'ref': i(k)}) for f, k in (('_currentlyPlayingSounds', 'inst'), ('_dynamicUpdateData', 'dyn'), ('_subSoundList', 'sub'))] + [S(i('snd'), '_speakerVolumes', {'ref': 'spk'})]
        # 4481: loaded, never ducked, stereo kept and only the distance counts; it lowers the sounds of the groups under 8 (music is 7) by its own loudness; no fade out: a fading voice would keep its place in the group when the loop starts
        # _speakerVolumes: every native 2D or stereo event has them; without them the voice played in the running game with its output never set, and the user heard nothing
        E += [S(i('snd'), k, v) for k, v in dict(_name=n, _startTime=t, _soundGroupName=GROUP, _soundFlags=4481, _min3d=2500., _max3d=7500., _volume=.65 * (n != 'Hold'), _duckingGroup=8 * (n != 'Hold'), _duckingAmount=.18 * (n != 'Hold'), _maxPlaybacks=4, _fadeOut=0.).items()]
        E += [dict(op='list_add', object='b4', value={'ref': i('snd')}), dict(op='name_object', object=i('snd'), name=n)]
    print(patch(PAK + f'sounds/banks/Characters/Podium/{BANK}.igz', E, OUT / 'bank.igz')[-300:]); 
    run('runtime', 'dump', OUT / 'bank.igz', OUT / 'bank_dump.json'); d = json.loads((OUT / 'bank_dump.json').read_text(encoding='utf8'))
    for o in d['objects']:
        if o.get('name') in ('Hold', 'BadApple_13', 'BadApple_SubSound', 'Podium_Victory'): print(o['id'], json.dumps(o)[:1100])
        if o['class'] == 'CSubSoundList': print(o['id'], o['items'], o['fields']['_data'])
