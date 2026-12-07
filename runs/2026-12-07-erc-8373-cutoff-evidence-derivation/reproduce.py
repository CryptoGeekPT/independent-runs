#!/usr/bin/env python3
"""Scoped derivation of the cutoff evidence paragraph, PR 2330.
Usage: python -I reproduce.py INPUT_DIRECTORY > output.txt
No reference implementation, network, or external dependencies.
"""
import collections
import hashlib
import json
from pathlib import Path
import sys

PINS = [{'path': 'ERCS/erc-8373.md', 'commit': '7118deaf902d25a05c71cbbd74e3ec4820d8e260', 'blob': '66493101ec23a88f329ab786e488efc87aafefef', 'bytes': '59876', 'sha256': '303314b52442133fcc17ed5456d0fa08d14336f108a92a7fcf539157f2362c8a'}, {'path': 'assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': '16b568c3867557d7745f4b9611bdc780d4cbe3f9', 'bytes': '42287', 'sha256': '9d1c778454343c2e1d2aeef493731b3e1ba9ee6e883a292d0b4075d6662e840e'}, {'path': 'assets/erc-8373/pq-key-binding-v1.holder-cutoff-ignored-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': '06c4983d12620ad5b648a55b5d5fbc0afd0b0e17', 'bytes': '2709', 'sha256': '3ffa18da9f74fafaece9aa3d7fe7f996425b18f8804e08540171912b261f802f'}, {'path': 'assets/erc-8373/pq-key-binding-v1.revocation-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': '1bbf648b7f4deddca94d24c1868f9e1d5c8577bf', 'bytes': '5282', 'sha256': '93ba4aa23aa30d46ced33832625eb7069ec34112497e275fa5fdfcc9a9f490f7'}, {'path': 'assets/erc-8373/pq-key-binding-v1.rotation-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': '37d15f9dc519ecb07b333264480a9e0d3f3e06c6', 'bytes': '5686', 'sha256': '7221aaa34c4b294f45e02d454ca9d0215cdc64c88a3fa6b92ed23ae21154305c'}, {'path': 'assets/erc-8373/pq-key-binding-v2.holder-cutoff-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': 'fa10b3160ec9797e0c7e4581d463c27c6c6c9668', 'bytes': '22659', 'sha256': '658ad71c4ecdda2870da14163e4dc9f7bf6203c9806352dab3d60a819ac66037'}, {'path': 'assets/erc-8373/pq-key-binding-v2.revocation-asof-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': '2dcbd336d9b70008063dbbccdae5d9a6e3367053', 'bytes': '38423', 'sha256': '60277db1632fd62478ffeaacfca19e2afd2c9540b9c6fef9ea715dbf90c33d79'}, {'path': 'assets/erc-8373/pq-key-binding-v2.revocation-order-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': 'd82ed1f20004400cc3edb0123e53ed04ef77d935', 'bytes': '6497', 'sha256': '3596c74149d9bf58e2cf4f07550cf3c5287469d8eb6c58c5a87c32db3156b8df'}, {'path': 'assets/erc-8373/pq-key-binding.unknown-profile-vectors.json', 'commit': '82c4965764958e97a2d8bcd67e347d8c964bd4f3', 'blob': 'a3c9f807bab8126a1874326b8c86083ab0440a2c', 'bytes': '4289', 'sha256': '372fa8b2162128b4fa4546be781e190c034a5c98d720486b55d0332d11d3f258'}]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(root):
    data = {}
    for p in PINS:
        b = (root / p['path']).read_bytes()
        require(len(b) == int(p['bytes']), 'size: ' + p['path'])
        require(hashlib.sha256(b).hexdigest() == p['sha256'],
                'sha256: ' + p['path'])
        require(hashlib.sha1(b'blob ' + str(len(b)).encode('ascii') +
                             b'\0' + b).hexdigest() == p['blob'],
                'blob: ' + p['path'])
        data[p['path']] = b
    return data


