"""CTRNF AI MODDING SDK — main command line. Every command prints JSON with --json (default for agents: always pass it).

  py tools/ctr.py doctor                         environment check (python modules, ffmpeg, blender, Skin Maker, config)
  py tools/ctr.py init --game <dir> [--skinmaker <dir>] [--blender <exe>] [--ctrchar <exe>] [--backups <dir>]
  py tools/ctr.py discover [roots...]            find game folders (archives/update.pak)
  py tools/ctr.py identify [--game <dir>]        title id, region, version, changelist, leftovers of older mods
  py tools/ctr.py pak-info <pak>                 header facts
  py tools/ctr.py pak-list <pak> [regex] [--nested <entry regex>]
  py tools/ctr.py pak-extract <pak> <regex> <out dir> [--nested <entry regex>]
  py tools/ctr.py find <regex> [--paks update.pak,update2.pak] [--deep]    search entries (deep = inside nested paks)
  py tools/ctr.py lookup <driver>                every file of one driver (LODs, textures, materials, skins, banks, anims, icons)
  py tools/ctr.py drivers                        driver keys present in update/update2
  py tools/ctr.py voice-bank <driver>            events -> slots -> recordings, duplicates, silent slots, cooldowns
  py tools/ctr.py voice-export <driver> <out dir> [--lang English]   the driver's lines: native ones as .mp3 (unchanged MPEG), replaced ones as .wav
  py tools/ctr.py voice-plan <plan.json>         check + simulate an event plan {event: [clip ids]}
  py tools/ctr.py mod-validate <mod.zip>
  py tools/ctr.py install <mod.zip> --name <install name> [--dry-run]
  py tools/ctr.py restore --name <install name>
  py tools/ctr.py status --name <install name> | backups | conflicts
"""
import argparse
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ctrsdk import audio, config, game, install, modzip  # noqa: E402
from ctrsdk.pak import Pak, PakError, archives_dir  # noqa: E402

OUT_JSON = False


def emit(obj, text=None):
    if OUT_JSON:
        print(json.dumps(obj, indent=1, default=str, ensure_ascii=False))
    else:
        print(text if text is not None else json.dumps(obj, indent=1, default=str, ensure_ascii=False))


def arcs(a):
    cfg = config.load()
    g = a.game or cfg.get('game_dir')
    if not g:
        raise SystemExit('no game folder: pass --game <dir> or run: py tools/ctr.py init --game <dir>')
    return archives_dir(g)


def open_target(pak_path, nested_rx):
    p = Pak(pak_path)
    if not nested_rx:
        return p
    hits = p.find(nested_rx)
    if len(hits) != 1:
        raise SystemExit('nested regex matched %d entries: %s' % (len(hits), [e.path for e in hits[:10]]))
    return p.nested(hits[0])


# ------------------------------------------------------------------ environment
def cmd_doctor(a):
    import importlib
    import platform
    cfg = config.load()
    mods = {}
    for m in ('numpy', 'scipy', 'PIL'):
        try:
            mods[m] = getattr(importlib.import_module(m), '__version__', 'ok')
        except Exception as e:
            mods[m] = 'MISSING (%s)' % e.__class__.__name__
    sm = config.skinmaker_path(cfg)
    rep = dict(python=platform.python_version(), modules=mods, ffmpeg=cfg.get('ffmpeg'), blender=cfg.get('blender'), ctrchar=cfg.get('ctrchar'),
               skinmaker=str(sm) if sm else None, game_dir=cfg.get('game_dir'), backups_dir=cfg.get('backups_dir'),
               config_file=str(config.LOCAL) if config.LOCAL.exists() else None, problems=[])
    if sys.version_info < (3, 10):
        rep['problems'].append('Python 3.10+ needed')
    rep['problems'] += ['python module %s missing: py -m pip install -r setup/requirements.txt' % k for k, v in mods.items() if v.startswith('MISSING')]
    if not rep['ffmpeg']:
        rep['problems'].append('ffmpeg not found (voice conversion): install it and put it on PATH or init --ffmpeg')
    if not rep['blender']:
        rep['problems'].append('Blender not found (model work): init --blender <path to blender.exe>')
    if not sm:
        rep['problems'].append('Skin Maker not configured: model/texture/icon/voice WRITING tools are disabled (inspection, install, restore still work)')
    if not rep['game_dir']:
        rep['problems'].append('no game folder configured: init --game <dir>')
    else:
        g = game.identify(rep['game_dir'])
        rep['game'] = {k: g.get(k) for k in ('title_id', 'region', 'app_ver', 'changelist', 'paks')}
        rep['problems'] += g['warnings']
    emit(rep)


