"""Copies what the engine project knows into the SDK: every finding and every command, one per line.
    py tools/engine_sync.py <engine folder> [--ctrchar <exe>]
Writes knowledge/registry/engine_findings.json and engine_commands.json. Predictions for tests a player has not done yet stay out."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / 'knowledge/registry'
LEVEL = {'runtime-verified': 'game', 'executable-verified': 'code', 'offline-verified': 'file', 'experimental': 'exp', 'unresolved': 'assume'}
# The engine project marks "read" and "executed beside our copy" both as executable-verified. These were executed (evidence read one by one).
EXEC = set('''p8.m.scale.1 p9.a1.curve p8.a2.build.alpha p8.a2.build.tangent p9.a2.normalmap p9.a2.shade p9.a2.skin p9.a3.mem.1 p9.m.attach.2 p9.m.attach.5 p9.m.snd.3 p9.m.snd.5 p9.m.snd.7
p9.m.sound.group p9.m.vfx.1 p9.m.vfx.2 p9.m.vfx.3 p9.m.vfx.4 p9.m.vfx.5 p9.m.vfx.6 p9.m.vfx.9 p9.m.vfx.10 p9.m.vfx.11 p9.m.vfx.12 p9.m.vfx.13 p9.m.vfx.15 p9.m.vfx.16
p9.m.event.1 p9.m.event.4 p9.m.drive.1 p9.m.drive.2 p9.m.irid.1 p9.m.tex.sampler p9.m.lod.race p9.m.bounds p9.m.bounds.reset p9.m.model.d8 p9.m.state.regs p9.m.state.depth
p9.m.graph.machine p9.m.mat.anim p9.m.sim.joined p11.b.hk.jiggler_sim p11.b.hk.signatures p12.s.hk.lookat p12.s.hk.twist p13.s.expr p13.s.expr.trap p13.s.expr.modes p13.s.bind p13.s.damping p13.s.events
p13.s.springs p13.s.look p13.s.handik p13.s.chain p13.s.yaw'''.split())
# about one installation or its owner, not about the game
PRIVATE = {'a5.pak.2', 'a5.scope.1', 'm.budget.1', 'p6.m.unrecorded', 'p5.a1.quality'}
WORDS = [(' (past SDK outputs; KUROBOSHI is the installed one)', ' (past SDK outputs)'), ('= installed mods', '= from mods'), (', not installed.', '.'), ('the user', 'the player')]
SEE = [(r'pw\.', 'kart_looks.md'), (r'p1[123]\.', 'unused_engine_parts.md'), (r'p14\.', 'native_tools.md'),
       (r'p9\.m\.sim|p9\.a2\.exec|p8\.a3\.(geom|tex|pkg)|p9\.a2\.tex\.parity|a4\.(perf|engine|catalog)', 'engine.md'),
       (r'm\.(g1|g2|lab)|a3\.lab|a1\.lab|a2\.lab', 'lessons/engine_groups.md'),
       (r'a4\.(ui|loc)', 'architecture.md'), (r'a4\.|p5\.a3|p[89]\.a3\.audio|p6\.a3\.voice|p9\.m\.(snd|sound)', 'audio.md'),
       (r'a1\.(bone|lod|rig|budget)|a2\.(physics|face|copies|disk|limit)', 'architecture.md'),
       (r'a1\.bounds|a2\.(behavior|vars|damage|writers|modifier|pinstripe|fix|reflect)', 'character_rules.md'),
       (r'a[126]\.|a3\.(tex|mat|shader)|a5\.(pak|morph)|m\.|p8\.a1\.(splines|encoder|names)|p9\.a1\.(rebuild|encodesize)|p9\.a3\.(model|fields)|p9\.m\.(schema|fields)|p9\.a2\.tex', 'formats.md'),
       (r'a3\.', 'character_rules.md'), (r'a5\.|runtime\.|p6\.(a1|a3|m)|p[89]\.a3|p9\.m\.(frame|res|entity|wheel|faction|roster|lod)|p5\.m', 'architecture.md'),
       (r'', 'character_rules.md')]


def findings(engine):
    rows = []
    for f in sorted((engine / 'workspaces').glob('*/findings.json')) + [engine / 'kb/master_findings.json']:
        for r in json.loads(f.read_text(encoding='utf-8')):
            if '.predict.' in r['id'] or r['status'] == 'superseded' or r['id'] in PRIVATE:
                continue
            level = 'exec' if r['id'] in EXEC or r.get('executed') else LEVEL[r['status']]
            claim = ' '.join(r['claim'].split())
            for old, new in WORDS:
                claim = claim.replace(old, new)
            rows.append({'id': r['id'], 'level': level, 'see': next(s for x, s in SEE if re.match(x, r['id'])), 'claim': claim})
    lost = EXEC - {r['id'] for r in rows}
    if lost:
        raise SystemExit('no such finding any more: ' + ' '.join(sorted(lost)))
    return sorted(rows, key=lambda r: r['id'])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('engine', type=Path)
    ap.add_argument('--ctrchar')
    a = ap.parse_args()
    from ctrsdk import config
    exe = a.ctrchar or config.load().get('ctrchar')
    rows = findings(a.engine)
    text = '{"levels": "game, exec, code, file, exp, assume: knowledge/README.md", "findings": [\n%s\n]}\n' % ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows)
    help_ = json.loads(subprocess.run([exe, 'help'], check=True, capture_output=True, text=True, encoding='utf-8').stdout) if exe else None
    (OUT / 'engine_findings.json').write_text(text, encoding='utf-8', newline='\n')
    if help_:
        (OUT / 'engine_commands.json').write_text(json.dumps(help_, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'findings': len(rows), 'commands': len(help_['commands']) if help_ else 'ctrchar is not configured: left as they were'}))


if __name__ == '__main__':
    main()
