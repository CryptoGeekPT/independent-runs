#!/usr/bin/env python3
"""ERC-8373 #2361 independent normative derivation, adjacent-block delta."""
import hashlib
import json
from pathlib import Path
import re
import sys

HEAD = 'd7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c'
PREVIOUS = '3308489354dfdb6ba305ca12db3ff5aad1d2549d'
HELD = 'successor-paths/held_rotation_admission_cases'
# Each experiment changes exactly one comparison in the held admission group.
TESTS = ('block_for_2c', 'block_for_3', 'position_for_2c', 'position_for_3')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def order_at(left, right, mode, step):
    """L234-235. Negative means left earlier. Position order is L291."""
    if mode == 'position_for_' + step:
        result = compare_pos(left['pos'], right['pos'])
        require(result is not None, 'incomparable positions')
        return result
    if mode == 'block_for_' + step:
        require(left['pos']['chainId'] == right['pos']['chainId'], 'different chains')
        return left['pos']['blockNumber'] - right['pos']['blockNumber']
    return left['anchor_time'] - right['anchor_time']


# Reuse the published 3308489 model. The two comparisons in
# successor_admission now call order_at to vary the ordering key.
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
            applies = order_at(held, b, mode, '2c') <= 0
            if held['id'] != b['id'] and applies:
                return verdict('unverifiable', '2(c)', held['reason'], '225,234,313')
    if b['predecessor'] != tip['id']:
        return verdict('refuted', '3', lines='235,300')
    if order_at(tip, b, mode, '3') >= 0:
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
    # The successor groups project reasons at step 1 or held admission 2(c).
    if (group.endswith('/succession_cases') and result['step'] == '1') or (
            group.endswith('/held_rotation_admission_cases') and result['step'] == '2(c)'):
        o['reason'] = result['reason']
    if 'artifact' in result:
        o['artifact'] = result['artifact']
    return o


def calculate(data):
    groups = derive(clean(data))
    inputs, fn, results = groups[HELD]
    changes = {}
    for mode in TESTS:
        changed = []
        for i, x in enumerate(inputs):
            normal = project(HELD, results[i])
            other = project(HELD, fn(x, mode))
            if normal != other:
                changed.append(dict(index=i, normative=normal, counterfactual=other))
        changes[mode] = changed
    return groups, changes


# Input pins. Supplementary export files are checked when present.
NORMATIVE = {
    'head/erc-8373.md':
        '41ab6eb76943d1ca5e8fb34b6b954d4beb8905117ef3b4b77a2cffb7eb93a748',
    'head/vectors/pq-key-binding-v1.successor-paths-vectors.json':
        '35f429549f326badfcad540f53f7eca4579984ea5782bf9efce2c0f500b3981e',
    'head/vectors/pq-key-binding-v1.terminal-message-vectors.json':
        '8405c115f9d07249f5d5ad2aa2ba47aedf7840e949e7b86c44d3ae859b43d3d7',
    'head/vectors/pq-key-binding-v1.terminal-resolution-vectors.json':
        '215f865a9a77e967c9a63566446b0f53699dc5d059ba6757c8b39ec43f8489d9',
    'head/vectors/pq-key-binding-v1.terminal-signer-vectors.json':
        '6165badfe3c97372e46dcf0150e920fe6b45095426eba79bd7711a60caf18fa4',
    'head/vectors/pq-key-binding-v1.terminal-transfer-vectors.json':
        '5d73334c5f20c6a85cfc135542c81fbfc1693c04bf679a8e8577229eefe74455',
}
BASELINE = {
    'prev-record/output.txt':
        '948d165069f0ea1b2eb7b88265f036e5cedf832adae1e2d6836a25675f7a9679',
}
CHECKERS = {
    'reference/successor_paths_check.py':
        'f9743bed635f5e9458fcc18afb9b08d5edf83a373bed8c2ed2891abd0eb42fa9',
    'reference/terminal_message_check.py':
        '1d6a712e04e976d5b821cbf115da8ffa0c530e2ea07e77ad9d2e8ed186e3175e',
    'reference/terminal_resolution_check.py':
        '2870791777b0666107e70a1201aa85f74928877a5de9e170a9f8e1543fe890d8',
    'reference/terminal_signer_check.py':
        '16b2e577b3146c0c53fa68e46ae665fb66279bdaabc102ded6db2c57f0cad20a',
    'reference/terminal_transfer_check.py':
        'beb09f1673de56d4ef2ffd1db5c626690bd56f0d0ef7a2858b51ed4998b68949',
}
SUPPLEMENT = {
    'PINS.txt':
        '9643e8e9d767fd2c54a9b97095e8a57601798573710b705764033f54b69a18eb',
    'diff-3308489-to-d7dc61d.patch':
        'b8c2d90b5a4f98245802c4ed2acf3a7f1257bf69dbdbcfab28a4b88cf07c5e7a',
    'head/assets-README.md':
        '2b2169c0680dbd0e5827634a78978725680e04add1db2a3ea161066529bc8170',
    'prev-record/README.md':
        '29ab0a03b7a67a603c977fff3d98728522ac8d2d9e85de1f5d29738b0db40b38',
    'prev-record/SHA256SUMS':
        'b7e4a6f31b762684217af27ea7917535577cfd572e3d945207f45122af5e6230',
    'prev-record/SHA256SUMS.ots':
        '15ad2b9b977a1fb34718a66f43d63b449915e4b32b790863d82d84863262e261',
    'prev-record/reproduce.py':
        '9e6b73e1a0635ab6c2cdf5184ad4444cc03a6fd66cf088b82c5cea81f61ed0a7',
}