def cmd_init(a):
    cfg = config.load()
    if a.game:
        g = game.identify(a.game)
        if not g.get('paks'):
            raise SystemExit('not a game folder: %s (%s)' % (a.game, g['warnings']))
        cfg['game_dir'] = g['game_dir']
    for k in ('skinmaker', 'blender', 'ffmpeg', 'ctrchar', 'backups'):
        v = getattr(a, k)
        if v:
            cfg[{'skinmaker': 'skinmaker_dir', 'backups': 'backups_dir'}.get(k, k)] = str(Path(v).resolve())
    if a.skinmaker and not config.skinmaker_path(cfg):
        raise SystemExit('no ctrskin/model.py under %s' % a.skinmaker)
    emit(dict(saved=str(config.save(cfg)), config=cfg))


def cmd_discover(a):
    emit(dict(found=game.discover(a.roots or None, depth=a.depth)))


def cmd_identify(a):
    g = a.game or config.load().get('game_dir')
    if not g:
        raise SystemExit('pass --game')
    emit(game.identify(g))


# ------------------------------------------------------------------ archives
def cmd_pak_info(a):
    with Pak(a.pak) as p:
        emit(p.info())


def cmd_pak_list(a):
    p = open_target(a.pak, a.nested)
    rows = [e.as_dict() for e in (p.find(a.regex) if a.regex else p.entries)]
    emit(dict(pak=p.name, count=len(rows), entries=rows[:a.limit]), '\n'.join('%9d  %s' % (r['size'], r['path']) for r in rows[:a.limit]))


def safe_name(path):
    return re.sub(r'[<>:"|?*`!@,{}]', '_', path)


def cmd_pak_extract(a):
    p = open_target(a.pak, a.nested)
    out = Path(a.out)
    hits = p.find(a.regex)
    for e in hits:
        f = out / safe_name(e.path)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(e.read())
    emit(dict(extracted=len(hits), out=str(out), entries=[e.path for e in hits[:200]]))


def cmd_find(a):
    A = arcs(a)
    names = a.paks.split(',') if a.paks else ['update.pak', 'update2.pak']
    rx = re.compile(a.regex, re.I)
    hits = []
    for n in names:
        with Pak(A / n) as p:
            for e in p.entries:
                if rx.search(e.path):
                    hits.append(dict(pak=n, nested=None, path=e.path, size=e.size))
                if a.deep and e.path.lower().endswith('.pak'):
                    try:
                        q = p.nested(e)
                    except PakError:
                        continue
                    hits += [dict(pak=n, nested=e.path, path=x.path, size=x.size) for x in q.entries if rx.search(x.path)]
    emit(dict(count=len(hits), hits=hits[:a.limit]))


KINDS = [('lod_model', r'_lod_?\d_stripped\.igz$|/models?/.*\.igz$'), ('anim', r'\.hka$'), ('voice_bank', r'^sounds/banks/'),
         ('voice_sample', r'^sound_samples/'), ('material', r'^materialinstances/'), ('icon', r'octane_ui_(custo_ico_char|hud_racerportrait|minimaps_portrait)'),
         ('texture', r'^textures/'), ('behavior', r'^behavior'), ('character_data', r'^characters/'), ('package', r'^packages/'), ('vfx', r'^vfx/')]


