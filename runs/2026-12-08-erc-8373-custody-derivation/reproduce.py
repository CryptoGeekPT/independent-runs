#!/usr/bin/env python3
"""Scoped independent normative derivation, not a general ERC verifier. Standard library only."""
import hashlib
import json
from pathlib import Path
import sys

PINS = {
    'base/erc-8373.md': (59669, '2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c', '4304718a532b7a3f49077050f0dfef9c22b29db1'),
    'base/README.md': (12646, '65b97fb67a46f2ea81b2c99adc22aeddffd4db0b9fde3b006419fe0f987d28e7', 'b626be3338da7e8f2f62e5cf805e7c6d281c1c23'),
    'head/erc-8373.md': (60891, 'cabbdce369fdaf381bb6bb428077e49ef96a0e11a84950fe01f81de6adbcd606', '2e3c66a8fd49c11865f0c7b3d9239e2fb7fd3033'),
    'head/README.md': (13721, 'f999b4342e4c0f960e30df718183f45f46f2c379368c80f13590caf5c50dbb97', '029ad1516eb5d08844d14789f177aca489532c40'),
    'head/pq-key-binding-v1.custody-vectors.json': (21018, 'eae92f86d2200f3d2a5c5d61dfded929942ac4b7d9d50bd352a163c17048b695', '023b0a4e3b2da54f2aa666fa88f4cfd629a81532'),
    'ref-erc8547/erc-8547.md': (37295, 'b6d02124c263492f1dd2f246b847f4984fa43db0220fa5bc14a8c53d7b2857e2', 'c3da9a453b54269f285ba1c063c19daeec5d97f9'),
    'head-previous/erc-8373.md': (60867, 'b87fc374117e56a6c60b4539fe92d578a8be90af7dae451f8d07213b18ae676b', '7988ce0f0266d00701cca82ee8aa26a83497d82b'),
    'head-previous/README.md': (13717, 'c581348d6abcefaa0759c13cdde0984fab97f28879b904f9196f245670507bf5', '8cfdc9cb2f9e339573b3e2495cc83e633d903c70'),
    'head-previous/pq-key-binding-v1.custody-vectors.json': (21014, '61496ccfbddd2866dc01ce93f060c75d87b318cbf9005e6c2af44b09b0f2be47', 'ccb96c6f8c4402050361bd0d3a8503a8a139aeef'),
    'ref-erc8547-previous/erc-8547.md': (35500, '2dea1b784131090fe9a8746f90b122b697cf9886bbfd143efa9a11424583e841', '1913c2218d30f0bf4a536fbcf2be16a574176fb3'),
}
BASE = '26d98cf60817ded11bf7a2fe56b964071fca908d'
HEAD = 'd49809feab495cefec2a4f4d8b2e10f4ec459290'
REF = '2b2afea0c990c8adeba5e7ac2ec7d89215b8b60b'
PREVIOUS_HEAD = '44f18e30886c0dc4ad782aef4601c380fca5deb2'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_inputs(root):
    data = {}
    for path, (size, sha, blob) in PINS.items():
        raw = (root / path).read_bytes()
        require(len(raw) == size and hashlib.sha256(raw).hexdigest() == sha,
                'input identity mismatch: ' + path)
        require(hashlib.sha1(b'blob ' + str(size).encode('ascii') + b'\0' + raw).hexdigest() == blob,
                'blob mismatch: ' + path)
        data[path] = raw
    return data


def check_text(data):
    base = data['base/erc-8373.md']
    head = data['head/erc-8373.md']
    start = head.index(b'### Ownership changes\n')
    end = head.index(b'### Recovery classes\n', start)
    row = b'| Ownership changes | `pq-key-binding-v1.custody-vectors.json` |\n'
    require(head.count(row) == 1, 'normative table row')
    require((head[:start] + head[end:]).replace(row, b'') == base,
            'unexpected specification change')
    base_readme = data['base/README.md']
    head_readme = data['head/README.md']
    added = [line for line in head_readme.splitlines(keepends=True)
             if line.startswith(b'| Ownership changes |')]
    require(len(added) == 1, 'asset README custody row')
    commands = (b'python3 cutoff_enforce.py pq-key-binding-v1.custody-vectors.json\n'
                b'python3 custody_check.py --mutants\n')
    require(head_readme.count(commands) == 1 and
            head_readme.replace(added[0], b'', 1).replace(commands, b'', 1) == base_readme,
            'unexpected asset README change')
    previous = data['head-previous/erc-8373.md'].splitlines()
    current = head.splitlines()
    require(len(previous) == len(current), 'ERC line count changed')
    changed = [i + 1 for i, (a, b) in enumerate(zip(previous, current)) if a != b]
    require(changed == [202, 204], 'unexpected ERC delta')
    old_phrase = b"first Transfer away from the bound key after a binding's activation boundary"
    new_phrase = b"first Transfer away from the bound key after the binding's anchoring transaction"
    prior_readme = data['head-previous/README.md']
    require(prior_readme.count(old_phrase) == 1 and
            prior_readme.replace(old_phrase, new_phrase) == head_readme,
            'unexpected asset README delta')
    prior_ref = data['ref-erc8547-previous/erc-8547.md'].splitlines()
    current_ref = data['ref-erc8547/erc-8547.md'].splitlines()
    require(prior_ref[82:97] == current_ref[82:97] and
            prior_ref[231:243] == current_ref[231:243], 'external rule changed')
    # Three wallet-set hunks, including extensions of existing lines.
    import difflib
    hunks = [(tag, a+1, b, c+1, d) for tag,a,b,c,d in
             difflib.SequenceMatcher(None, prior_ref, current_ref, autojunk=False).get_opcodes()
             if tag != 'equal']
    return {'ownership_section_lines': [198, 204], 'table_row_line': 333,
            'only_additions': True, 'base_reconstructed_byte_identically': True,
            'asset_readme_base_reconstructed_byte_identically': True,
            'previous_head_changed_lines': changed,
            'previous_asset_readme_only_reference_changed': True,
            'informative_reference_rule_unchanged': True,
            'informative_reference_delta_hunks': hunks}