def derive(case, suite):
    # Only effective fixture inputs; expected and narrative annotations
    # are not passed to this function. List order stipulates a chain.
    a = case['artifact']
    t = a['anchor_time']
    C = case.get('consumer_cutoff', suite.get('consumer_cutoff'))
    profile = case.get('profile', suite['profile']).split('/')[0]
    bs = case.get('bindings', suite.get('bindings'))
    rs = case.get('revocations', suite.get('revocations', []))
    q = a.get('pq_companion')
    present = q is not None and q.get('present') is True
    unchecked = present and q.get('valid') is None
    out = dict(profile=profile, t=t, C=C, H=None, C_eff=None,
               state=None, resolved=None, companion_present=present,
               companion_unchecked=unchecked, intervals=[])

    def stop(cause, lines, detail):
        return dict(out, scope='outside', cause=cause, clauses=lines,
                    detail=detail, decision='REJECT', evidence='unverifiable',
                    basis='input_derived')

    def finish(state, decision, evidence, cause, lines):
        return dict(out, state=state, decision=decision, evidence=evidence,
                    cause=cause, clauses=lines,
                    scope='paragraph' if decision == 'REJECT' else 'admitted',
                    basis='input_derived')

    if not a['anchored']:
        return stop('artifact_anchor_unavailable', [258, 265], 'anchored=false')
    if profile not in ('pq_key_binding.v1', 'pq_key_binding.v2'):
        return stop('unknown_profile', [156, 259], 'unsupported fixture profile')
    if bs is None:
        return stop('chain_unavailable', [259, 265], 'bindings=null')
    if not bs:
        return finish('empty_chain', 'REJECT', 'refuted', 'empty_chain', [140])
    anchored = [b for b in bs if b.get('binding_anchor_time') is not None]
    if not anchored:
        return stop('binding_anchor_unavailable', [183, 259, 265],
                    'nonempty chain, no anchored binding')
    v2 = profile.endswith('.v2')
    visible = [b for b in anchored if not v2 or b['binding_anchor_time'] <= t]
    previous = None
    for b in visible:
        A = b['binding_anchor_time']
        act = b.get('activated_at', A)
        B = max(A, act)
        r = [x['revocation_anchor_time'] for x in rs
             if x['revokes_content_address'] == b.get('content_address')]
        if b.get('revoked_at') is not None:
            r.append(b['revoked_at'])
        R = min(r) if r else None
        interval = dict(name=b['name'], A=A, B=B, R=R)
        out['intervals'].append(interval)
        if act < A:
            return stop('activation_before_anchor', [164, 167, 183],
                        'activated_at < A')
        if previous is not None:
            if A <= previous['A']:
                return stop('anchor_not_forward', [167, 183], 'A <= predecessor A')
            if B < previous['B']:
                return stop('activation_not_forward', [167, 183], 'B < predecessor B')
        previous = interval
        if R is not None and R < B:
            if t >= max(A, R):
                return stop('revocation_before_activation', [166, 183],
                            'R < B and t >= max(A,R)')
            interval['R'] = None
        elif v2 and R is not None and R > t:
            interval['R'] = None
    eligible = [(b, i) for b, i in zip(visible, out['intervals']) if i['B'] <= t]
    if not eligible:
        state = 'pre_baseline'
        governing = None
    else:
        governing, interval = eligible[-1]
        if interval['R'] is not None and interval['R'] <= t:
            state = 'authority_revoked'
            governing = None
        else:
            state = 'in_force'
            out['resolved'] = governing['name']
    out['state'] = state
    dates = []
    if v2:
        for b in anchored:
            A = b['binding_anchor_time']
            if A < t and 'holder_cutoff' in b:
                S = b['holder_cutoff']
                if type(S) is not int:
                    return stop('malformed_holder_cutoff', [160, 260],
                                'applicable holder_cutoff is not an integer')
                dates.append(max(S, A))
    H = min(dates) if dates else None
    E = min(C, H) if H is not None else C
    out.update(H=H, C_eff=E, applicable_holder_dates=dates)
    if state == 'authority_revoked':
        return finish(state, 'REJECT', 'refuted', 'authority_revoked', [135, 140, 191, 193])
    if state == 'pre_baseline':
        return finish(state, 'ADMIT' if t < E else 'REJECT',
                      'verified' if t < E else 'refuted',
                      'pre_baseline_before' if t < E else 'pre_baseline_after',
                      [134, 140, 189, 261])
    if t < E:
        return finish(state, 'ADMIT', 'verified', 'in_force_before', [136, 262])
    if not present:
        return finish(state, 'REJECT', 'refuted', 'companion_absent', [136, 140, 263])
    if unchecked:
        return finish(state, 'REJECT', 'unverifiable', 'companion_unchecked', [140, 263, 265])
    if q['valid'] is False:
        return finish(state, 'REJECT', 'refuted', 'companion_invalid', [136, 140, 263])
    require(q['valid'] is True, 'unexpected companion fixture shape')
    if q['pq_pubkey'] != governing['pq_pubkey']:
        return finish(state, 'REJECT', 'refuted', 'companion_wrong_key', [140, 142, 263])
    return finish(state, 'ADMIT', 'verified', 'valid_companion', [136, 263])