def kind_of(path):
    for k, rx in KINDS:
        if re.search(rx, path, re.I):
            return k
    return 'other'


def driver_paks(A, drv):
    rx = re.compile(r'^archives/driver%s(_|\.pak$)' % re.escape(drv), re.I)
    out = []
    for n in ('update.pak', 'update2.pak'):
        with Pak(A / n) as p:
            out += [(n, e.path) for e in p.entries if rx.search(e.path)]
    for f in sorted(A.glob('*driver%s*.pak' % drv)):
        out.append((f.name, None))
    return out


def cmd_lookup(a):
    A = arcs(a)
    drv = a.driver.lower()
    rep = dict(driver=drv, containers=[], summary={}, notes=[])
    seen = defaultdict(list)
    for top, nested in driver_paks(A, drv):
        with Pak(A / top) as p:
            q = p.nested(p.get(nested)) if nested else p
            kinds = Counter()
            files = defaultdict(list)
            for e in q.entries:
                k = kind_of(e.path)
                kinds[k] += 1
                if k != 'voice_sample' and k != 'vfx':
                    files[k].append(e.path)
                seen[e.path].append('%s>%s' % (top, nested or ''))
            rep['containers'].append(dict(top=top, nested=nested, entries=len(q.entries), kinds=dict(kinds),
                                          files={k: v[:40] for k, v in files.items()}))
    m = re.compile(r'outfit_(.+?)_(skins|materials?|cutscene_skins|audio)\.pak$', re.I)
    rep['outfits'] = sorted({m.search(c['nested'] or c['top']).group(1) for c in rep['containers'] if m.search(c['nested'] or c['top'])})
    rep['summary'] = dict(containers=len(rep['containers']), shared_paths=sum(len(v) > 1 for v in seen.values()))
    if not rep['containers']:
        rep['notes'].append('no archives/driver%s* found: run `drivers` for the keys (files use short codes: KKG = Koala Kong, BAL = Lab Assistant, …)' % drv)
    rep['notes'].append('the same path in several containers is normal (copies per outfit/region): a replacement must write ALL copies, '
                        'and recolour outfits (Alt_0N) that reuse the default mesh show the new model too')
    emit(rep)


def cmd_drivers(a):
    A = arcs(a)
    keys = Counter()
    for n in ('update.pak', 'update2.pak'):
        with Pak(A / n) as p:
            for e in p.find(r'^archives/driver[a-z0-9]+'):
                keys[re.match(r'archives/driver([a-z0-9]+?)(_|\.pak)', e.path.lower()).group(1)] += 1
    emit(dict(count=len(keys), drivers=dict(sorted(keys.items()))))


# ------------------------------------------------------------------ voices
def driver_containers(A, drv):
    for top, nested in driver_paks(A, drv):
        with Pak(A / top) as p:
            yield top, nested, (p.nested(p.get(nested)) if nested else Pak(A / top))


def find_bank(A, drv):
    banks = []
    for top, nested, q in driver_containers(A, drv):
        for e in q.find(r'^sounds/banks/characters/char_driv_%s_bank_lv\.igz$' % drv):
            banks.append((top, nested, e.read()))
    with Pak(A / 'update2.pak') as p:          # a loose copy may also exist at top level of update2 (Skin Maker writes it)
        for e in p.find(r'(^|/)char_driv_%s_bank_lv\.igz$' % drv):
            banks.append(('update2.pak', None, e.read()))
    return banks