def project(case, default_bindings, cutoff):
    # Explicit whitelist. No identity, expected, authority column or note.
    bindings = []
    for b in case.get('bindings', default_bindings):
        require(set(b) <= {'name', 'secp256k1_pubkey', 'pq_pubkey', 'algorithm',
                           'binding_anchor_time', 'activated_at', 'note'}, 'unsupported binding shape')
        bindings.append({k: b[k] for k in ('name', 'secp256k1_pubkey', 'pq_pubkey',
                         'algorithm', 'binding_anchor_time', 'activated_at') if k in b})
    a = case['artifact']
    require(set(a) == {'anchor_time', 'anchored', 'pq_companion'}, 'unsupported artifact shape')
    p = a['pq_companion']
    if p is not None:
        require(set(p) == {'present', 'valid', 'pq_pubkey'}, 'unsupported companion shape')
        p = {k: p[k] for k in ('present', 'valid', 'pq_pubkey')}
    require(not (set(case) - {'name', 'bindings', 'identity', 'artifact', 'expected',
                             'erc8547_anchor_time_authority', 'note', 'consumer_cutoff'}), 'unsupported case shape')
    return {'bindings': bindings, 't': a['anchor_time'], 'anchored': a['anchored'],
            'companion': p, 'C': case.get('consumer_cutoff', cutoff)}


def resolve(x):
    require(x['anchored'] is True and type(x['t']) is int and type(x['C']) is int,
            'outside stipulated artifact scope')
    chain = []
    for b in x['bindings']:
        A = b['binding_anchor_time']
        act = b.get('activated_at', A)
        require(type(A) is int and type(act) is int and act >= A, 'outside activation scope')
        B = max(A, act)
        if chain:
            require(A > chain[-1]['A'] and B >= chain[-1]['B'], 'nonlinear times')
            require(b['secp256k1_pubkey'] == chain[-1]['classical'], 'outside single classical identity scope')
        chain.append({'name': b['name'], 'A': A, 'B': B, 'pq': b['pq_pubkey'],
                      'classical': b['secp256k1_pubkey']})
    require(chain and len({b['name'] for b in chain}) == len(chain), 'outside chain scope')
    eligible = [b for b in chain if b['B'] <= x['t']]
    return chain, eligible[-1] if eligible else None


def derive8373(x, revocations=None):
    # Derive the cutoff result from the reviewed head for the supplied shape.
    # revocations is supplied ONLY for the explicitly non-normative mutant.
    chain, g = resolve(x)
    t, C, p = x['t'], x['C'], x['companion']
    R = (revocations or {}).get(g['name']) if g else None
    if g is None:
        state = 'pre_baseline'
    elif R is not None and R <= t:
        require(R >= g['B'], 'mutant malformed ordering outside scope')
        state = 'authority_revoked'
        g = None
    else:
        state = 'in_force'
    if state == 'authority_revoked':
        decision, evidence, rule = 'REJECT', 'refuted', None
    elif t < C:
        decision, evidence = 'ADMIT', 'verified'
        rule = 'anchored_before_cutoff' if g else 'pre_baseline_legacy_admit'
    elif g and p and p['present'] is True and p['valid'] is True and p['pq_pubkey'] == g['pq']:
        decision, evidence, rule = 'ADMIT', 'verified', 'valid_pq_companion'
    else:
        decision, evidence, rule = 'REJECT', 'refuted', 'post_cutoff_no_valid_companion'
    return {'state': state, 'chain': chain, 't': t, 'C': C,
            'result': {'decision': decision, 'evidence': evidence,
                       'resolved': g['name'] if g else None, 'rule': rule,
                       'resolution_reason': 'resolved_at_anchor_time' if g else None}}


