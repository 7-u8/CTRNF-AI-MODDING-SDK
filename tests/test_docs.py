"""The documents are the interface for an AI agent, so every command, path, anchor and function they name must exist."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / n for n in ('CLAUDE.md', 'AGENTS.md', 'README.md')] + [
    p for d in ('skills', 'knowledge', 'workflows', 'setup', 'tools', 'examples') for p in sorted((ROOT / d).rglob('*.md'))]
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
        for m in re.finditer(r'`((?:knowledge|skills|workflows|ctrsdk|tools|templates|schemas|setup|examples|tests|lessons|registry|reports|benchmarks)/[\w./-]*)(?:#([\w-]+))?', t):
            rel, anchor = m.group(1).rstrip('.'), m.group(2)
            f = next((b / rel for b in (ROOT, ROOT / 'knowledge', p.parent) if (b / rel).exists()), None)
            if f is None and not rel.endswith('-'):
                bad.append(f'{name(p)}: {rel}')
            elif f and anchor and f.suffix == '.md':
                heads = [h.lower() for h in re.findall(r'(?m)^#+ +(.+)$', f.read_text(encoding='utf-8'))]
                if not any(h.startswith(anchor.lower()) or re.sub(r'[^\w]+', '-', h).startswith(anchor.lower()) for h in heads):
                    bad.append(f'{name(p)}: {rel}#{anchor}')
    assert not bad, bad


def test_named_functions_exist():
    mods = {f.stem: f.read_text(encoding='utf-8') for f in (ROOT / 'ctrsdk').rglob('*.py')}
    mods.pop('__init__'), mods.pop('config')
    seen, bad = 0, []
    for p, t in TEXT.items():
        for mod, fn in re.findall(r'(?<![\w/])(\w+)\.([a-z_]\w+)(?=[(`\s,;/])', t):
            if mod in mods and fn not in ('py', 'md', 'json', 'hka', 'igz', 'npz', 'pak', 'zip'):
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
    groups = {g for g, _ in have if g in ('geom', 'anim', 'render', 'audio', 'runtime', 'atlas')}
    seen, bad = 0, []
    for p, t in TEXT.items():
        for g, subs in re.findall(r'(?:ctrchar |`)(geom|anim|render|audio|runtime|atlas) ([a-z][\w|-]*)', t):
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
        assert c['status'] in ('game', 'code', 'file', 'exp', 'assume', 'no'), c['id']
        assert c['source'] and all((ROOT / 'knowledge' / s.split('#')[0]).exists() for s in [c['see']] if s), c['id']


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
