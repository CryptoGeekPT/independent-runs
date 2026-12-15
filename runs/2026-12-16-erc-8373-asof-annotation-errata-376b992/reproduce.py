#!/usr/bin/env python3
"""Independent derivation of the pinned v1 annotation projections."""
import hashlib
import json
from pathlib import Path
import sys

PINS = {'base/pq-key-binding-v2.revocation-asof-vectors.json': '60277db1632fd62478ffeaacfca19e2afd2c9540b9c6fef9ea715dbf90c33d79',
 'head/erc-8373.md': '2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c',
 'head/pq-key-binding-v1.cutoff-vectors.json': '9d1c778454343c2e1d2aeef493731b3e1ba9ee6e883a292d0b4075d6662e840e',
 'head/pq-key-binding-v2.revocation-asof-vectors.json': '0e5336fd9f385aa493570fcee8e4ea8b80155e25746c6504bf6a06a7b36cfcbc'}
BASE = 'b336f7b5a33164f07e3bbc5e72e88a510b7cc672'
HEAD = '376b992551f8cf7f03a2d9099e2c61fc41573fb4'
ASOF = 'pq-key-binding-v2.revocation-asof-vectors.json'
CUTOFF = 'pq-key-binding-v1.cutoff-vectors.json'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inputs(case, doc):
    # The profile is fixed by the comparison, not the fixture's profile name.
    # Do not read descriptions, expected fields or either annotation here.
    return {k: case.get(k, doc.get(k, [] if k == 'revocations' else None))
            for k in ('bindings', 'artifact', 'consumer_cutoff', 'revocations')}


def derive(x, whole_chain=False):
    # L184-196, L259-268, L294. Pre-cutoff/classical path and malformation
    # precedence only. No actual signatures, anchor proofs or PQ validation.
    t, C = x['artifact']['anchor_time'], x['consumer_cutoff']
    require(x['artifact']['anchored'] is True and
            x['artifact']['pq_companion'] is None, 'artifact outside model')
    require(type(t) is int and type(C) is int, 'time format')
    chain = []
    issues = []
    for b in x['bindings']:
        a = b['binding_anchor_time']
        if a is None:
            continue
        act = b.get('activated_at', a)
        require(type(a) is int and type(act) is int, 'binding time format')
        B = max(a, act)
        revs = [b['revoked_at']] if b.get('revoked_at') is not None else []
        revs += [r['revocation_anchor_time'] for r in x['revocations']
                 if r['revokes_content_address'] == b.get('content_address')]
        R = min(revs, default=None)
        if act < a:
            issues.append(dict(kind='activation_before_anchor', anchor=a, applies=True))
        if chain and (a <= chain[-1]['A'] or B < chain[-1]['B']):
            issues.append(dict(kind='nonforward_chain', anchor=a, applies=True))
        if 'predecessor_content_address' in b:
            pred = chain[-1]['content_address'] if chain else None
            if b['predecessor_content_address'] != pred:
                issues.append(dict(kind='predecessor_mismatch', anchor=a, applies=True))
        if R is not None and R < B:
            start = max(R, a)
            issues.append(dict(kind='R_lt_B', R=R, A=a, B=B,
                               start=start, applies=whole_chain or t >= start))
            # Before the scoped malformation starts, resolve as if the
            # offending revocation did not exist, L184.
            if not whole_chain and t < start:
                R = None
        chain.append(dict(name=b['name'], content_address=b.get('content_address'),
                          A=a, B=B, R=R))
    selected = next((b for b in reversed(chain) if b['B'] <= t), None)
    if not x['bindings']:
        rule, evidence = 'no_bindings_in_chain', 'refuted'
        reason = rule
        resolved = None
    elif not chain:
        rule, evidence = 'binding_anchor_unavailable', 'unverifiable'
        reason = rule
        resolved = None
    elif any(i['applies'] for i in issues):
        rule, evidence = 'chain_malformed', 'unverifiable'
        reason = rule
        resolved = None
    elif selected is None:
        require(t < C, 'post-cutoff pre-baseline outside model')
        rule, evidence = 'pre_baseline_legacy_admit', 'verified'
        reason = 'pre_baseline'
        resolved = None
    elif selected['R'] is not None and t >= selected['R']:
        rule, evidence = 'no_in_force_binding', 'refuted'
        reason = rule
        resolved = None
    else:
        require(t < C, 'post-cutoff in-force outside model')
        rule, evidence = 'anchored_before_cutoff', 'verified'
        reason = 'resolved_at_anchor_time'
        resolved = selected['name']
    return dict(result=dict(rule=rule, evidence=evidence,
                            decision='ADMIT' if evidence == 'verified' else 'REJECT'),
                resolved=resolved, resolution_reason=reason,
                normalized_chain=chain, malformations=issues,
                lines='184-196,259-268,294' if chain else '170,184,266')