def transfer_history(identity):
    owner = identity['initial_owner']
    out = []
    previous = None
    for tr in identity['transfers']:
        T = tr['time']
        require(type(T) is int and (previous is None or T > previous), 'ambiguous transfer order')
        require(tr['from'] == owner and tr['to'] != owner, 'inconsistent owner history')
        out.append({'time': T, 'from': owner, 'to': tr['to']})
        owner, previous = tr['to'], T
    return identity['initial_owner'], out


def transfer_precedes_anchor(tr, binding):
    # Time alone cannot establish equal-time ordering. This record stipulates
    # the sole equal-time event to be the inbound transfer before anchoring.
    if tr['time'] == binding['A']:
        require(tr['to'] == binding['classical'] and tr['from'] != binding['classical'],
                'equal-time order outside stipulated inbound fixture')
        return True
    return tr['time'] < binding['A']


def derive8547(x, initial, transfers):
    # Informative only. L83-97: owner at anchoring transaction position;
    # authority starts at B, ends at first outgoing transfer AFTER anchoring.
    chain, g = resolve(x)
    if g is None:
        return {'authority': False, 'reason': 'not_yet_in_force'}
    owner = initial
    after_anchor = []
    equal_time_inbound = False
    for tr in transfers:
        if transfer_precedes_anchor(tr, g):
            owner = tr['to']
            equal_time_inbound |= tr['time'] == g['A']
        else:
            after_anchor.append(tr)
    require(owner == g['classical'], 'binding owner at anchor mismatch')
    endings = [tr['time'] for tr in after_anchor if tr['from'] == g['classical']]
    end = min(endings) if endings else None
    return {'authority': end is None or x['t'] < end, 'binding': g['name'],
            'owner_at_binding_anchor': owner, 'A': g['A'], 'B': g['B'],
            'first_transfer_away_after_anchor': end,
            'equal_time_inbound_precedes_anchor_stipulated': equal_time_inbound,
            't': x['t'], 'reason': 'ended_by_transfer' if end is not None and x['t'] >= end else 'within_authority_interval'}


def transfer_as_revocation(x, transfers):
    # Non-normative counterfactual: turn a transfer into a revocation of
    # the binding eligible at that transaction position, even without PQ
    # authorization. Never revoke a binding not yet anchored at that position.
    # A later admitted successor still governs at B.
    chain, _ = resolve(x)
    revocations = {}
    for tr in transfers:
        eligible = [b for b in chain if b['B'] <= tr['time']
                    and not transfer_precedes_anchor(tr, b)]
        if eligible:
            name = eligible[-1]['name']
            revocations.setdefault(name, tr['time'])
    result = derive8373(x, revocations)
    return {'synthetic_revocations': revocations, 'state': result['state'],
            'decision': result['result']['decision'], 'evidence': result['result']['evidence'],
            'resolved': result['result']['resolved']}


