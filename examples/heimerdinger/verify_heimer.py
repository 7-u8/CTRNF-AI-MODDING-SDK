"""Verify the Heimerdinger package against pristine USA 1.21 entries."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0, os.environ['CTRSDK_ROOT'])
from ctrsdk.audio import Fsb5, bank_events, event_family
from ctrsdk import modzip
from ctrsdk.pak import Pak, sha256
from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin.texcodec import Texture


def contents(pak_data):
    with Pak(pak_data) as pak:
        return {entry.path.lower(): pak.extract(entry) for entry in pak.entries}


def voice_events(files, original, plan):
    samples = {}
    for name, data in files.items():
        match = re.match(r'sound_samples/wavs/vo/([^/]+)/(?:racer/)?(vo_[^/,]+),char_driv_babycrash_bank_lv,', name)
        if match:
            samples.setdefault(match[1], {})[match[2] + '_subsound'] = Fsb5(data).info()
    assert len(samples) == 4 and all(len(group) == 49 for group in samples.values())
    bank_path = 'sounds/banks/characters/char_driv_babycrash_bank_lv.igz'
    source = {event['event']: event for event in bank_events(original[bank_path])}
    events = bank_events(files[bank_path])
    assert len(events) == len(source) == 39
    counts = {}
    for language, group in samples.items():
        active = set()
        for event in events:
            old = source[event['event']]
            assert old['cooldown_s'] == event['cooldown_s'] and len(old['slots']) == len(event['slots'])
            family = event_family(event['event'])
            voices = [group[slot.lower()] for slot in event['slots']]
            assert all(voice['codec'] == 'PCM16' and not voice['silent'] for voice in voices), event
            expected = plan['events'][family]
            if family not in plan['native_sample_events']:
                assert [voice['name'] for voice in voices] == [
                    'heimer_' + expected[i % len(expected)] for i in range(len(voices))], event
            else:
                assert all(voice['name'] == 'heimer_podium' for voice in voices), event
            active.update(voice['md5'] for voice in voices if voice['name'] != 'heimer_podium')
        assert len(active) == 16
        assert all(voice['codec'] == 'PCM16' for voice in group.values())
        counts[language] = {'race_and_selection_recordings': len(active), 'samples': len(group)}
    return counts


def verify(package, game, backups, plan):
    check = modzip.validate(package)
    if not check['ok']:
        raise SystemExit(check)
    manifest = json.loads((backups / 'manifest.json').read_text())
    allowed = re.compile(r'^archives/driverbabycrash(?:_alt_0[123]|_outfit_default_(?:skins(?:_cutscene)?|materials))?\.pak$')
    select = 'octane_ui_custo_ico_char_racer_34'
    changes, lods, albedo_means, audio = {}, {}, {}, {}
    with Pak(game / 'archives' / 'update2.pak') as update:
        gp6 = {e.path: sha256(update.extract(e)) for e in update.entries if 'driverbabycrash_outfit_gp6' in e.path.lower()}
        z, _, operations = modzip.read(package)
        with z:
            for operation in operations:
                name = operation['asset']
                lower = name.lower()
                assert operation['archive'] == 'update2.pak'
                assert allowed.fullmatch(lower) or select in lower, name
                key = operation['archive'] + '|' + name
                entry = manifest['entries'].get(key)
                before = ((backups / entry['original_file']).read_bytes() if entry else
                          update.extract(update.get(name)))
                assert sha256(before) == operation['original_sha256'], name
                after = z.read(operation['payload'])
                if not lower.endswith('.pak'):
                    assert Texture(after).decode()[..., 3].max() == 255
                    changes[name] = 1
                    continue
                old, new = contents(before), contents(after)
                assert old.keys() == new.keys(), name
                changed = {p for p in new if old[p] != new[p]}
                changes[name] = len(changed)
                for path in changed:
                    if re.search(r'/babycrash_lod\d_stripped\.igz$', path):
                        lods[path] = {'bytes': len(new[path]), 'native_bytes': len(old[path])}
                        assert len(new[path]) <= len(old[path]), path
                    elif 'colormap,' in path and 'body_c' in path:
                        pixels = Texture(new[path]).decode()[..., :3]
                        assert np.count_nonzero(pixels) and pixels.max() > 150, path
                        albedo_means[path] = round(float(pixels.mean()), 2)
                if lower == 'archives/driverbabycrash.pak':
                    audio = voice_events(new, old, plan)
                    pajamas = [p for p in new if 'pajamas_victory' in p]
                    assert pajamas and all(new[p] == old[p] for p in pajamas)
    assert len(lods) == 5 and len(albedo_means) == 4 and audio and len(gp6) >= 2
    return dict(lods=lods, albedo_mean=albedo_means, languages=audio, gp6_sha256=gp6, changed_entries=changes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('game', type=Path)
    parser.add_argument('backups', type=Path)
    args = parser.parse_args()
    plan = json.loads(Path(__file__).with_name('voice_plan.json').read_text())
    print(json.dumps(verify(args.package, args.game, args.backups, plan), indent=2))
