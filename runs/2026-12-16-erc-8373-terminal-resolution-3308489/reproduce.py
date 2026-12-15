#!/usr/bin/env python3
"""Independent derivation of the pinned abstract models, not a full verifier."""
import hashlib
import json
import re
from pathlib import Path
import sys

# PINS inserted below. Only these six inputs drive the normative calculation.
PINS = {'head/erc-8373.md': '41ab6eb76943d1ca5e8fb34b6b954d4beb8905117ef3b4b77a2cffb7eb93a748',
 'vectors/head/pq-key-binding-v1.successor-paths-vectors.json': '82879ddb285c3a067bfaf38bbfb8c494bdafef81dd9bee3adb5abd44c4f422e4',
 'vectors/head/pq-key-binding-v1.terminal-message-vectors.json': '8405c115f9d07249f5d5ad2aa2ba47aedf7840e949e7b86c44d3ae859b43d3d7',
 'vectors/head/pq-key-binding-v1.terminal-resolution-vectors.json': '215f865a9a77e967c9a63566446b0f53699dc5d059ba6757c8b39ec43f8489d9',
 'vectors/head/pq-key-binding-v1.terminal-signer-vectors.json': '6165badfe3c97372e46dcf0150e920fe6b45095426eba79bd7711a60caf18fa4',
 'vectors/head/pq-key-binding-v1.terminal-transfer-vectors.json': '5d73334c5f20c6a85cfc135542c81fbfc1693c04bf679a8e8577229eefe74455'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_inputs(root):
    raw = {}
    for path, digest in PINS.items():
        data = (root / path).read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest, 'pin: ' + path)
        raw[path] = data
    return {p: json.loads(b) for p, b in raw.items() if p.endswith('.json')}


def clean(x):
    # Exclude all expected fields and prose labels, including nested objects.
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()
                if not k.startswith('expected') and k not in ('name', 'note', 'description')}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def ordinary(chain, t):
    eligible = [b for b in chain if b['B'] <= t]
    if not eligible:
        return state('pre_baseline', lines='188-198')
    b = eligible[-1]
    if b.get('R', float('inf')) <= t:
        return state('authority_revoked', lines='188-198')
    return state('in_force', b['id'], lines='188-198')


def state(s, binding=None, reason=None, lines=''):
    return dict(state=s, resolved=binding, reason=reason, lines=lines)


def verdict(e, step, reason=None, lines=''):
    return dict(decision='admit' if e == 'verified' else 'refuse',
                evidence=e, step=step, reason=reason, lines=lines)


POS = ('chainId', 'blockNumber', 'transactionIndex', 'logIndex')


def valid_pos(p, mode=''):
    keys = POS[1:] if mode == 'ignore_chain' else POS
    return (isinstance(p, dict) and (set(p) == set(POS) or
            (mode == 'ignore_chain' and set(p) == set(keys))) and
            all(type(p.get(k)) is int and p[k] >= 0 for k in keys))


def compare_pos(a, b, mode=''):
    if not valid_pos(a, mode) or not valid_pos(b, mode):
        return None
    if mode != 'ignore_chain' and a['chainId'] != b['chainId']:
        return None
    x, y = tuple(a[k] for k in POS[1:]), tuple(b[k] for k in POS[1:])
    return (x > y) - (x < y)


def authority(r, route, transfer=None, mode=''):
    # L213, L285-295. Authority/entitlement and signature outcomes are inputs.
    a = r['authority']
    if transfer is not None:
        order = compare_pos(r.get('position'), transfer, mode)
        if order is None:
            return 'refuted'
        if isinstance(a, dict):
            require(a == {'entitled_if': 'before_transfer'}, 'entitlement predicate')
            a = 'verified' if order < 0 else 'refuted'
    if 'signed_by' not in r:
        return a  # pre-authenticated transfer / resolution models
    s = r['signed_by']
    if mode != 'ignore_tip' and r.get('authority_binding') != 'tip':
        return 'refuted'
    if s == 'binding_pq_invalid':
        if mode != 'retry_classical':
            return 'refuted'
        s = 'classical'
    if s == 'binding_pq':
        return a
    require(s == 'classical', 'signature stipulation')
    if r['kind'] != 'terminal_incident' or not route:
        return 'refuted'
    if mode == 'ignore_classical_owner':
        return 'verified'
    return a


