"""Determinism check: rendering twice gives identical bytes, and the committed WAVs match the
recipes (python tools/audio/test_synth.py)."""
import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth  # noqa: E402


class SynthDeterminism(unittest.TestCase):
    def test_same_seed_same_samples(self):
        reg = {k: (fn, n) for _, k, n, fn in synth.registry()}
        for key in ('wpn_rifle_fire', 'imp_metal', 'zmb_tank_idle', 'ui_kill', 'step_grass'):
            fn, n = reg[key]
            for v in range(n):
                name = f'{key}_{v + 1:02d}'
                a, b = synth.render(fn, name, v), synth.render(fn, name, v)
                self.assertTrue((a == b).all(), name)

    def test_variations_differ(self):
        reg = {k: (fn, n) for _, k, n, fn in synth.registry()}
        fn, n = reg['wpn_smg_fire']
        a, b = synth.render(fn, 'wpn_smg_fire_01', 0), synth.render(fn, 'wpn_smg_fire_02', 1)
        self.assertFalse(len(a) == len(b) and (a == b).all())

    def test_committed_files_match_manifest(self):
        out = synth.DEFAULT_OUT
        m = json.load(open(os.path.join(out, 'manifest.json')))
        for key, s in m['sounds'].items():
            for f in s['files']:
                raw = open(os.path.join(out, f['file']), 'rb').read()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), f['sha256'], f['file'])

    def test_regenerate_matches_committed(self):
        with tempfile.TemporaryDirectory() as d:
            synth.main(['--out', d, '--only', 'wpn_pistol'])
            ours = json.load(open(os.path.join(d, 'manifest.json')))['sounds']
            committed = json.load(open(os.path.join(synth.DEFAULT_OUT, 'manifest.json')))['sounds']
            for key, s in ours.items():
                self.assertEqual([f['sha256'] for f in s['files']], [f['sha256'] for f in committed[key]['files']], key)


if __name__ == '__main__':
    unittest.main()