def main(root):
    data = load(root)
    records, comparisons = [], []
    for p in PINS[1:]:
        suite = json.loads(data[p['path']])
        defaults = {k: suite[k] for k in ('profile', 'bindings', 'revocations',
                                        'consumer_cutoff') if k in suite}
        for i, c in enumerate(suite['cases'], 1):
            inputs = {k: c[k] for k in ('profile', 'bindings', 'revocations',
                                       'consumer_cutoff', 'artifact') if k in c}
            r = derive(inputs, defaults)
            r.update(file=p['path'], case=i)
            records.append(r)
            comparisons.append((c, r))
    # No expected field has been consulted before this point.
    for c, r in comparisons:
        e = c['expected']
        r['frozen'] = {k: e[k] for k in ('decision', 'evidence')}
        r['match'] = all(r[k] == e[k] for k in ('decision', 'evidence'))
        if r['scope'] == 'paragraph' and r['profile'].endswith('.v2'):
            r['effective_cutoff_needed'] = (r['C_eff'] is not None and
                r['C_eff'] <= r['t'] < r['C'] and r['cause'].startswith('companion_'))
    counts = collections.Counter(r['scope'] for r in records)
    causes = {s: dict(collections.Counter(r['cause'] for r in records if r['scope'] == s))
              for s in sorted(counts)}
    # Synthetic scope witnesses, not frozen vectors. Preserve the historical
    # unqualified reading at 9fb2435 and test the explicit guard at 7118dea.
    paragraph = data[PINS[0]['path']].decode('utf-8').splitlines()[139]
    require('For an `in_force` artifact at or after the cutoff, a companion '
            'that is present but cannot be checked makes the evidence '
            '`unverifiable`, as for any step that cannot be completed.' in paragraph,
            'missing scoped second sentence at L140')
    require('Under `pq_key_binding.v2`, the cutoff here is `C_eff`.' in paragraph,
            'missing effective cutoff at L140')
    b = dict(name='genesis', pq_pubkey='synthetic-key', binding_anchor_time=20)
    q = dict(present=True, pq_pubkey='synthetic-key')
    witnesses = []
    for name, bindings, t, C in (
        ('pre_baseline_after', [b], 10, 5),
        ('authority_revoked', [dict(b, revoked_at=30)], 30, 100),
        ('empty_chain', [], 30, 100),
        ('in_force_before', [b], 25, 100),
        ('in_force_after', [b], 25, 25),
    ):
        for profile in ('pq_key_binding.v1', 'pq_key_binding.v2'):
            r = derive(dict(bindings=bindings, consumer_cutoff=C,
                            artifact=dict(anchor_time=t, anchored=True,
                                          pq_companion=q)), dict(profile=profile))
            # A sentence outside its guard makes no evidence assignment.
            applies = (r['state'] == 'in_force' and r['C_eff'] is not None
                       and r['t'] >= r['C_eff'] and r['companion_unchecked'])
            scoped_assignment = 'unverifiable' if applies else None
            witnesses.append(dict(name=name, ordered_reading=r,
                                  unqualified_second_sentence='unverifiable',
                                  evidence_conflict=r['evidence'] != 'unverifiable',
                                  scoped_second_sentence_applies=applies,
                                  scoped_second_sentence=scoped_assignment,
                                  scoped_evidence_conflict=(applies and
                                      scoped_assignment != r['evidence'])))
    historical_conflicts = sum(w['evidence_conflict'] for w in witnesses)
    scoped_conflicts = sum(w['scoped_evidence_conflict'] for w in witnesses)
    scoped_applications = sum(w['scoped_second_sentence_applies'] for w in witnesses)
    require((historical_conflicts, scoped_conflicts, scoped_applications) == (8, 0, 2),
            'unexpected scope witness results')
    result = dict(pins=PINS, records=records, counts=dict(counts), causes=causes,
                  synthetic_scope_witnesses=witnesses,
                  synthetic_scope_summary=dict(
                      unqualified_head='9fb243579b3e44ae8de88ed3bbc16dafb01e9f94',
                      scoped_head=PINS[0]['commit'],
                      historical_conflicts=historical_conflicts,
                      scoped_conflicts=scoped_conflicts,
                      scoped_applications=scoped_applications),
                  classification=dict(category='EXPLICITATION_OF_FROZEN_EXPECTATIONS',
                      impact='IDENTICAL_ON_FROZEN_INPUTS',
                      ambiguity='SECOND_SENTENCE_SCOPE_CLOSED'),
                  matched=sum(r['match'] for r in records), total=len(records),
                  unchecked_admitted=sum(r['companion_unchecked'] for r in records
                                         if r['scope'] == 'admitted'),
                  effective_cutoff_needed=sum(r.get('effective_cutoff_needed', False)
                                              for r in records))
    sys.stdout.buffer.write((json.dumps(result, indent=2, sort_keys=True,
                                       ensure_ascii=True) + '\n').encode('ascii'))
    return 0 if all(r['match'] for r in records) else 1


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 2, 'usage: reproduce.py INPUT_DIRECTORY')
        sys.exit(main(Path(sys.argv[1])))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print('STOP: ' + str(exc), file=sys.stderr)
        sys.exit(2)