def main(root):
    data = read_inputs(root)
    diff = check_text(data)
    doc = json.loads(data['head/pq-key-binding-v1.custody-vectors.json'])
    require(doc['profile'] == 'pq_key_binding.v1/cutoff-enforcement' and doc['consumer_cutoff'] == 1800,
            'profile or cutoff mismatch')
    cases = doc['cases']
    require(len(cases) == 12, 'case count')
    xs = [project(c, doc['bindings'], doc['consumer_cutoff']) for c in cases]
    # All normative derivations completed without consulting ownership.
    head_results = [derive8373(x) for x in xs]
    # Separate ownership-dependent phase, never fed back into ERC-8373.
    histories = [transfer_history(c['identity']) for c in cases]
    auth = [derive8547(x, *h) for x, h in zip(xs, histories)]
    mutants = [transfer_as_revocation(x, h[1]) for x, h in zip(xs, histories)]
    # Non-normative companion counterfactuals, before comparison.
    skip = []
    anykey = []
    for x in xs:
        _, g = resolve(x)
        require(g is not None, 'fixture outside companion counterfactual scope')
        bypass = dict(x, companion={'present': True, 'valid': True, 'pq_pubkey': g['pq']})
        skip.append(derive8373(bypass)['result'])
        p = x['companion']
        other = dict(x, companion=dict(p, pq_pubkey=g['pq']) if p else None)
        anykey.append(derive8373(other)['result'])
    # Compare only after all calculations. No copying of descriptive metadata.
    previous = json.loads(data['head-previous/pq-key-binding-v1.custody-vectors.json'])
    require(len(previous['cases']) == 12 and previous['cases'] == cases,
            'previous twelve cases changed')
    require({k: v for k, v in previous.items() if k != 'description'} ==
            {k: v for k, v in doc.items() if k != 'description'},
            'unexpected vector delta')
    require(previous['description'].replace("after a binding's activation boundary",
            "after the binding's anchoring transaction") == doc['description'],
            'unexpected vector description delta')
    new_ref = data['ref-erc8547/erc-8547.md']
    require(b'until the first transfer of the identity away from the bound key after its anchoring transaction' in new_ref,
            'external authority boundary text mismatch')
    aligned = {'specification': b"away from the bound key after the binding's anchoring transaction" in data['head/erc-8373.md'],
               'vector_description': "away from the bound key after the binding's anchoring transaction" in doc['description'],
               'asset_readme': b"away from the bound key after the binding's anchoring transaction" in data['head/README.md']}
    require(all(aligned.values()), 'reference alignment mismatch')
    require(b'This ERC specifies no proof-of-possession route for a contract address.' in data['head/erc-8373.md'],
            'contract address scope mismatch')
    records = []
    for i, (c, d, a, m) in enumerate(zip(cases, head_results, auth, mutants)):
        exp = c['expected']
        require(set(exp) == set(d['result']), 'unexpected comparison fields')
        comparisons = {k: d['result'][k] == exp[k] for k in sorted(exp)}
        authority_match = a['authority'] == c['erc8547_anchor_time_authority']
        records.append({'index_zero_based': i, 'head': d,
                        'classification': {'normative_category': 'EXISTING_BEHAVIOR',
                                           'behavioral_impact': 'IDENTICAL_ON_MODELED_INPUTS',
                                           'ambiguity': 'NONE_FOR_STIPULATED_RESOLUTION_AND_DECISION',
                                           'applicability': 'admitted_authenticated_chain_and_stipulated_checks'},
                        'expected': exp, 'matches': comparisons,
                        'informative_8547': a, 'informative_expected': c['erc8547_anchor_time_authority'],
                        'informative_match': authority_match,
                        'transfer_as_revocation': m,
                        'skip_companion': skip[i], 'accept_any_key': anykey[i],
                        'mutant_changes_decision': m['decision'] != d['result']['decision']})
    result = {'base_commit': BASE, 'head_commit': HEAD, 'informative_commit': REF,
              'profile': doc['profile'], 'diff': diff,
              'previous_head_commit': PREVIOUS_HEAD,
              'previous_cases_unchanged': True, 'aligned_8547_rule_references': aligned,
              'closed_reservations': ['L204_contract_address_scope', '8547_stale_reference_wording'],
              'scope_reservations': ['L200_editorial_suggestion_only',
                                     '8547_cases_8_and_11_order_stipulated_not_authenticated',
                                     'identity_and_terminality_open',
                                     'cross_PR_2339_reconciliation_open'],
              'prior_exposure': 'expected_results_and_third_party_reviews_previously_visible; not blinded',
              'field_status': {'decision': 'normative_conditional', 'resolved': 'normative_binding_fixture_name',
                               'evidence': 'reasoned_projection_under_stipulated_checks_and_cutoff',
                               'rule': 'diagnostic_projection', 'resolution_reason': 'diagnostic_projection'},
              'case_count': len(records), 'records': records,
              'summary': {'case_matches': sum(all(r['matches'].values()) for r in records),
                          'field_matches': sum(sum(r['matches'].values()) for r in records),
                          'all_expected_decisions_admit': all(r['expected']['decision'] == 'ADMIT' for r in records),
                          'admit_all_decision_only_matches': sum(r['expected']['decision'] == 'ADMIT' for r in records),
                          'informative_matches': sum(r['informative_match'] for r in records),
                          'mutant_changed_cases': [r['index_zero_based'] for r in records if r['mutant_changes_decision']],
                          'mutant_controls': [r['index_zero_based'] for r in records if not r['mutant_changes_decision'] and r['head']['result']['decision'] == 'ADMIT'],
                          'already_rejected': [r['index_zero_based'] for r in records if r['head']['result']['decision'] == 'REJECT'],
                          'skip_companion_changed_cases': [i for i, r in enumerate(records) if skip[i]['decision'] != r['head']['result']['decision']],
                          'accept_any_key_changed_cases': [i for i, r in enumerate(records) if anykey[i]['decision'] != r['head']['result']['decision']],
                          'skip_companion_original_nine_fields_matched': sum(sum(skip[i][k] == records[i]['expected'][k] for k in records[i]['expected']) for i in range(9))}}
    sys.stdout.buffer.write((json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True) + '\n').encode('ascii'))
    return 0 if all(all(r['matches'].values()) and r['informative_match'] for r in records) else 1


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 2, 'usage: python -I reproduce.py INPUT_DIRECTORY')
        sys.exit(main(Path(sys.argv[1])))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