def cmd_voice_bank(a):
    A = arcs(a)
    drv = a.driver.lower()
    banks = find_bank(A, drv)
    if not banks:
        raise SystemExit('no voice bank for %s' % drv)
    distinct = {b[2] for b in banks}
    # update2 copies are the newer bank (USA 1.21 Liz: 41 events vs 39 in update.pak's DriverLiz.pak); analyse the newest
    banks.sort(key=lambda b: (b[0] != 'update2.pak', b[1] is not None))
    ev = audio.bank_events(banks[0][2])
    copies = [dict(top=t, nested=n, bytes=len(b), events=len(audio.bank_events(b))) for t, n, b in banks]
    samples = {}
    for top, nested, q in driver_containers(A, drv):
        for e in q.find(r'^sound_samples/.*/(english|vo/en)[^/]*/.*vo_%s_race_' % drv) or q.find(r'^sound_samples/.*vo_%s_race_' % drv):
            k = re.search(r'(vo_%s_race_[a-z_]+_\d\d)' % drv, e.path, re.I).group(1).lower() + '_subsound'
            if k not in samples:
                try:
                    samples[k] = audio.Fsb5(e.read()).info()
                except ValueError:
                    pass
    fams = defaultdict(list)
    rows = []
    for x in ev:
        rec = []
        for s in x['slots']:
            i = samples.get(s.lower())
            rec.append(('(silent)' if i['silent'] else '%s/%s' % (i['name'], i['md5'][:6])) if i else '?' + s)
        rows.append(dict(event=x['event'], cooldown_s=x['cooldown_s'], slots=x['slots'], recordings=rec, distinct=len(set(rec))))
        fams[audio.event_family(x['event'])] = rec
    plan = {k: [r if r != '(silent)' else 'silence' for r in v] for k, v in fams.items()}
    rep = dict(driver=drv, analysed=copies[0], bank_copies=copies, distinct_bank_versions=len(distinct), events=rows,
               analysis=audio.analyse_plan(plan), simulation=audio.simulate_race(plan, n=a.runs))
    if len({c['events'] for c in copies}) == 1 and len(distinct) > 1:
        rep['warning'] = 'bank copies with the same events hold different bytes: a copy was probably not replaced (half-installed mod?)'
    rep['note'] = 'a voice replacement must write EVERY bank copy and every language sample copy'
    emit(rep)


def cmd_voice_export(a):
    A = arcs(a)
    drv = a.driver.lower()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    done, rows = set(), []
    for top, nested, q in driver_containers(A, drv):
        for e in q.find(r'^sound_samples/.*%s.*vo_%s_' % (a.lang, drv)):
            k = re.search(r'(vo_%s_[a-z0-9_]+?),' % drv, e.path, re.I)
            k = k.group(1) if k else safe_name(e.path)[-60:]
            if k in done:
                continue
            done.add(k)
            try:
                f = audio.Fsb5(e.read())
                if f.codec == 11:                   # native lines are MPEG frames inside FSB5: written as .mp3 as they are
                    (out / (k + '.mp3')).write_bytes(f.payload)
                    rows.append(dict(file=k + '.mp3', **f.info()))
                else:
                    audio.write_wav(out / (k + '.wav'), f.pcm16(), f.rate)
                    rows.append(dict(file=k + '.wav', **f.info()))
            except ValueError as ex:
                rows.append(dict(file=k, error=str(ex)))
    emit(dict(exported=sum('error' not in r for r in rows), failed=sum('error' in r for r in rows), out=str(out), samples=rows))


def cmd_voice_plan(a):
    plan = json.loads(Path(a.plan).read_text(encoding='utf-8'))
    ev = plan.get('events', plan)
    emit(dict(analysis=audio.analyse_plan(ev), simulation=audio.simulate_race(ev, n=a.runs)))


# ------------------------------------------------------------------ install
def backups_dir(a):
    return a.backups or config.load()['backups_dir']


def cmd_mod_validate(a):
    rep = modzip.validate(a.mod)
    if a.game or config.load().get('game_dir'):
        A = arcs(a)
        rep['against_game'] = install.plan(a.mod, A, backups_dir(a), a.name or '__check__')
    emit(rep)


def cmd_install(a):
    A = arcs(a)
    if a.dry_run:
        emit(install.plan(a.mod, A, backups_dir(a), a.name))
        return
    emit(install.install(a.mod, A, backups_dir(a), a.name, log=lambda *x: print(*x, file=sys.stderr)))