def diff(a, b, path=''):
    if type(a) is not type(b):
        return [dict(path=path, before=a, after=b)]
    if isinstance(a, dict):
        out = []
        for k in sorted(a.keys() | b.keys()):
            p = path + '/' + k
            if k not in a or k not in b:
                out.append(dict(path=p, before=a.get(k), after=b.get(k),
                                before_present=k in a, after_present=k in b))
            else:
                out.extend(diff(a[k], b[k], p))
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return [dict(path=path, before=a, after=b)]
        return [v for i, (aa, bb) in enumerate(zip(a,b))
                for v in diff(aa,bb,path+'/'+str(i))]
    return [] if a == b else [dict(path=path, before=a, after=b)]


def main(root):
    raw = {}
    for p, h in PINS.items():
        raw[p] = (root / p).read_bytes()
        require(hashlib.sha256(raw[p]).hexdigest() == h, 'pin: '+p)
    old, new, frozen = (json.loads(raw[p]) for p in
                        ('base/'+ASOF, 'head/'+ASOF, 'head/'+CUTOFF))
    xs = [inputs(c,new) for c in new['cases']]
    live = [derive(x) for x in xs]
    literal = [derive(x, True) for x in xs]
    # Derivations complete before reading annotation/expected values.
    changes = diff(old,new)
    # Keep a byte-level identity for the changed description rather than
    # reproducing unrelated historical discussion references in output.
    for change in changes:
        if change['path'] == '/description':
            for k in ('before', 'after'):
                change[k+'_sha256'] = hashlib.sha256(change.pop(k).encode('utf-8')).hexdigest()
    rows = []
    twins = []
    near = []
    for i, (x, a, l, c) in enumerate(zip(xs,live,literal,new['cases'])):
        # Explicit comparison only; never feed these fields to derive().
        old_annotation = old['cases'][i]['whole_chain_v1']
        ann = c['whole_chain_v1']
        lit = c.get('whole_chain_rule_gives')
        altered = dict(c, whole_chain_v1={'decision':'POISON'},
                       whole_chain_rule_gives={'decision':'POISON'})
        stripped = {k:v for k,v in c.items() if k not in
                    ('whole_chain_v1','whole_chain_rule_gives')}
        require(inputs(altered,new) == inputs(stripped,new) == x, 'input interference')
        require(derive(inputs(altered,new)) == derive(inputs(stripped,new)) == a,
                'decision interference')
        rows.append(dict(index=i,input=x,derived_v1=a,derived_literal=l,
                         base_annotation=old_annotation,head_annotation=ann,
                         match=ann==a['result'],literal_annotation=lit,
                         literal_match=None if lit is None else lit==l['result'],
                         poison_and_removal_unchanged=True))
        for j, fc in enumerate(frozen['cases']):
            fx = inputs(fc,frozen)
            if x == fx or {k:v for k,v in x.items() if k!='consumer_cutoff'} == {
                    k:v for k,v in fx.items() if k!='consumer_cutoff'}:
                fd = derive(fx)
                expected = fc['expected']
                projected = dict(fd['result'], resolved=fd['resolved'],
                                 resolution_reason=fd['resolution_reason'])
                entry = dict(asof=i, cutoff=j, asof_C=x['consumer_cutoff'],
                             frozen_C=fx['consumer_cutoff'], frozen_derived=projected,
                             frozen_expected=expected, frozen_match=projected==expected,
                             v1_annotation_match=fd['result']==ann)
                (twins if x==fx else near).append(entry)
    differing = [i for i,(a,l) in enumerate(zip(live,literal))
                 if a['result'] != l['result']]
    spec = raw['head/erc-8373.md'].decode().splitlines()
    require('later of `R` and the target\'s anchor time' in spec[183], 'L184 pin')
    require('v1 keeps its cases as published' in spec[293], 'L294 pin')
    description = new['description']
    require('later of R and the target\'s anchor time' in description and
            'no published profile returns as a rule' in description and
            'cases '+', '.join(map(str,differing)) in description,
            'description content')
    out = dict(head=HEAD,base=BASE,semantic_diff=changes,annotations=rows,
               differing_literal_indices=differing,exact_input_twins=twins,
               different_cutoff_controls=near,
               description_matches_scoped_comparison=True,
               consumer_audit='outside_this_script_see_README',
               summary=dict(cases=len(rows), v1_matches=sum(r['match'] for r in rows),
                            literal_present=sum(r['literal_annotation'] is not None for r in rows),
                            literal_matches=sum(r['literal_match'] is True for r in rows),
                            base_v1_matches=sum(r['base_annotation']==r['derived_v1']['result'] for r in rows),
                            changed_fields=len(changes), exact_twins=len(twins),
                            poison_removal_controls=len(rows)))
    print(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=True))


if __name__ == '__main__':
    try:
        require(len(sys.argv)==2,'usage: reproduce.py INPUT_ROOT')
        main(Path(sys.argv[1]))
    except Exception as e:
        print(str(e),file=sys.stderr)
        sys.exit(2)
