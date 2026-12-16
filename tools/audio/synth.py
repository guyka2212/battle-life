"""Battle Life sound synthesiser. Every sound in the game is made here from scratch (no samples).

    python tools/audio/synth.py                 # write all WAVs + manifest to Assets/_BattleLife/Audio
    python tools/audio/synth.py --only wpn_rifle # just the keys starting with this
    python tools/audio/synth.py --out DIR       # somewhere else (the determinism test uses this)

Output: 48 kHz 16-bit mono WAV, <Group>/<key>_<NN>.wav, plus manifest.json (key -> files and
sha256) that the Unity bank builder and the EditMode tests read. Each file is seeded from its
own name, so regenerating gives identical bytes and adding a sound never changes the others.
"""
import argparse
import functools
import hashlib
import json
import os
import sys
import zlib

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recipes as R  # noqa: E402
from dsp import SR  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEFAULT_OUT = os.path.join(ROOT, 'Assets', '_BattleLife', 'Audio')
VERSION = 1


def registry():
    """(group, key, variations, fn) for every sound."""
    p = functools.partial
    reg = []
    for c in R.CLASSES:
        reg += [
            ('Weapons', f'wpn_{c}_fire', 4, p(R.gun_fire, cls=c)),
            ('Weapons', f'wpn_{c}_tail', 3, p(R.gun_tail, cls=c)),
            ('Weapons', f'wpn_{c}_dry', 2, p(R.dry_fire, cls=c)),
            ('Weapons', f'wpn_{c}_magout', 2, p(R.mag_out, cls=c)),
            ('Weapons', f'wpn_{c}_magin', 2, p(R.mag_in, cls=c)),
            ('Weapons', f'wpn_{c}_bolt', 2, p(R.bolt, cls=c)),
            ('Weapons', f'wpn_{c}_equip', 2, p(R.equip, cls=c)),
        ]
    reg += [
        ('Impacts', 'imp_concrete', 4, R.imp_concrete),
        ('Impacts', 'imp_metal', 4, R.imp_metal),
        ('Impacts', 'imp_dirt', 4, R.imp_dirt),
        ('Impacts', 'imp_wood', 4, R.imp_wood),
        ('Impacts', 'hit_flesh', 4, R.hit_flesh),
        ('Impacts', 'hit_flesh_player', 3, p(R.hit_flesh, heavy=True)),
        ('UI', 'ui_headshot', 2, R.hit_head),
        ('UI', 'ui_hitmarker', 3, R.hitmarker),
        ('UI', 'ui_kill', 2, R.kill_confirm),
    ]
    for s in ('concrete', 'metal', 'dirt', 'grass'):
        reg.append(('Player', f'step_{s}', 5, p(R.step, surface=s)))
    reg += [
        ('Player', 'ply_jump', 2, R.jump),
        ('Player', 'ply_land', 3, R.land),
        ('Player', 'ply_slide_loop', 1, R.slide_loop),
        ('Player', 'ply_roll', 2, R.roll),
        ('Player', 'ply_tp_charge', 2, R.tp_charge),
        ('Player', 'ply_tp_whoosh', 3, R.tp_whoosh),
        ('Player', 'ply_hurt', 4, R.hurt),
        ('Player', 'ply_heartbeat_loop', 1, R.heartbeat),
        ('Player', 'ply_death', 2, R.death),
    ]
    for z in ('walker', 'runner', 'tank'):
        reg += [
            ('Zombies', f'zmb_{z}_idle', 5, p(R.z_idle, zt=z)),
            ('Zombies', f'zmb_{z}_pain', 3, p(R.z_pain, zt=z)),
            ('Zombies', f'zmb_{z}_death', 2, p(R.z_death, zt=z)),
        ]
    reg += [
        ('Zombies', 'zmb_swipe', 3, R.z_swipe),
        ('Zombies', 'zmb_step', 5, R.z_step),
        ('Zombies', 'zmb_tank_step', 3, p(R.z_step, heavy=True)),
        ('UI', 'ui_hover', 2, R.ui_hover),
        ('UI', 'ui_click', 2, R.ui_click),
        ('UI', 'ui_purchase', 2, R.ui_purchase),
        ('UI', 'ui_error', 1, R.ui_error),
        ('UI', 'ui_levelup', 1, R.ui_levelup),
        ('UI', 'ui_wave_start', 1, R.ui_wave_start),
        ('UI', 'ui_wave_clear', 1, R.ui_wave_clear),
        ('UI', 'ui_zone_warning', 1, R.ui_zone_warning),
        ('UI', 'ui_cashout', 1, R.ui_cashout),
        ('Ambience', 'amb_wind_loop', 1, R.amb_wind),
        ('Ambience', 'amb_rumble_loop', 1, R.amb_rumble),
        ('Ambience', 'amb_lamp_hum_loop', 1, R.amb_lamp_hum),
        ('Music', 'mus_menu_loop', 1, R.mus_menu),
        ('Music', 'mus_combat_loop', 1, R.mus_combat),
    ]
    return reg


def seed_for(name):
    return zlib.crc32(f'battlelife:{VERSION}:{name}'.encode())


def render(fn, name, v):
    rng = np.random.default_rng(seed_for(name))
    x = np.asarray(fn(rng, v), dtype=np.float64)
    x = np.nan_to_num(x)
    x = x - np.mean(x)   # no DC offset
    peak = np.max(np.abs(x))
    if peak > 0.999:
        x = x / peak * 0.999
    return (x * 32767).astype(np.int16)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=DEFAULT_OUT)
    ap.add_argument('--only', default='')
    a = ap.parse_args(argv)
    manifest = {'version': VERSION, 'sampleRate': SR, 'sounds': {}}
    mpath = os.path.join(a.out, 'manifest.json')
    if a.only and os.path.exists(mpath):
        manifest = json.load(open(mpath))
    total = 0
    for group, key, count, fn in registry():
        if a.only and not key.startswith(a.only):
            continue
        d = os.path.join(a.out, group)
        os.makedirs(d, exist_ok=True)
        files = []
        for v in range(count):
            name = f'{key}_{v + 1:02d}'
            data = render(fn, name, v)
            path = os.path.join(d, name + '.wav')
            wavfile.write(path, SR, data)
            raw = open(path, 'rb').read()
            total += len(raw)
            files.append({'file': f'{group}/{name}.wav', 'sha256': hashlib.sha256(raw).hexdigest(),
                          'seconds': round(len(data) / SR, 3)})
        manifest['sounds'][key] = {'group': group, 'files': files}
        print(f'{key:24s} x{count}  {files[0]["seconds"]:.2f}s')
    with open(mpath, 'w', newline='\n') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    print(f'{len(manifest["sounds"])} sounds, {total / 1e6:.1f} MB written this run -> {a.out}')


if __name__ == '__main__':
    main()
