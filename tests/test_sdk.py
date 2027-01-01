"""Offline regression tests (no game, no Blender, no Skin Maker): py -m pytest -q tests   (from the SDK root)"""
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'tools'))
import fixtures as F  # noqa: E402
from ctrsdk import audio, install, modzip  # noqa: E402
from ctrsdk.pak import Pak, PakError, sha256, write_entries  # noqa: E402

os.environ['CTRSDK_TEST_ALLOW_RUNNING'] = '1'      # honoured only for archives under the temp folder


class Game(unittest.TestCase):
    """a fake archives folder: update.pak (with a nested driver pak) + update2.pak"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.arc = self.tmp / 'archives'
        self.arc.mkdir()
        self.bk = self.tmp / 'backups'
        inner = F.make_pak([('anims/Drivers/DriverTest.hka', b'H' * 3000), ('sounds/banks/Characters/CHAR_Driv_Test_bank_Lv.igz', b'B' * 100)])
        self.inner = inner
        (self.arc / 'update.pak').write_bytes(F.make_pak([('archives/DriverTest.pak', inner), ('textures/a.igz', b'A' * 5000), ('textures/b.igz', b'b' * 10)]))
        (self.arc / 'update2.pak').write_bytes(F.make_pak([('textures/c.igz', b'C' * 7000)]))

    def mod(self, name, ops):
        return F.make_mod(self.tmp / name, ops)


class TestPak(Game):
    def test_read_extract_nested(self):
        with Pak(self.arc / 'update.pak') as p:
            self.assertEqual(len(p.entries), 3)
            self.assertEqual(p.get('textures/a.igz').read(), b'A' * 5000)
            self.assertEqual(p.get('textures/A.IGZ').fullname, 'full/textures/a.igz')
            q = p.nested(p.get('archives/DriverTest.pak'))
            self.assertEqual(q.get('anims/Drivers/DriverTest.hka').read(), b'H' * 3000)

    def test_write_entries_keeps_others(self):
        p = self.arc / 'update.pak'
        with Pak(p) as a:
            before = {e.path: e.read() for e in a.entries}
            i = a.get('textures/b.igz').index
        write_entries(p, [(i, b'NEW' * 999)])
        with Pak(p) as a:
            self.assertEqual(a.get('textures/b.igz').read(), b'NEW' * 999)
            for k, v in before.items():
                if k != 'textures/b.igz':
                    self.assertEqual(a.get(k).read(), v)

    def test_not_a_pak(self):
        (self.tmp / 'x.pak').write_bytes(b'nope' * 20)
        with self.assertRaises(PakError):
            Pak(self.tmp / 'x.pak')


class TestInstall(Game):
    def test_install_status_restore(self):
        with Pak(self.arc / 'update.pak') as p:
            a0 = p.get('textures/a.igz').read()
        m = self.mod('m.zip', [('update.pak', 'textures/a.igz', a0, b'Z' * 6000), ('update2.pak', 'textures/c.igz', b'C' * 7000, b'c' * 100)])
        self.assertTrue(modzip.validate(m)['ok'])
        plan = install.plan(m, self.arc, self.bk, 'one')
        self.assertEqual([r['state'] for r in plan['entries']], ['will_install', 'will_install'])
        install.install(m, self.arc, self.bk, 'one', log=lambda *a: None)
        self.assertEqual(install.status(self.arc, self.bk, 'one')['counts'], {'ours': 2})
        install.install(m, self.arc, self.bk, 'one', log=lambda *a: None)          # idempotent
        install.restore(self.arc, self.bk, 'one', log=lambda *a: None)
        self.assertEqual(install.status(self.arc, self.bk, 'one')['counts'], {'original': 2})
        with Pak(self.arc / 'update.pak') as p:
            self.assertEqual(p.get('textures/a.igz').read(), a0)

    def test_two_installs_restore_in_any_order(self):
        m1 = self.mod('m1.zip', [('update.pak', 'textures/a.igz', b'A' * 5000, b'1' * 10)])
        m2 = self.mod('m2.zip', [('update.pak', 'textures/b.igz', b'b' * 10, b'2' * 20)])
        install.install(m1, self.arc, self.bk, 'm1', log=lambda *a: None)
        install.install(m2, self.arc, self.bk, 'm2', log=lambda *a: None)
        install.restore(self.arc, self.bk, 'm1', log=lambda *a: None)             # older first: m2 must survive
        with Pak(self.arc / 'update.pak') as p:
            self.assertEqual(p.get('textures/a.igz').read(), b'A' * 5000)
            self.assertEqual(p.get('textures/b.igz').read(), b'2' * 20)
        install.restore(self.arc, self.bk, 'm2', log=lambda *a: None)
        with Pak(self.arc / 'update.pak') as p:
            self.assertEqual(p.get('textures/b.igz').read(), b'b' * 10)

    def test_conflict_refused(self):
        m1 = self.mod('m1.zip', [('update.pak', 'textures/a.igz', b'A' * 5000, b'1' * 10)])
        m2 = self.mod('m2.zip', [('update.pak', 'textures/a.igz', b'A' * 5000, b'2' * 10)])
        install.install(m1, self.arc, self.bk, 'm1', log=lambda *a: None)
        self.assertEqual(install.plan(m2, self.arc, self.bk, 'm2')['conflicts'], 1)
        with self.assertRaises(install.InstallError):
            install.install(m2, self.arc, self.bk, 'm2', log=lambda *a: None)
        with Pak(self.arc / 'update.pak') as p:
            self.assertEqual(p.get('textures/a.igz').read(), b'1' * 10)              # untouched by the refused install

    def test_whole_archive(self):
        """kartcrash.pak gets new files: the archive is replaced as a whole and comes back byte for byte"""
        p, quiet = self.arc / 'kartcrash.pak', lambda *a: None
        old, new = F.make_pak([('vfx/a.igz', b'a' * 50)]), F.make_pak([('vfx/a.igz', b'a' * 50), ('vfx/b.igz', b'b' * 50)])
        p.write_bytes(old)
        m = self.mod('m.zip', [('kartcrash.pak', '', old, new), ('update.pak', 'textures/b.igz', b'b' * 10, b'2' * 20)])
        self.assertTrue(modzip.validate(m)['ok'])
        self.assertEqual(install.plan(m, self.arc, self.bk, 'm')['conflicts'], 0)
        install.install(m, self.arc, self.bk, 'm', log=quiet)
        install.install(m, self.arc, self.bk, 'm', log=quiet)          # idempotent
        self.assertEqual(p.read_bytes(), new)
        self.assertEqual(install.status(self.arc, self.bk, 'm')['counts'], {'ours': 2})
        install.restore(self.arc, self.bk, 'm', log=quiet)
        self.assertEqual(p.read_bytes(), old)
        self.assertEqual(install.status(self.arc, self.bk, 'm')['counts'], {'original': 2})
        # somebody else changed the file: nothing is written
        p.write_bytes(F.make_pak([('vfx/other.igz', b'o')]))
        with self.assertRaises(install.InstallError):
            install.install(m, self.arc, self.bk, 'n', log=quiet)
        with self.assertRaises(modzip.ModError):
            modzip.read(self.mod('bad.zip', [('update.pak', '', old, new)]))

    def test_restore_after_truncation(self):
        """an old-style .bin undo truncates the pak: our original bytes are gone from the file, restore rewrites them"""
        p = self.arc / 'update.pak'
        size0 = p.stat().st_size
        with Pak(p) as a:
            head = open(p, 'rb').read(56 + a.toc_size)
        m = self.mod('m.zip', [('update.pak', 'textures/a.igz', b'A' * 5000, b'1' * 10)])
        install.install(m, self.arc, self.bk, 'm', log=lambda *a: None)
        # simulate a truncating undo of something installed earlier: header back + truncate to the old size,
        # then our install's descriptor is lost too -> entry original again (status says so, restore is a no-op)
        with open(p, 'r+b') as f:
            f.write(head)
            f.truncate(size0)
        self.assertEqual(install.status(self.arc, self.bk, 'm')['counts'], {'original': 1})

    def test_bad_payload_hash(self):
        m = self.mod('m.zip', [('update.pak', 'textures/a.igz', b'A' * 5000, b'1' * 10)])
        import zipfile
        z = zipfile.ZipFile(m)
        meta = json.loads(z.read('mod.json'))
        meta['operations'][0]['patched_sha256'] = '0' * 64
        bad = self.tmp / 'bad.zip'
        with zipfile.ZipFile(bad, 'w') as o:
            o.writestr('mod.json', json.dumps(meta))
            o.writestr('assets/0.bin', b'1' * 10)
        self.assertFalse(modzip.validate(bad)['ok'])
        with self.assertRaises(install.InstallError):
            install.install(bad, self.arc, self.bk, 'bad', log=lambda *a: None)


class TestAudio(unittest.TestCase):
    def test_fsb5(self):
        import numpy as np
        pcm = (np.sin(np.arange(4800) / 10) * 8000).astype('<i2')
        f = audio.Fsb5(F.make_fsb5(pcm, 7, 'hello'))
        self.assertEqual((f.rate, f.frames, f.name, f.codec), (32000, 4800, 'hello', 2))
        self.assertTrue((f.pcm16() == pcm).all())
        self.assertFalse(f.info()['silent'])

    def test_plan_analysis(self):
        ev = dict(Boosting=['a', 'silence', 'b'], PassingRacer=['b', 'c'], ItemUse=['d', 'd'], Positive=['d', 'e'], BigAir=['f'])
        kinds = {i['kind'] for i in audio.analyse_plan(ev)['issues']}
        self.assertTrue({'silent_slot_on_frequent_event', 'shared_with_follow_up', 'single_line_event', 'duplicate_in_event'} <= kinds)
        s = audio.simulate_race(ev, n=200)
        self.assertGreater(s['lines_per_race'], 0)

    def test_family(self):
        self.assertEqual(audio.event_family('VO1_PLR_BigAir_VO'), 'BigAir')
        self.assertEqual(audio.event_family('VO2_NPC_BeenHit_Burned'), 'BeenHit_Burned')


class TestModel(unittest.TestCase):
    def test_glb_inspect_and_bonemap(self):
        import glb_inspect
        import bonemap
        p = F.make_glb(Path(tempfile.mkdtemp()) / 't.glb')
        r = glb_inspect.inspect(p, joints=True)
        self.assertEqual(r['totals']['vertices'], 6)
        self.assertEqual(r['skins'][0]['joints'], 2)
        self.assertAlmostEqual(r['height_y_up'], 1.8, places=3)
        self.assertTrue(any('BLEND' in w for w in r['warnings']))
        self.assertTrue(any('emission' in w for w in r['warnings']))
        m = bonemap.mapping(['mixamorig:Hips', 'mixamorig:Head', 'mixamorig:LeftForeArm', 'bone_LeftClav_04', 'bone_Left_Finger11_08', 'Bip001 R Thigh'])
        self.assertEqual(m['Bone_Pelvis'], 'mixamorig:Hips')
        self.assertEqual(m['Bone_L_Forearm'], 'mixamorig:LeftForeArm')
        self.assertEqual(m['Bone_L_Clavicle'], 'bone_LeftClav_04')
        self.assertEqual(m['Bone_L_Index'], 'bone_Left_Finger11_08')
        self.assertEqual(m['Bone_R_Thigh'], 'Bip001 R Thigh')


class TestFitIO(unittest.TestCase):
    def test_weld_save_load(self):
        import numpy as np
        import fit_character as FC
        P = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], float)
        UV = np.array([[0, 0], [1, 0], [0, 1], [1, 0], [1, 1], [0, 1]], float)
        first, N, T = FC.weld(P, np.tile([0, 0, 1.0], (6, 1)), UV, np.arange(6).reshape(2, 3))
        self.assertEqual(len(first), 4)
        m = dict(P=P[first], N=N, UV=UV[first], T=T, M=np.zeros(2, int), MAT=np.zeros(2, int),
                 W=[{'Bone_Pelvis': 1.0}, {'Bone_Pelvis': .5, 'Bone_Spine1': .5}, {'Bone_Head': 1.0}, {'Bone_Spine1': 1.0}])
        f = Path(tempfile.mkdtemp()) / 'm.npz'
        FC.save(f, m)
        back = FC.load(f)
        self.assertEqual(back['W'][1], {'Bone_Pelvis': .5, 'Bone_Spine1': .5})
        self.assertTrue((back['T'] == T).all())
        g = FC.to_game(np.array([[1.0, 2.0, 3.0]]), '-y')        # Blender facing -Y: character's left (+x) -> game +y
        self.assertEqual(g.tolist(), [[-2.0, 1.0, 3.0]])


class TestCli(Game):
    def run_cli(self, *args):
        r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'ctr.py'), '--json', '--game', str(self.arc), '--backups', str(self.bk)] + list(args),
                           capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return json.loads(r.stdout)

    def test_cli_roundtrip(self):
        self.assertEqual(self.run_cli('pak-list', str(self.arc / 'update.pak'))['count'], 3)
        self.assertEqual(self.run_cli('find', 'hka$', '--deep')['count'], 1)
        m = self.mod('m.zip', [('update.pak', 'textures/a.igz', b'A' * 5000, b'1' * 10)])
        self.assertEqual(self.run_cli('install', str(m), '--name', 'x', '--dry-run')['entries'][0]['state'], 'will_install')
        self.run_cli('install', str(m), '--name', 'x')
        self.assertEqual(self.run_cli('status', '--name', 'x')['counts'], {'ours': 1})
        self.run_cli('restore', '--name', 'x')
        self.assertEqual(self.run_cli('status', '--name', 'x')['counts'], {'original': 1})


# a concrete Windows/MSYS user folder (placeholders like <user> are fine), or any e-mail address
PERSONAL = [r'[A-Za-z]:[\/]+Users[\/]+[A-Za-z0-9._-]+', r'/[a-z]/Users/[A-Za-z0-9._-]+', r'[\w.+-]+@[\w-]+\.(com|net|org|io)\b']
EXTRA = [x for x in os.environ.get('CTRSDK_PRIVATE_NEEDLES', '').split(',') if x]      # your own words to keep out of a release


class TestPortability(unittest.TestCase):
    def test_no_personal_paths(self):
        import re
        rx = [re.compile(r) for r in PERSONAL]
        bad = []
        for f in ROOT.rglob('*'):
            if f.is_file() and f.suffix in ('.py', '.md', '.json', '.txt', '.ps1', '.bat', '.toml', '.yml', '.yaml') and 'work' not in f.parts and f.name != 'local.json':
                t = f.read_text(encoding='utf-8', errors='replace')
                bad += ['%s: %s' % (f.relative_to(ROOT), m.group(0)) for r in rx for m in r.finditer(t)]
                bad += ['%s: private word' % f.relative_to(ROOT) for w in EXTRA if w.lower() in t.lower()]
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