def pinned(root, manifest):
    raw = {}
    for p, digest in manifest.items():
        b = (root / p).read_bytes()
        require(hashlib.sha256(b).hexdigest() == digest, 'pin: ' + p)
        raw[p] = b
    return raw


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


# Comparison only. Pass stripped vectors to a child with the pinned sources.
REFERENCE_ADAPTER = r'''
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root))
import terminal_resolution_check as res
import terminal_signer_check as signer
import terminal_message_check as msg
import terminal_transfer_check as tr
import successor_paths_check as succ
out = {}
for path, d in json.load(sys.stdin).items():
    family = path.split('pq-key-binding-v1.')[1].split('-vectors')[0]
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



def references(root, data):
    import subprocess
    import tempfile
    files = pinned(root, CHECKERS)
    with tempfile.TemporaryDirectory() as td:
        for p, raw in files.items():
            (Path(td) / Path(p).name).write_bytes(raw)
        cp = subprocess.run([sys.executable, '-I', '-B', '-c', REFERENCE_ADAPTER, td],
                            input=json.dumps(clean(data)).encode('ascii'),
                            capture_output=True, check=True, timeout=30)
        return json.loads(cp.stdout)


def leaves(obj):
    return sum(leaves(v) for v in obj.values()) if isinstance(obj, dict) else 1


def serialized(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode('ascii')


def compare_previous(root, rows, data):
    old = json.loads(pinned(root, BASELINE)['prev-record/output.txt'])
    require(old['head'] == PREVIOUS and set(old['groups']) == set(rows), 'previous corpus')
    shared = data['head/vectors/pq-key-binding-v1.terminal-transfer-vectors.json']['transfer']
    require(serialized(shared) == serialized(old['shared_transfer']), 'shared transfer')
    prefix = {}
    for g, cases in rows.items():
        count = len(old['groups'][g])
        require(len(cases) == count + (2 if g == HELD else 0), 'group length: ' + g)
        prefix[g] = cases[:count]
        for i, case in enumerate(prefix[g]):
            require(serialized(case) == serialized(old['groups'][g][i]),
                    'previous row differs: %s/%d' % (g, i))
    require(len(prefix[HELD]) == 9 and sum(map(len, prefix.values())) == 166, 'previous count')
    return prefix


def main(root, normative_only=False):
    # No expected value or prose label reaches the model.
    raw = pinned(root, NORMATIVE)
    data = {p: json.loads(b) for p, b in raw.items() if p.endswith('.json')}
    groups, changes = calculate(data)
    require(all(changes.values()), 'non-discriminating counterfactual')

    # Only now read the expectations and the published results.
    rows = expected_comparison(data, groups)
    for g, cases in rows.items():
        for c in cases:
            require(c['match'] and serialized(c['derived']) == serialized(c['expected']),
                    'fixture differs: %s/%d' % (g, c['index']))
    previous = compare_previous(root, rows, data)
    summary = {g: dict(cases=len(v), previous_identical=len(previous[g]),
                       matching=sum(c['match'] for c in v),
                       fields=sum(leaves(c['expected']) for c in v)) for g, v in rows.items()}
    totals = {k: sum(q[k] for q in summary.values()) for k in next(iter(summary.values()))}
    delta = rows[HELD][len(previous[HELD]):]
    output = dict(head=HEAD, previous_head=PREVIOUS, totals=totals, groups=summary,
                  previous_groups_sha256=hashlib.sha256(serialized(previous)).hexdigest(),
                  delta_group=HELD, delta=delta, counterfactuals=changes)

    # The patch includes checker code. No patch or checker is needed in
    # normative-only mode. Supplementary files never supply verdicts.
    if not normative_only:
        pinned(root, {p: h for p, h in SUPPLEMENT.items() if (root / p).exists()})
        got = references(root, data)
        require(set(got) == set(rows), 'reference groups')
        matched = {}
        for g, cases in rows.items():
            require(len(got[g]) == len(cases), 'checker count: ' + g)
            for i, c in enumerate(cases):
                require(serialized(got[g][i]) == serialized(c['derived']),
                        'checker differs: %s/%d' % (g, i))
            matched[g] = len(cases)
        output['reference_comparison'] = dict(
            matching=sum(matched.values()), groups=matched,
            delta=[dict(index=c['index'], reference=got[HELD][c['index']]) for c in delta])
    sys.stdout.buffer.write((json.dumps(output, indent=2, sort_keys=True, ensure_ascii=True) + '\n').encode('ascii'))


if __name__ == '__main__':
    try:
        require(len(sys.argv) in (2, 3) and (len(sys.argv) == 2 or sys.argv[2] == '--normative-only'),
                'usage: reproduce.py INPUT_ROOT [--normative-only]')
        main(Path(sys.argv[1]).resolve(), len(sys.argv) == 3)
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)