def resolution(x, mode=''):
    t = x['artifact_anchor_time']
    base = ordinary(x['chain'], t)
    if mode == 'successors_only' or not x.get('registry', True):
        return base
    h = x['history_through']
    if not x.get('monotonic_timestamps', True) or (h is not None and
            (t > h if mode == 'inclusive_checkpoint' else t >= h)):
        return state('unverifiable', reason='terminal_history_unverifiable', lines='202,213')
    records = []
    for r in x['terminal_records']:
        if r['anchor'] == 'refuted':
            continue
        require(r['anchor'] == 'verified', 'anchor not modeled')
        if r['anchor_time'] > t or (mode == 'exclusive_terminal' and r['anchor_time'] == t):
            continue
        a = authority(r, x.get('fleet_route', False), mode=mode)
        if a != 'refuted' and not (mode == 'verified_only' and a != 'verified'):
            records.append((r, a))
    if any(a == 'unverifiable' for r, a in records):
        return state('unverifiable', reason='terminal_authority_unverifiable', lines='204')
    if any(r['kind'] == 'terminal_owner' for r, a in records):
        return state('authority_revoked', reason='terminal_owner', lines='205')
    if mode != 'ignore_unknown' and any(r['kind'] not in ('terminal_owner', 'terminal_incident') for r, a in records):
        return state('unverifiable', reason='terminal_subtype_unknown', lines='206')
    for r, a in records:
        if r['kind'] != 'terminal_incident':
            continue
        lifts = [b for l in x['recoveries'] if l['lift_mark'] >= r['anchor_time']
                 for b in x['chain'] if b['id'] == l['successor']]
        if not any((b.get('anchor', b['B']) if mode == 'lift_at_anchor' else b['B']) <= t for b in lifts):
            return state('authority_revoked', reason='terminal_incident', lines='207')
    if mode != 'ignore_hold' and any(h <= t for h in x.get('held_rotations', [])):
        return state('unverifiable', reason=x.get('held_rotation_reason', 'rotation_ownership_unverifiable'), lines='208,313')
    return base


def terminal_admission(x, tr, mode=''):
    # L233-241,243,257,283-295. Other checks stipulated, not performed.
    applicable = []
    for r in x['terminal_records']:
        a = authority(r, x.get('fleet_route', False), tr, mode)
        if a == 'unverifiable':
            return verdict(a, '2', 'terminal_authority_unverifiable', '234,289,295')
        if a == 'verified' and r['position']['blockNumber'] <= x['binding']['position']['blockNumber']:
            applicable.append(r)
    if any(r['kind'] == 'terminal_owner' for r in applicable):
        return verdict('refuted', '6(a)', lines='239')
    if any(r['kind'] not in ('terminal_owner', 'terminal_incident') for r in applicable):
        return verdict('unverifiable', '6(b)', 'terminal_subtype_unknown', '240')
    if any(r['kind'] == 'terminal_incident' and not r.get('lifted', False) for r in applicable):
        if not x['presented'].get('fleet_recovery', False):
            return verdict('refuted', '7(a)', lines='243')
        return verdict('verified', '7', lines='257,269')
    return verdict('verified', '8', lines='241,263')


