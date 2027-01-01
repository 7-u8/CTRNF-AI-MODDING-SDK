"""The film as one CTRNF effect: a single long-lived particle draws the sheet on both faces and plays the soundtrack (out/fx/ctr_bad_apple.igz)."""
import json, math, os, struct, subprocess
from pathlib import Path
H = Path(__file__).parent; OUT = H / 'out/fx'; CTR = os.environ.get('CTRSDK_CTRCHAR', 'ctrchar')
NAME = 'ctr_bad_apple'; HOST = 'update.pak:vfx/CTR/levels/ctr_t134_waterfall_ripple.igz'; OLD = 'ctr_t134_waterfall_ripple'
FPS, COLS, ROWS, PICTURES = 30, 32, 88, 2780; SECONDS = PICTURES / FPS
WIDE, HIGH, LIFT, GAP = 92., 69., 0., 1.            # in the bone's frame: x to the viewer's right, y up, z towards the viewer; LIFT = middle of the picture above the bone
SOUND = 'CHAR_Driv_Hasty_Podium_bank.#%08x'
def fnv(s):
    h = 0x811c9dc5
    for c in s.lower().encode(): h = (h ^ c) * 0x1000193 & 0xffffffff
    return h
OT = 'ColorMap,textures@!VFX!Liquid!FXT_ANIM_Water_Caustics_Ripple_01`tga,111'; TEX = 'ColorMap,textures@!VFX!CTR!FXT_ANIM_bad_apple`tga,111'
def run(*a):
    r = subprocess.run([CTR, *map(str, a)], capture_output=True, text=True, encoding='utf8'); assert r.returncode == 0, (a[:3], r.stderr[-900:], r.stdout[-900:]); return r.stdout
f32 = lambda x: struct.pack('<f', x).hex()
CONST = lambda v: {'raw': f32(v / 127) + '01007f00' + '0' * 104 + '0000803f' + '00000000' + '0000003f' + '00000041' + '08000000' + '01000000'}      # a curve that is v all the time
def patch(src, edits, dst):
    j = OUT / (Path(dst).stem + '.json'); j.write_text(json.dumps(edits, indent=1)); return run('runtime', 'patch', src, j, dst)
def main():
    S = lambda o, f, v: dict(op='set', object=o, field=f, value=v); add = lambda i, c: dict(op='add_object', id=i, **{'class': c})
    push = lambda v: dict(op='list_add', object='b10', value={'ref': v}); E = []
    # the stacks: nothing at birth, everything new in each step
    E += [dict(op='list_remove', object='b6', index=0)] * 2 + [dict(op='list_remove', object='b10', index=1)] * 5
    new = [('size', 'igVfxSizeOperator', dict(_sizeFlags=0, _size=[WIDE, HIGH, 1.])), ('white', 'igVfxColorOperator', dict(_colorFlags=57, _color=[1., 1., 1., 1.])),
           ('front', 'igVfxTranslateOperator', dict(_frame=5, _offset=[0., LIFT, GAP])), ('turn', 'igVfxRotateAxisAngleOperator', dict(_frame=5, _axis=[0., 1., 0.], _angle=180.)),
           ('back', 'igVfxTranslateOperator', dict(_frame=5, _offset=[0., 0., 2 * GAP]))]
    for i, c, f in new: E += [add(i, c), S(i, '_operatorFlags', 31)] + [S(i, k, v) for k, v in f.items()]
    E += [dict(op='add_object', id='film2', copy='b17')]
    E += [push(x) for x in ('size', 'white', 'front', 'b17', 'turn', 'back', 'film2')]
    E += [S('b18', k, v) for k, v in dict(_rows=ROWS, _columns=COLS, _flags=512, _framesPerSecond=CONST(FPS)).items()]                                     # 512: enabled, plays once, no mirror, starts at the first picture
    # one particle, alive as long as the film; the loop starts it again: the component starts the effect only once
    E += [add('one', 'igVfxRangedCurveSpawnCountData'), S('one', '_countCurve', {'raw': '0402013c01007f00' + '0' * 104 + '0000803f000000000000003f000000410800000001000000'}), S('one', '_minCount', 1), S('one', '_maxCount', 1), S('b4', '_spawnRate', {'ref': 'one'})]
    E += [S('b4', k, v) for k, v in dict(_lifeSpan=0., _instanceLifeSpan={'raw': f32(SECONDS) + '00000000'}, _locationSpaceFlags=131074, _motionSpaceFlags=131074, _zeroSpaceFlags=8738, _combinedLivenessFlags={'raw': '00000000'}, _spawnStoreUpdateLoadFlags={'raw': '00000000'}, _spawnZeroFlags={'raw': '00000000'}, _updateStoreFlags={'raw': '00000000'}, _updateZeroFlags={'raw': '3b000000'}, _deviceLayers=2111, _spawnLayers=65535).items()]
    E += [S('b2', k, v) for k, v in dict(_loopEnd={'raw': struct.pack('<I', math.ceil(SECONDS * 8192)).hex()}, _hardCullPauseDelay=-1., _cameraCullDistance=-1., _effectViewBounds=0., _effectFlags=2 | 1 << 4).items()]
    E += [dict(op='set_dependency', **{'from': OT, 'name': TEX, 'path': 'textures:/' + TEX + '.igz'}), S('b27', '_imageHandle', {'handle': TEX + '.image'})]
    E += [S(k, '_operatorFlags', 31) for k in ('b17', 'film2')]
    return patch(OUT / 'clone.igz', E, OUT / 'step1.igz')
