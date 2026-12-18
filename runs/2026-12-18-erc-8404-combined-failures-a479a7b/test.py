#!/usr/bin/env python3
"""Offline replay, separation and sensitivity checks using the pinned ZIPs."""
from pathlib import Path
import copy
import hashlib
import io
import json
import runpy
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
FROZEN = 'af757534acd5c64afa3d4cc3a51a57a29c5c3ac67f6025a4f0f9fda247ca9c09'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def poison(raw):
    stream = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw)) as z, zipfile.ZipFile(stream, 'w') as new:
        for name in z.namelist():
            data = z.read(name)
            if name.endswith('/EXPECTED-a479a7b.json'):
                cells = json.loads(data)
                require(len(cells) == 10, 'poison target count')
                for i, cell in enumerate(cells.values()):
                    cell['report'] = 'garbage-' + str(i)
                garbage = json.dumps(cells).encode('ascii')
                member = name
                data = garbage
            new.writestr(name, data)
    return stream.getvalue(), member, garbage


def run(cmd, cwd, ok=None):
    cp = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=30)
    if ok is None:
        require(cp.returncode == 2 and not cp.stdout, 'negative control')
    else:
        require(cp.returncode == 0 and not cp.stderr and cp.stdout == ok, 'replay: ' + cmd[2])


def modes(first, release, opts):
    previous = (HERE / 'derivation.json').read_bytes()
    reference = (HERE / 'comparison.json').read_bytes()
    require(hashlib.sha256(previous).hexdigest() == FROZEN, 'frozen output')
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for script in ('compare.py', 'derive.py'):
            (d / script).write_bytes((HERE / script).read_bytes())
        a = d / 'ERC-8404-PR2397-INPUTS-v1.zip'
        b = d / 'ERC-8404-PR2397-PHASE2-WITHHELD-v1.zip'
        frozen = d / 'derivation.json'
        a.write_bytes(first)
        base = [sys.executable] + opts
        derive = base + ['derive.py', a.name]
        compare = base + ['compare.py', a.name, b.name, frozen.name]
        # First reproduce without any release, stored output or comparison.
        run(derive, d, previous)
        b.write_bytes(release)
        frozen.write_bytes(previous)
        run(compare, d, reference)
        for path, data in ((a, first), (b, release), (frozen, previous)):
            for bad in (data + b'x', data[:-1], data[:100] + bytes([data[100] ^ 1]) + data[101:]):
                path.write_bytes(bad)
                run(compare, d)
                if path == a:
                    run(derive, d)
            path.write_bytes(data)
        # Keep the first ZIP fixed. Replace every withheld cell in the
        # second ZIP, its extracted counterpart and a loose working copy.
        badzip, member, garbage = poison(release)
        b.write_bytes(badzip)
        (d / member).parent.mkdir()
        (d / member).write_bytes(garbage)
        (d / Path(member).name).write_bytes(garbage)
        run(compare, d)
        frozen.unlink()
        (d / 'comparison.json').write_bytes(b'garbage')
        run(derive, d, previous)
    print(' '.join(opts), 'replays OK, 3 derivation and 9 comparison mutations rejected, poison OK')


def precedence():
    api = runpy.run_path(str(HERE / 'derive.py'))
    cases = json.loads((HERE / 'derivation.json').read_bytes())['cases']
    require(len(cases) == 12, 'case count')
    for key, facts in api['FACTS'].items():
        require(api['derive'](tuple(reversed(facts))) == cases[key]['result'], 'fact order')
    exposed = {'C1': 'profile_identity', 'C2': 'package_gap', 'C3': 'supplied_identity',
               'C4': 'supplied_projection', 'C6': 'supplied_projection',
               'C7': 'payload_consistency'}
    for key, predicate in exposed.items():
        next_result = api['derive'](cases[key]['facts'][1:])
        require(next_result['localLabel'] == predicate, 'unmasking ' + key)
    print('Fact order and six precedence checks OK')


def sensitivity(a, b):
    # Exercise the field comparator in memory after validating the originals.
    # Alter one observable at a time, without changing the frozen artifact.
    api = runpy.run_path(str(HERE / 'compare.py'))
    model, reports, control = api['load_inputs'](a, b, HERE / 'derivation.json')
    normal = api['compare'](model, reports, control)
    require(normal['summary']['allComparableFieldsAgree'] == 10, 'comparison')
    changed = skipped = 0
    for case, row in normal['cases'].items():
        result = model['cases'][case]['result']
        report = reports[row['line']]
        for key in report:
            bad = copy.deepcopy(report)
            bad[key] = (not report[key]) if type(report[key]) is bool else 'garbage'
            obs = api['compare_fields'](result, bad)
            diffs = [v for v in obs['checks'].values() if not v['match']]
            if key == 'candidateReason':
                require(not diffs and key in obs['unscored'], 'unscored field')
                skipped += 1
            else:
                require(len(diffs) == 1 and not obs['comparableFieldsAgree'], 'field mutation')
                changed += 1
    require((changed, skipped) == (37, 1), 'field coverage')
    k = normal['controls']
    require(all(k['K1']['satisfiesPrecedence'].values()) and
            k['K1']['C4']['comparableFieldsAgree'], 'K1')
    overlaps = k['K2']['overlaps']
    require(all(k['K2']['satisfiesProjectionGate'].values()) and
            overlaps['L711']['supplied']['comparableFieldsAgree'] and
            not overlaps['L711']['reconstructed']['comparableFieldsAgree'] and
            overlaps['L721']['reconstructed']['comparableFieldsAgree'] and
            not overlaps['L721']['supplied']['comparableFieldsAgree'], 'K2')
    require(normal['cases']['C7']['readings']['absentWithReconstruction']['samePredicate'] is False,
            'C7 distinction')
    print('37 individual field mutations detected, 1 unscored field, control relations OK')


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 3, 'usage: test.py INPUT.zip RELEASE.zip')
        a, b = map(Path, sys.argv[1:])
        precedence()
        sensitivity(a, b)
        for flags in (['-I'], ['-I', '-O']):
            modes(a.read_bytes(), b.read_bytes(), flags)
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
