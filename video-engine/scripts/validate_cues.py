#!/usr/bin/env python3
"""python3 scripts/validate_cues.py <slug>  — checks the sound-effect rules from the style guide."""
import json, sys
d = json.load(open(f'out/{sys.argv[1]}/cues.json')); c = d['cues']; sec = d['duration'] / 30
ok_pairs = [{'tick'}, {'click', 'tick'}, {'keytap'}]
bad = [(a['frame'], a['file'], b['frame'], b['file']) for a, b in zip(c, c[1:]) if b['frame'] - a['frame'] < 6 and {a['file'], b['file']} not in ok_pairs]
actions = 1 + sum(1 for a, b in zip(c, c[1:]) if b['frame'] - a['frame'] >= 6)
hits = sum(x['file'] == 'hit' for x in c)
print(f'{len(c)} cues, {actions} actions, {sec / actions:.2f} s/action (target ~1.5; social cuts may be ~1.0), hits={hits} (max 2)')
if bad: print('VIOLATIONS (two effects within 6 frames that are not one action):', bad)
if hits > 2: print('TOO MANY HITS')
if bad or hits > 2: sys.exit(1)
print('cues OK')