def sounds(src, dst):
    # one emitter without a picture per mark: one particle that lives until the film ends and then stops its voices
    from bank import BANK, MARKS
    S = lambda o, f, v: dict(op='set', object=o, field=f, value=v); E = []
    d = OUT / 'film.json'; run('runtime', 'dump', src, d); d = json.loads(d.read_text(encoding='utf8')); film = next(o['id'] for o in d['objects'] if o['class'] == 'igVfxOperatorPrimitiveData'); fx = next(o['id'] for o in d['objects'] if o['class'] == 'igVfxEffect')
    for t in MARKS:
        e, l = f'e{t}', f'l{t}'; E += [dict(op='add_object', id=e, copy=film), dict(op='add_object', id=l, **{'class': 'igVfxStackOperatorList'})]
        for k, n in enumerate(('Hold', f'BadApple_{t:02}')):
            o = f'{e}s{k}'; E += [dict(op='add_object', id=o, **{'class': 'CVfxDrawSoundOperator'}), S(o, '_operatorFlags', 31), S(o, '_attackSound', {'handle': f'{BANK}.{n}'}), S(o, '_stopOneShotsOnEnd', 1), S(o, '_primitiveData', {'raw': struct.pack('<II', 0x40 * k | 1, 0).hex()}), dict(op='list_add', object=l, value={'ref': o})]
        # as in the native emitters that only sound; 0x40 bytes per sound
        E += [S(e, k, v) for k, v in dict(_updateStack={'ref': l}, _spawnTime={'raw': struct.pack('<I', t * 8192).hex()}, _instanceLifeSpan={'raw': f32(SECONDS - t) + '00000000'}, _updateZeroFlags={'raw': '02000000'}, _stackPrimitiveFlags=0x80 << 9, _stackPrimitiveFlags2=4, _deviceLayers=191).items()] + [dict(op='list_add', object=fx, value={'ref': e})]
    return patch(src, E, dst)
if __name__ == '__main__':
    run('render', 'vfx-clone', HOST, OUT / 'clone', f'name={NAME}'); (OUT / 'clone.igz').write_bytes(next((OUT / 'clone').rglob(NAME + '.igz')).read_bytes()); main()
    run('render', 'vfx-layout', OUT / 'step1.igz', 0, OUT / 'step2.igz'); M = 'igVfxDrawSpriteOperator_material'; k = 2
    # no haze, no adding: the layer is laid over the scene times 1.25 (p6.a2.final.1), so .8 gives back the film's own greys
    for c, v in (('vfxstandard__additive', 0), ('vfxstandard__enableHaze', 0), ('vfxstandard__particleSaturationMultiplier', .8)): run('render', 'set-const', OUT / f'step{k}.igz', M, c, v, OUT / f'step{k + 1}.igz'); k += 1
    sounds(OUT / f'step{k}.igz', OUT / f'{NAME}.igz'); r = json.loads(run('render', 'vfx-check', OUT / f'{NAME}.igz')); print(r['errors'], r['warnings'], r['issues']); print(json.loads(run('render', 'state', OUT / f'{NAME}.igz', M))['blend'])
