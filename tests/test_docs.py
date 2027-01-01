"""The documents are the interface for an AI agent, so every command, path, anchor and function they name must exist."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / n for n in ('CLAUDE.md', 'AGENTS.md', 'README.md')] + [
    p for d in ('skills', 'knowledge', 'workflows', 'setup', 'tools', 'examples', 'docs') for p in sorted((ROOT / d).rglob('*.md'))
    if 'field' not in p.relative_to(ROOT).parts]
TEXT = {p: p.read_text(encoding='utf-8') for p in DOCS}
ALIAS = {'C': 'tools/ctr.py', 'S': 'tools/sm.py'}


def name(p):
    return p.relative_to(ROOT).as_posix()


def commands():
    """(document, script, words) of every command written in the documents."""
    for p, t in TEXT.items():
        for m in re.finditer(r'(?<![\w/])(?:[A-Za-z]\w*/)*(?:ctr|sm|charlab|fit_character|build_character|glb_\w+|bonemap|texture|voice_prep|anim_survey|physscan|pmx_read|bl_\w+|\w+)\.py((?:[ ][^\n`|;)]+)?)', t):
            s = m.group(0).split('.py')[0].strip() + '.py'
            hit = [q for q in ([ROOT / s] if '/' in s else [*(ROOT / 'tools').rglob(s), *(ROOT / 'templates').glob(s)]) if q.is_file()]
            if hit:
                yield p, hit[0], m.group(1).split()
        if 'workflows' in p.parts:
            for m in re.finditer(r'(?m)(?:^|[`;(] ?|-> |then )([CS]) ([a-z][^\n`;)]*)', t):
                yield p, ROOT / ALIAS[m.group(1)], m.group(2).split()


def test_commands_and_flags_exist():
    seen, bad = 0, []
    for p, script, words in commands():
        src = script.read_text(encoding='utf-8')
        subs = set(re.findall(r"add_parser\(\s*'([\w-]+)'", src))
        words = [w.strip('.,:*"\'[]()') for w in words]
        words = [w for w in words if w not in ('--json', '--')]
        if subs and words and re.fullmatch(r'[a-z][a-z-]+', words[0]) and words[0] != 'only' and script.name in ('ctr.py', 'sm.py', 'charlab.py'):
            seen += 1
            if words[0] not in subs:
                bad.append(f'{name(p)}: {script.name} {words[0]}')
        for w in words:
            f = re.match(r'--[a-z][\w-]*', w)
            if f:
                seen += 1
                if f.group(0) not in src and f.group(0) != '--factory-startup':
                    bad.append(f'{name(p)}: {script.name} {f.group(0)}')
    assert seen > 150 and not bad, (seen, bad)


def test_paths_and_anchors_exist():
    bad = []
    for p, t in TEXT.items():
        for m in re.finditer(r'`((?:knowledge|skills|workflows|ctrsdk|tools|templates|schemas|setup|examples|tests|lessons|registry|reports|benchmarks|docs)/[\w./-]*)(?:#([\w-]+))?', t):
            rel, anchor = m.group(1).rstrip('.'), m.group(2)
            f = next((b / rel for b in (ROOT, ROOT / 'knowledge', p.parent) if (b / rel).exists()), None)
            if f is None and not rel.endswith('-'):
                bad.append(f'{name(p)}: {rel}')
            elif f and anchor and f.suffix == '.md':
                heads = [h.lower() for h in re.findall(r'(?m)^#+ +(.+)$', f.read_text(encoding='utf-8'))]
                if not any(h.startswith(anchor.lower()) or re.sub(r'[^\w]+', '-', h).startswith(anchor.lower()) for h in heads):
                    bad.append(f'{name(p)}: {rel}#{anchor}')
        # links and pictures a reader clicks or sees
        heads = {re.sub(r'[^\w -]', '', h.lower()).replace(' ', '-') for h in re.findall(r'(?m)^#+ +(.+)$', t)}
        for link in re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', t):
            to, _, anchor = (link[0] or link[1]).partition('#')
            if '://' not in to and not (p.parent / to).exists() or (not to and anchor not in heads):
                bad.append(f'{name(p)}: link {to}#{anchor}')
    text = ''.join(TEXT.values())
    bad += [f'picture not used: {f.name}' for f in (ROOT / 'docs/images').iterdir() if f.name not in text]
    assert not bad, bad


def test_named_functions_exist():
    mods = {f.stem: f.read_text(encoding='utf-8') for f in (ROOT / 'ctrsdk').rglob('*.py')}
    mods.pop('__init__'), mods.pop('config')
    seen, bad = 0, []
    for p, t in TEXT.items():
        for mod, fn in re.findall(r'(?<![\w/])(\w+)\.([a-z_]\w+)(?=[(`\s,;/])', t):
            if mod in mods and fn not in ('py', 'md', 'json', 'hka', 'igz', 'npz', 'pak', 'zip', 'glb'):
                seen += 1
                if not re.search(r'(?m)^\s*(?:def|class) %s\b|^%s\s*=|import .*\b%s\b' % (fn, fn, fn), mods[mod]):
                    bad.append(f'{name(p)}: {mod}.{fn}')
    assert seen > 40 and not bad, (seen, bad)


def test_engine_commands_exist():
    """engine_commands.json is `ctrchar help` of the engine project, so a renamed command shows up here."""
    have = set()
    for line in json.loads((ROOT / 'knowledge/registry/engine_commands.json').read_text(encoding='utf-8'))['commands']:
        w = line.split()
        have |= {(w[1], s) for s in (w[2] if len(w) > 2 else '').split('|')}
    groups = {g for g, _ in have if g in ('geom', 'anim', 'render', 'audio', 'runtime', 'atlas', 'scout')}
    assert not [f'{name(p)}: {g}' for p, t in TEXT.items() for g in re.findall(r'`ctrchar ([a-z]+)', t) if g not in {h for h, _ in have}]
    seen, bad = 0, []
    for p, t in TEXT.items():
        for g, subs in re.findall(r'(?:ctrchar |`)(geom|anim|render|audio|runtime|atlas|scout) ([a-z][\w|-]*)', t):
            for s in subs.split('|'):
                seen += 1
                if g in groups and (g, s) not in have:
                    bad.append(f'{name(p)}: {g} {s}')
    assert seen > 40 and not bad, (seen, bad)


def test_claims_are_well_formed():
    claims = json.loads((ROOT / 'knowledge/claims.json').read_text(encoding='utf-8'))
    claims = claims['claims'] if isinstance(claims, dict) else claims
    ids = [c['id'] for c in claims]
    assert len(ids) == len(set(ids))
    for c in claims:
        assert c['status'] in ('game', 'exec', 'code', 'file', 'exp', 'assume', 'no'), c['id']
        assert c['source'] and all((ROOT / 'knowledge' / s.split('#')[0]).exists() for s in [c['see']] if s), c['id']


def test_engine_findings():
    """The registry is searched by agents: every row usable, every id the documents name findable, no prediction for a test nobody played."""
    rows = json.loads((ROOT / 'knowledge/registry/engine_findings.json').read_text(encoding='utf-8'))['findings']
    ids = [r['id'] for r in rows]
    assert len(ids) == len(set(ids)) > 400
    for r in rows:
        assert r['level'] in ('game', 'exec', 'code', 'file', 'exp', 'assume') and r['claim'] and (ROOT / 'knowledge' / r['see']).is_file(), r['id']
        assert '.predict.' not in r['id'] and not re.search(r'[A-Z]:[\\\\/]Users', r['claim']), r['id']
    claims = json.loads((ROOT / 'knowledge/claims.json').read_text(encoding='utf-8'))['claims']
    level = {r['id']: r['level'] for r in rows}
    rx = r'(?<![\w.])(?:(?:a[1-5]|m)\.[a-z][a-z\d_]*\.[a-z\d_]+|p(?:[5-9]|1[0-4])\.(?:a\d|[mbls])\.[a-z\d_]+(?:\.[a-z\d_]+)?|pw\.[a-z]+\.[a-z\d_-]+)(?:\.[a-z\d_-]+)?(?![\w*])'
    named = [(c['id'], i) for c in claims for i in re.findall(rx, c['source'])] + [(name(p), i) for p, t in TEXT.items() for i in re.findall(rx, t)]
    lost = [(w, i) for w, i in named if not any(j == i or j.startswith(i + '.') for j in ids)]
    assert len(named) > 60 and not lost, lost
    # a claim says "executed" only when a finding behind it was
    weak = [c['id'] for c in claims if c['status'] == 'exec' and not any(level.get(i) == 'exec' for i in re.findall(rx, c['source']))]
    assert not weak, weak
    index = TEXT[ROOT / 'knowledge/engine.md'].split('## Where to look')[1]
    prefixes = re.findall(r'`((?:a[1-5]|p(?:[5-9]|1[0-4])|m|runtime|pw)\.[\w.]*)`', index)
    assert not [x for x in prefixes if not any(i.startswith(x) for i in ids)]
    assert not [i for i in ids if not any(i.startswith(x) for x in prefixes)], [i for i in ids if not any(i.startswith(x) for x in prefixes)]


def test_readme_counts_are_right():
    t = TEXT[ROOT / 'README.md']
    reg = ROOT / 'knowledge/registry'
    rows = lambda f, k: len(json.loads(f.read_text(encoding='utf-8'))[k])
    assert f"{rows(ROOT / 'knowledge/claims.json', 'claims')} checked claims" in t
    assert f"{rows(reg / 'engine_findings.json', 'findings')} engine findings with level, {rows(reg / 'engine_commands.json', 'commands')} engine commands" in t
    assert f"{len(list((ROOT / 'knowledge/lessons').glob('*.md')))} write-ups" in t
    assert f"## Skills ({len(list((ROOT / 'skills').glob('*/SKILL.md')))})" in t
    assert t.split('Version ')[1].startswith((ROOT / 'VERSION').read_text().strip() + '.')


def test_every_tool_and_skill_is_listed():
    listed = TEXT[ROOT / 'tools/README.md']
    tools = [f for f in (ROOT / 'tools').rglob('*.py') if 'charlab' not in f.relative_to(ROOT / 'tools').parts[:-1] and f.name not in ('__init__.py', 'bl_common.py')]
    assert not [name(f) for f in tools if f.name not in listed]
    index = TEXT[ROOT / 'skills/README.md']
    assert not [d.name for d in (ROOT / 'skills').iterdir() if (d / 'SKILL.md').is_file() and d.name + '/SKILL.md' not in index]


def test_generated_skills_are_current(tmp_path):
    """Skills are edited in the table of _gen_skills.py; a hand edit of a generated file would be lost."""
    code = "import sys; sys.path.insert(0, r'%s'); import _gen_skills as g; from pathlib import Path; g.HERE = Path(r'%s'); g.main()" % (ROOT / 'skills', tmp_path)
    subprocess.run([sys.executable, '-B', '-c', code], check=True, capture_output=True)
    made = list(tmp_path.glob('*/SKILL.md'))
    assert len(made) > 20
    assert not [d.parent.name for d in made if d.read_text(encoding='utf-8') != (ROOT / 'skills' / d.parent.name / 'SKILL.md').read_text(encoding='utf-8')]