def cmd_restore(a):
    emit(install.restore(arcs(a), backups_dir(a), a.name, log=lambda *x: print(*x, file=sys.stderr)))


def cmd_status(a):
    emit(install.status(arcs(a), backups_dir(a), a.name))


def cmd_backups(a):
    emit(dict(backups_dir=backups_dir(a), installs=install.list_backups(backups_dir(a))))


def cmd_conflicts(a):
    emit(dict(shared_entries=install.conflicts(backups_dir(a))))


def main(argv=None):
    global OUT_JSON
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--game')
    ap.add_argument('--backups')
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('doctor'); s.set_defaults(f=cmd_doctor)
    s = sp.add_parser('init'); s.set_defaults(f=cmd_init)
    for k in ('skinmaker', 'blender', 'ffmpeg', 'ctrchar'):
        s.add_argument('--' + k)
    s = sp.add_parser('discover'); s.add_argument('roots', nargs='*'); s.add_argument('--depth', type=int, default=5); s.set_defaults(f=cmd_discover)
    s = sp.add_parser('identify'); s.set_defaults(f=cmd_identify)
    s = sp.add_parser('pak-info'); s.add_argument('pak'); s.set_defaults(f=cmd_pak_info)
    s = sp.add_parser('pak-list'); s.add_argument('pak'); s.add_argument('regex', nargs='?'); s.add_argument('--nested'); s.add_argument('--limit', type=int, default=500); s.set_defaults(f=cmd_pak_list)
    s = sp.add_parser('pak-extract'); s.add_argument('pak'); s.add_argument('regex'); s.add_argument('out'); s.add_argument('--nested'); s.set_defaults(f=cmd_pak_extract)
    s = sp.add_parser('find'); s.add_argument('regex'); s.add_argument('--paks'); s.add_argument('--deep', action='store_true'); s.add_argument('--limit', type=int, default=300); s.set_defaults(f=cmd_find)
    s = sp.add_parser('lookup'); s.add_argument('driver'); s.set_defaults(f=cmd_lookup)
    s = sp.add_parser('drivers'); s.set_defaults(f=cmd_drivers)
    s = sp.add_parser('voice-bank'); s.add_argument('driver'); s.add_argument('--runs', type=int, default=1500); s.set_defaults(f=cmd_voice_bank)
    s = sp.add_parser('voice-export'); s.add_argument('driver'); s.add_argument('out'); s.add_argument('--lang', default='English'); s.set_defaults(f=cmd_voice_export)
    s = sp.add_parser('voice-plan'); s.add_argument('plan'); s.add_argument('--runs', type=int, default=3000); s.set_defaults(f=cmd_voice_plan)
    s = sp.add_parser('mod-validate'); s.add_argument('mod'); s.add_argument('--name'); s.set_defaults(f=cmd_mod_validate)
    s = sp.add_parser('install'); s.add_argument('mod'); s.add_argument('--name', required=True); s.add_argument('--dry-run', action='store_true'); s.set_defaults(f=cmd_install)
    s = sp.add_parser('restore'); s.add_argument('--name', required=True); s.set_defaults(f=cmd_restore)
    s = sp.add_parser('status'); s.add_argument('--name', required=True); s.set_defaults(f=cmd_status)
    s = sp.add_parser('backups'); s.set_defaults(f=cmd_backups)
    s = sp.add_parser('conflicts'); s.set_defaults(f=cmd_conflicts)
    for sub in sp.choices.values():          # global options are accepted after the command too (init --game <dir>)
        for opt in ('--json', '--game', '--backups'):
            if opt == '--json':
                sub.add_argument(opt, action='store_true', default=argparse.SUPPRESS)
            else:
                sub.add_argument(opt, default=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    OUT_JSON = a.json
    try:
        a.f(a)
    except (install.InstallError, OSError, ValueError, zipfile.BadZipFile) as e:          # PakError, IgzError and ModError are ValueErrors
        emit(dict(error=str(e), kind=e.__class__.__name__))
        sys.exit(2)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