def message(x, mode=''):
    r = x['record']
    # All pinned records are flat ASCII string dictionaries. No generic JCS claim.
    require(all(type(k) is str and type(v) is str and k.isascii() and v.isascii()
                for k, v in r.items()), 'outside message JCS subset')
    raw = json.dumps(r, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    digest = hashlib.sha256(raw).digest()
    msg = hashlib.sha256(b'erc8373.agent_terminal.v1\0' + digest).hexdigest()
    well_formed = (r.get('schema') == 'erc8373.agent_terminal.v1' and
                   all(k in r for k in ('registry', 'agent_id', 'subtype', 'authority_binding')) and
                   re.fullmatch(r'0x[0-9a-f]{40}', r.get('registry', '')) is not None and
                   re.fullmatch(r'0|[1-9][0-9]*', r.get('agent_id', '')) is not None and
                   re.fullmatch(r'[0-9a-f]{64}', r.get('authority_binding', '')) is not None)
    valid = (well_formed and
             (mode == 'ignore_tip' or r['authority_binding'] == x['tip_at_position']) and
             x['signed_message_hex'] == (digest.hex() if mode == 'bare_message' else msg))
    # The failure category is normative; its literal diagnostic spelling is
    # a fixture vocabulary, not a closed enumeration specified by the ERC.
    if not well_formed:
        reason = 'terminal_record_malformed'
    elif mode != 'ignore_tip' and r['authority_binding'] != x['tip_at_position']:
        reason = 'terminal_authority_not_tip'
    elif not valid:
        reason = 'terminal_signature_message_mismatch'
    else:
        reason = None
    return dict(evidence='verified' if valid else 'refuted', reason=reason,
                content_address=digest.hex(), message=digest.hex() if mode == 'bare_message' else msg, lines='107,129,131,273')


def succession(x, mode=''):
    b, tip = x['binding'], x['tip']
    p = b['succession_transfer']
    if not valid_pos(p, mode):
        return 'refuted', None, '66,300', 'format'
    # The successor fixture declares registry chainId 1.
    if mode != 'ignore_chain' and p['chainId'] != 1:
        return 'refuted', None, '302', 'i'
    matches = [r for r in x['transfers'] if compare_pos(r['pos'], p, mode) == 0]
    if not matches:
        return 'refuted', None, '302', 'i'
    require(len(matches) == 1, 'unique transfer')
    tr = matches[0]
    if tr['evidence'] != 'verified':
        return tr['evidence'], ('position_not_final' if tr['evidence'] == 'unverifiable' else None), '302', 'i'
    if tr['to'].lower() != b['secp256k1_pubkey'].lower():
        return 'refuted', None, '303', 'ii'
    if compare_pos(tip['pos'], p, mode) != -1 or compare_pos(p, b['pos'], mode) != -1:
        return 'refuted', None, '304', 'iii'
    if not x['transfers_complete'] and mode != 'ignore_transfer_completeness':
        return 'unverifiable', 'transfer_history_unverifiable', '305', 'iv'
    for r in x['transfers']:
        if compare_pos(p, r['pos'], mode) == -1 and compare_pos(r['pos'], b['pos'], mode) == -1:
            if r['evidence'] != 'verified':
                return r['evidence'], 'position_not_final' if r['evidence'] == 'unverifiable' else None, '297,305', 'iv'
            if r['from'].lower() == b['secp256k1_pubkey'].lower():
                return 'refuted', None, '305', 'iv'
    return 'verified', None, '302-307', 'pass'


def owns(x, mode=''):
    b, tip = x['binding'], x['tip']
    if not x['transfers_complete']:
        return 'unverifiable', 'rotation_ownership_unverifiable'
    owner = tip['secp256k1_pubkey']
    relevant = [r for r in x['transfers'] if compare_pos(tip['pos'], r['pos'], mode) == -1
                and compare_pos(r['pos'], b['pos'], mode) == -1]
    for r in sorted(relevant, key=lambda r: tuple(r['pos'][k] for k in POS[1:])):
        if r['evidence'] != 'verified':
            return 'unverifiable', 'position_not_final' if r['evidence'] == 'unverifiable' else 'rotation_ownership_unverifiable'
        owner = r['to']
    return ('verified' if owner.lower() == b['secp256k1_pubkey'].lower() else 'refuted'), None


def successor_admission(x, mode=''):
    b, tip, terminal, rec = (x[k] for k in ('binding', 'tip', 'terminal', 'recovery'))
    if not b.get('anchor_final', True) and mode != 'ignore_successor_finality':
        return verdict('unverifiable', '1', 'anchor_not_final', '233,297')
    # Step 2(a,b) and subject conditions stipulated. Anchor times are
    # explicit fixture inputs; positions are used only for ownership.
    if mode != 'ignore_2c':
        for held in x.get('held_rotations', []):
            applies = (compare_pos(held['pos'], b['pos']) in (-1, 0)
                       if mode == 'position_for_2c' else
                       held['anchor_time'] <= b['anchor_time'])
            if held['id'] != b['id'] and applies:
                return verdict('unverifiable', '2(c)', held['reason'], '225,234,313')
    if b['predecessor'] != tip['id']:
        return verdict('refuted', '3', lines='235,300')
    if (compare_pos(tip['pos'], b['pos']) != -1 if mode == 'position_for_3' else
            b['anchor_time'] <= tip['anchor_time']):
        return verdict('refuted', '3', lines='235')
    # L66 format is a binding-member predicate; malformed succession cannot
    # be relabeled as rotation. Step 4 is the admission rule for member format.
    is_succ = b['succession_transfer'] is not None
    if is_succ and not valid_pos(b['succession_transfer'], mode):
        return verdict('refuted', '4', lines='66,236,300')
    if b['possession'] != 'verified':
        return verdict(b['possession'], '5', lines='237')
    if terminal['terminal_owner']:
        return verdict('refuted', '6(a)', lines='239')
    recovery = terminal['unlifted_incident']
    if recovery:
        if rec is None:
            return verdict('refuted', '7(a)', lines='243')
        if not rec['valid'] or rec['pq_pubkey'] != b['pq_pubkey']:
            return verdict('refuted', '7(h)', lines='244-250')
        if b['pq_pubkey'] == tip['pq_pubkey'] and mode != 'allow_same_key':
            return verdict('refuted', '7(i)', lines='251')
    elif rec is not None:
        return verdict('refuted', '8(a)', lines='259')
    if is_succ:
        e, reason, lines, detail = succession(x, mode)
        if e != 'verified':
            return dict(verdict(e, '7(j)' if recovery else '8(b)', reason, lines), detail=detail)
    elif not recovery and b['continuity_signature'] != 'predecessor_pq':
        return verdict('refuted', '8(b)', lines='260')
    elif x['registry'] and mode != ('ignore_7k' if recovery else 'ignore_8c'):
        e, reason = owns(x, mode)
        if e != 'verified':
            return verdict(e, '7(k)' if recovery else '8(c)', reason, '253,309-315' if recovery else '261,309-315')
    out = verdict('verified', '7' if recovery else '8', lines='257,269' if recovery else '263,307')
    return out


def successor(x, mode=''):
    out = successor_admission(x, mode)
    if 'artifact' in x:
        # Fixture assumes artifact is after activation, companion is required,
        # and only the stipulated companion-key match is being tested.
        b = x['binding'] if out['decision'] == 'admit' else x['tip']
        out['artifact'] = dict(in_force=b['id'], companion='valid' if
                               x['artifact']['pq_companion_key'] == b['pq_pubkey'] else 'refuted')
    return out


def finality(x, mode=''):
    a = x['anchors']
    ok = a['artifact'] and all(a['bindings_at_or_before'] + a['revocations_at_or_before'] + a.get('admission_records', []))
    return dict(evidence='base' if ok else 'unverifiable', reason=None if ok else 'anchor_not_final', lines='297')


def rotation(x, mode=''):
    r = x['rotation']; chain = x['chain']; t = x['artifact_anchor_time']
    b = next(b for b in chain if b['id'] == r['binding'])
    if r['ownership'] == 'unestablished' and t >= b['B'] and mode != 'ignore_hold':
        return state('unverifiable', reason='rotation_ownership_unverifiable', lines='208,313')
    if r['ownership'] != 'owner':
        chain = [p for p in chain if p['id'] != b['id']]
    return ordinary(chain, t)


def derive(data):
    groups = {}
    for f, d in data.items():
        family = f.split('pq-key-binding-v1.')[1].split('-vectors')[0]
        for k, cases in d.items():
            if not isinstance(cases, list):
                continue
            group = family + '/' + k
            if family == 'terminal-resolution' or (family == 'terminal-signer' and k == 'resolution_cases'):
                fn = resolution
            elif family == 'terminal-transfer':
                fn = lambda x, m='', tr=d['transfer']['position']: terminal_admission(x,tr,m)
            elif family == 'terminal-signer':
                fn = lambda x, m='': terminal_admission(x,x['transfer']['position'],m)
            elif family == 'terminal-message':
                fn = message
            elif k == 'anchor_finality_cases':
                fn = finality
            elif k == 'rotation_resolution_cases':
                fn = rotation
            else:
                fn = successor
            xs = [clean(c) for c in cases]
            groups[group] = (xs, fn, [fn(x) for x in xs])
    return groups


def project(group, result):
    """Project only the modeled fields; retain full trace separately."""
    if 'state' in result:
        o = {'state': result['state']}
        if result['resolved'] is not None:
            o['binding'] = result['resolved']
        if result['state'] == 'unverifiable':
            o['reason'] = result['reason']
        return o
    if group.startswith('terminal-message/'):
        return ({'result': 'verified', 'message': result['message']}
                if result['evidence'] == 'verified' else
                {'result': 'refuted', 'reason': result['reason']})
    if group.endswith('/anchor_finality_cases'):
        return {k: result[k] for k in ('evidence', 'reason') if result[k] is not None}
    o = {k: result[k] for k in ('decision', 'evidence')}
    # The successor fixtures only prescribe a reason at step 1. Other reasons
    # are kept in the full derivation, not represented as expected fields.
    if (group.endswith('/succession_cases') and result['step'] == '1') or (
            group.endswith('/held_rotation_admission_cases') and result['step'] == '2(c)'):
        o['reason'] = result['reason']
    if 'artifact' in result:
        o['artifact'] = result['artifact']
    return o


MODES = {
    'ignore_classical_owner': ('terminal-signer/',),
    'ignore_tip': ('terminal-signer/', 'terminal-message/'),
    'retry_classical': ('terminal-signer/',),
    'ignore_7k': ('successor-paths/recovery_distinct_key_cases', 'successor-paths/succession_cases'),
    'ignore_8c': ('successor-paths/succession_cases',),
    'ignore_chain': ('successor-paths/succession_cases', 'terminal-transfer/'),
    'ignore_successor_finality': ('successor-paths/succession_cases',),
    'allow_same_key': ('successor-paths/recovery_distinct_key_cases', 'successor-paths/succession_cases'),
    'ignore_transfer_completeness': ('successor-paths/succession_cases',),
    'bare_message': ('terminal-message/',),
    'ignore_unknown': ('terminal-resolution/',),
    'ignore_hold': ('terminal-resolution/', 'successor-paths/rotation_resolution_cases'),
    'exclusive_terminal': ('terminal-resolution/',),
    'inclusive_checkpoint': ('terminal-resolution/',),
    'verified_only': ('terminal-resolution/',),
    'lift_at_anchor': ('terminal-resolution/',),
    'position_for_2c': ('successor-paths/held_rotation_admission_cases',),
    'position_for_3': ('successor-paths/held_rotation_admission_cases',),
    'ignore_2c': ('successor-paths/held_rotation_admission_cases',),
    'successors_only': ('terminal-resolution/',),
}


def counterfactuals(groups):
    mutations = {}
    for mode, prefixes in MODES.items():
        changed = []
        for g, (xs, fn, results) in groups.items():
            if not any(g.startswith(p) for p in prefixes):
                continue
            for i, (x, r) in enumerate(zip(xs, results)):
                before, after = project(g, r), project(g, fn(x, mode))
                if before != after:
                    changed.append(dict(group=g, index=i, normative=before, counterfactual=after))
        mutations[mode] = changed
    return mutations


def reachability(groups):
    # Separate from conditional resolution: require the explicitly named
    # recovery successor to meet L251 and L269. This check is restricted to cases
    # supplying both predecessor and successor endpoint keys. It is not a new input verdict
    # for the corpus and does not infer a key from a binding ID.
    group = 'terminal-resolution/cases'
    xs, fn, results = groups[group]
    findings = []
    for i, (x, r) in enumerate(zip(xs, results)):
        chain = x['chain']
        for lift in x['recoveries']:
            j = next(j for j, b in enumerate(chain) if b['id'] == lift['successor'])
            if j and chain[j-1].get('key') is not None and chain[j-1]['key'] == chain[j].get('key'):
                alternate = dict(x, chain=chain[:j], recoveries=[])
                findings.append(dict(index=i, group=group, lines='251,269,207',
                    conditional_resolution=project(group,r),
                    admission_consistent_without_refused_recovery=project(group,fn(alternate)),
                    finding='same-key recovery cannot be admitted under step 7(i)'))
    return findings


def expected_comparison(data, groups):
    rows = {}
    for f, d in data.items():
        family = f.split('pq-key-binding-v1.')[1].split('-vectors')[0]
        for k, cases in d.items():
            if not isinstance(cases, list):
                continue
            g = family + '/' + k
            out = []
            for i, (case, result) in enumerate(zip(cases, groups[g][2])):
                expected = dict(case['expected'])
                if 'expected_artifact' in case:
                    expected['artifact'] = case['expected_artifact']
                derived = project(g, result)
                out.append(dict(index=i, name=case['name'], model_input=groups[g][0][i],
                                derived=derived, expected=expected,
                                match=derived == expected, derivation=result))
            rows[g] = out
    return rows


# Comparison-only adapter; not used by any normative calculation. It is run
# in a separate isolated Python process after deriving and comparing expected.
# Only the five pinned author checkers are imported. No generator is run.
REFERENCE_PINS = {'reference/head/successor_paths_check.py': 'bc0b9ef24b23476f6b23666fb20095801aa04fa20883ec24b5c6d06c23465ad5',
 'reference/head/terminal_message_check.py': '1d6a712e04e976d5b821cbf115da8ffa0c530e2ea07e77ad9d2e8ed186e3175e',
 'reference/head/terminal_resolution_check.py': '2870791777b0666107e70a1201aa85f74928877a5de9e170a9f8e1543fe890d8',
 'reference/head/terminal_signer_check.py': '16b2e577b3146c0c53fa68e46ae665fb66279bdaabc102ded6db2c57f0cad20a',
 'reference/head/terminal_transfer_check.py': 'beb09f1673de56d4ef2ffd1db5c626690bd56f0d0ef7a2858b51ed4998b68949'}
REFERENCE_ADAPTER = r'''
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / 'reference/head'))
import terminal_resolution_check as res
import terminal_signer_check as signer
import terminal_message_check as msg
import terminal_transfer_check as tr
import successor_paths_check as succ
out = {}
for path in sorted((root / 'vectors/head').glob('pq-key-binding-v1.*-vectors.json')):
    family = path.name.split('pq-key-binding-v1.')[1].split('-vectors')[0]
    d = json.loads(path.read_bytes())
    for k, cases in d.items():
        if not isinstance(cases, list):
            continue
        rows = []
        for c in cases:
            if family == 'terminal-resolution':
                got = res.resolve(c)
            elif family == 'terminal-signer' and k == 'resolution_cases':
                got = res.resolve(dict(c, terminal_records=signer.records(c)))
            elif family == 'terminal-signer':
                got = dict(zip(('decision', 'evidence'), tr.gate(signer.records(c), c['transfer'], c['binding'], c['presented'])))
            elif family == 'terminal-transfer':
                got = dict(zip(('decision', 'evidence'), tr.gate(c['terminal_records'], d['transfer'], c['binding'], c['presented'])))
            elif family == 'terminal-message':
                got = msg.verify(c)
            elif k == 'anchor_finality_cases':
                got = succ.finality(c)
            elif k == 'rotation_resolution_cases':
                got = succ.resolve_rotation(c, {})
            else:
                tup = succ.admit(c)
                got = dict(zip(('decision', 'evidence', 'reason'), tup))
                if 'artifact' in c:
                    got['artifact'] = succ.artifact(c, tup)
            rows.append(got)
        out[family+'/'+k] = rows
print(json.dumps(out, sort_keys=True))
'''


def reference_comparison(root, rows):
    import subprocess
    import tempfile
    # Copy only pinned inputs to a fresh temporary directory. The author
    # subprocess cannot discover extra fixture files in the input directory.
    with tempfile.TemporaryDirectory() as td:
        stage = Path(td)
        for p, digest in {**PINS, **REFERENCE_PINS}.items():
            raw = (root / p).read_bytes()
            require(hashlib.sha256(raw).hexdigest() == digest, 'pin: ' + p)
            dst = stage / p
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(raw)
        cp = subprocess.run([sys.executable, '-I', '-B', '-c', REFERENCE_ADAPTER, str(stage)],
                            capture_output=True, check=True, timeout=30)
        got = json.loads(cp.stdout)
    require(set(got) == set(rows), 'reference groups')
    result = {}
    for g, cases in rows.items():
        require(len(cases) == len(got[g]), 'reference length: ' + g)
        result[g] = [dict(index=i, reference=r, matches_derived=r == c['derived'],
                          matches_expected=r == c['expected']) for i, (c, r) in enumerate(zip(cases, got[g]))]
    return result


def leaves(obj):
    return sum(leaves(v) for v in obj.values()) if isinstance(obj, dict) else 1


def main(root, normative_only=False):
    data = read_inputs(root)
    groups = derive(data)
    require(sum(len(x[2]) for x in groups.values()) == 166, 'case count')
    mutations = counterfactuals(groups)
    reach = reachability(groups)
    # All normative and counterfactual results above have been calculated
    # from stripped inputs, before reading any expected fields or reference.
    rows = expected_comparison(data, groups)
    output = dict(head='3308489354dfdb6ba305ca12db3ff5aad1d2549d',
                  groups=rows, counterfactuals=mutations, reachability=reach,
                  shared_transfer=data['vectors/head/pq-key-binding-v1.terminal-transfer-vectors.json']['transfer'],
                  summary={g: dict(cases=len(v), matching=sum(c['match'] for c in v),
                      expected_fields=sum(leaves(c['expected']) for c in v)) for g, v in rows.items()})
    if not normative_only:
        output['reference_comparison'] = reference_comparison(root, rows)
    print(json.dumps(output, indent=2, sort_keys=True, ensure_ascii=True))


if __name__ == '__main__':
    try:
        require(len(sys.argv) in (2, 3) and (len(sys.argv) == 2 or sys.argv[2] == '--normative-only'),
                'usage: reproduce.py INPUT_ROOT [--normative-only]')
        main(Path(sys.argv[1]).resolve(), len(sys.argv) == 3)
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)
