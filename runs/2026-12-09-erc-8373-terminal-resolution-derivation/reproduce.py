#!/usr/bin/env python3
"""Independent normative derivation, abstract evidence only, Python standard library."""
import difflib
import hashlib
import json
from pathlib import Path
import sys

PINS = {
    'base/erc-8373.md': 'abf88094f838afeba03e5894f1553e75b21e4d2392e705f4c56ccb48523a2a27',
    'head/erc-8373.md': '8c8f3b413bb2c754fdaad654d5fb596332a9f500a3711b900af3d6c1cebda140',
    'master/erc-8373.md': '2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c',
    'vectors/base/pq-key-binding-v1.terminal-transfer-vectors.json': '02c293c7298f5c74faa1568ae6b297367a83011b9192d98505561a2befd92c78',
    'vectors/base/recovery-classes-vectors.json': '6f3edadd4c3dc6c55d053f335c1b44c8d18962ac52f51871c28865189b8b2fa3',
    'vectors/head/pq-key-binding-v1.terminal-resolution-vectors.json': '43ec5316d1f04f8b197f5a991f0275eac36eb73f9fdc7e858e99de9a9e578fae',
    'vectors/head/pq-key-binding-v1.terminal-signer-2b-conditional-vectors.json': '26d895dfb5155ba2e388c0e7de113e569e0a304b3a2e8268362df965f41e7aad',
    'vectors/head/pq-key-binding-v1.terminal-transfer-vectors.json': '84be1a838428b3cad279805379129f0993f3682bc9e039fa2f45197b286a3a62',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inputs(root):
    # Only Git-exportable specification and fixture files are required.
    # No reference implementation or export metadata is read here.
    data = {}
    for path, digest in PINS.items():
        raw = (root / path).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == digest, 'pin: ' + path)
        if path.startswith('vectors/'):
            data[path] = json.loads(raw)
        else:
            data[path] = raw.decode('utf-8')
    return data


def ordinary(chain, t):
    eligible = [b for b in chain if b['B'] <= t]
    if not eligible:
        return {'state': 'pre_baseline', 'resolved': None}
    b = eligible[-1]
    if b.get('R', float('inf')) <= t:
        return {'state': 'authority_revoked', 'resolved': None}
    return {'state': 'in_force', 'resolved': b['id']}


def resolution(x, mode='head', signer_2b=False):
    # L184-196 ordinary projection; admitted linear chain is stipulated.
    # L198-207 terminal overlay. Do not use any claimed time before anchor proof.
    t = x['artifact_anchor_time']
    state = ordinary(x['chain'], t)
    def result(state, resolved=None, reason=None):
        return dict(state=state, resolved=resolved, reason=reason)
    if mode == 'successors_only' or not x.get('registry', True):
        return result(**state)
    bound = x['history_through']
    if not x.get('monotonic_timestamps', True) or (bound is not None and
            (t > bound if mode == 'inclusive_checkpoint' else t >= bound)):
        return result('unverifiable', reason='terminal_history_unverifiable')
    if mode == 'overlay_only_removed':
        return result(**state)
    records = []
    for r in x['terminal_records']:
        if r['anchor'] == 'refuted':
            continue
        # The pinned corpus has only verified/refuted anchor outcomes.
        require(r['anchor'] == 'verified', 'anchor evidence outside modeled corpus')
        if not (r['anchor_time'] < t if mode == 'exclusive_terminal' else r['anchor_time'] <= t):
            continue
        authority = r['authority']
        if signer_2b and r['kind'] == 'terminal_owner' and r['signed_by'] != 'binding_pq':
            authority = 'refuted'
        if mode == 'authenticated_history_only' and authority != 'verified':
            continue
        if authority != 'refuted':
            records.append((r, authority))
    if any(a == 'unverifiable' for r, a in records):
        return result('unverifiable', reason='terminal_authority_unverifiable')
    if any(r['kind'] == 'terminal_owner' for r, a in records):
        return result('authority_revoked', reason='terminal_owner')
    for r, a in records:
        if r['kind'] != 'terminal_incident':
            raise ValueError('unsupported terminal class')
        lifted = any(l['lift_mark'] >= r['anchor_time'] and
                     any(b['id'] == l['successor'] and b['B'] <= t for b in x['chain'])
                     for l in x['recoveries'])
        if not lifted and mode == 'equal_endpoint_keys_close_window':
            # Deliberately non-normative: pretend equal endpoint key labels
            # erase an incident window, even before the successor activates.
            # No equality is inferred from absent key fields or binding IDs.
            prior = ordinary(x['chain'], r['anchor_time'])
            previous = next((b for b in x['chain']
                             if b['id'] == prior['resolved']), {})
            lifted = any(l['lift_mark'] >= r['anchor_time'] and
                         any(b['id'] == l['successor'] and
                             previous.get('key') is not None and
                             b.get('key') == previous['key']
                             for b in x['chain'])
                         for l in x['recoveries'])
        if not lifted:
            return result('authority_revoked', reason='terminal_incident')
    return result(**state)


def pos_order(a, b):
    if a is None or b is None or a['chainId'] != b['chainId']:
        return None
    keys = ('blockNumber', 'transactionIndex', 'logIndex')
    x, y = tuple(a[k] for k in keys), tuple(b[k] for k in keys)
    return (x > y) - (x < y)


def transfer(x, event, base=False, signer_2b=False, trace=None):
    # L207, L221, L227, L232-248, L272-285; block number proxies time
    # ONLY for these fixtures, as established by their modeled time ordering.
    tr = event['position']; b = x['binding']['position']
    applicable = []
    def finish(decision, evidence, rule):
        if trace is not None:
            trace.append({'rule':rule})
        return {'decision':decision,'evidence':evidence}
    for r in x['terminal_records']:
        p = r.get('position')
        order = pos_order(p, tr)
        if order is None and not base:
            if trace is not None:
                trace.append({'position':p,'anchor':'refuted','rule':'L207 registry chain'})
            continue  # L207 wrong-chain/no-position refuted before authority
        a = r['authority']
        if isinstance(a, dict):
            require(a == {'entitled_if': 'before_transfer'}, 'authority predicate')
            a = 'unverifiable' if order is None else ('verified' if order < 0 else 'refuted')
        if signer_2b and r['kind'] == 'terminal_owner' and r['signed_by'] != 'binding_pq':
            a = 'refuted'
        if trace is not None:
            trace.append({'position':p,'order_against_transfer':order,'authority':a})
        if a == 'refuted':
            continue
        if a == 'unverifiable':
            # Admission step 1 before step 6; base incomparable record has
            # no authenticated comparable time; its authority cannot be judged.
            return finish('refuse','unverifiable','admission step 1')
        if p['blockNumber'] <= b['blockNumber']:
            applicable.append(r)
    if any(r['kind']=='terminal_owner' for r in applicable):
        return finish('refuse','refuted','admission step 6(a)')
    if any(r['kind']=='terminal_incident' and not r.get('lifted',False) for r in applicable):
        if not x.get('presented',{}).get('fleet_recovery',False):
            return finish('refuse','refuted','admission step 7(a)')
        return finish('admit','verified','stipulated fleet recovery')
    return finish('admit','verified','terminal steps do not block')


def stripped(x):
    # Whitelist the input keys; labels, descriptions, and expected values
    # are not arguments to the derivation functions.
    keys = ('registry','monotonic_timestamps','history_through','chain',
            'terminal_records','recoveries','artifact_anchor_time','binding','presented')
    return {k:x[k] for k in keys if k in x}


def main(root):
    d=inputs(root)
    prefix='vectors/head/pq-key-binding-v1.'
    res=d[prefix+'terminal-resolution-vectors.json']
    trans=d[prefix+'terminal-transfer-vectors.json']
    cond=d[prefix+'terminal-signer-2b-conditional-vectors.json']
    old=d['vectors/base/pq-key-binding-v1.terminal-transfer-vectors.json']
    rx=[stripped(x) for x in res['cases']]
    tx=[stripped(x) for x in trans['cases']]
    ox=[stripped(x) for x in old['cases']]
    cx=[stripped(x) for x in cond['cases']]
    cr=[stripped(x) for x in cond['resolution_cases']]
    # All derivations, including counterfactuals, finish before comparison.
    rr=[resolution(x) for x in rx]
    tt=[[] for x in tx]; ot=[[] for x in ox]
    tr=[transfer(x,trans['transfer'],trace=q) for x,q in zip(tx,tt)]
    br=[transfer(x,old['transfer'],base=True,trace=q) for x,q in zip(ox,ot)]
    bt=[transfer(x,trans['transfer'],base=True) for x in tx]
    mutations={m:[resolution(x,m) for x in rx] for m in
               ('successors_only','overlay_only_removed','exclusive_terminal','inclusive_checkpoint',
                'authenticated_history_only','equal_endpoint_keys_close_window')}
    ca=[(transfer(x,c['transfer']),transfer(x,c['transfer'],signer_2b=True))
        for x,c in zip(cx,cond['cases'])]
    cb=[(resolution(x),resolution(x,signer_2b=True)) for x in cr]
    # Fixed-evidence non-retroactivity: remove only proven future records.
    future = []
    for i,x in enumerate(rx):
        kept = [r for r in x['terminal_records'] if not
                (r['anchor']=='verified' and r['anchor_time'] > x['artifact_anchor_time'])]
        if len(kept)!=len(x['terminal_records']):
            other = resolution(dict(x,terminal_records=kept))
            future.append({'index':i, 'removed':len(x['terminal_records'])-len(kept),
                           'unchanged':projection(other)==projection(rr[i])})
    # All modeled results above are computed without expected values.
    result=compare(res,trans,old,cond,rr,tr,br,bt,mutations,ca,cb,tx,ox)
    require(all(r['unchanged'] for r in future),'future record effect')
    result['fixed_evidence_nonretroactivity']=future
    result['resolution_derivation_details']=[
        {'index':i, 'effective_inputs':x, 'ordinary':ordinary(x['chain'],x['artifact_anchor_time']),
         'terminal_result':r} for i,(x,r) in enumerate(zip(rx,rr))]
    result['transfer_derivation_details']=[{'index':i,'effective_inputs':x,
        'transfer':trans['transfer'],'head_trace':q,'base_trace':v}
        for i,(x,q,v) in enumerate(zip(tx,tt,ot))]
    def delta(a,b):
        return [{'operation':op,'old_start':i+1,'old_end':j,'new_start':k+1,'new_end':l}
                for op,i,j,k,l in difflib.SequenceMatcher(None,a.splitlines(),b.splitlines(),
                    autojunk=False).get_opcodes() if op!='equal']
    result['text_delta']={'base_to_head':delta(d['base/erc-8373.md'],d['head/erc-8373.md']),
        'master_to_base':delta(d['master/erc-8373.md'],d['base/erc-8373.md'])}
    # Inspect the older fixture's input vocabulary, not its verdicts.
    older=d['vectors/base/recovery-classes-vectors.json']['cases']
    seen=[]
    for i,c in enumerate(older):
        statements=([c['statement']] if 'statement' in c else c.get('prior_statements',[]))
        if any(s.get('class')=='agent_terminal' and s.get('auth',{}).get('path')=='siwe_owner'
               for s in statements):
            seen.append({'index':i,'mode':c['mode']})
    result['recovery_reference_inspection']={'total_cases':len(older),
        'terminal_siwe_owner_input_cases':seen,'reexecuted':False}
    return result


def projection(r):
    p = {'state': r['state']}
    if r['state'] == 'in_force':
        p['binding'] = r['resolved']
    if r['state'] == 'unverifiable':
        p['reason'] = r['reason']
    return p


def compare(res, trans, old, cond, rr, tr, br, bt, mutations, ca, cb, tx, ox):
    def row(i, fixture, derived, expected):
        return {'index': i, 'name': fixture['name'], 'derived': derived,
                'expected': expected, 'match': derived == expected}
    groups = {
        'resolution': [row(i, x, projection(r), x['expected'])
                       for i, (x,r) in enumerate(zip(res['cases'],rr))],
        'transfer': [row(i,x,r,x['expected'])
                     for i,(x,r) in enumerate(zip(trans['cases'],tr))],
        'base_transfer': [row(i,x,r,x['expected'])
                          for i,(x,r) in enumerate(zip(old['cases'],br))],
        'conditional_admission': [], 'conditional_resolution': []}
    for key, cases, values, project in (
        ('conditional_admission',cond['cases'],ca,lambda r:r),
        ('conditional_resolution',cond['resolution_cases'],cb,projection)):
        for i,(x,(a,b)) in enumerate(zip(cases,values)):
            groups[key].append(row(i,x,{'current':project(a),'2b':project(b)},
                {'current':x['expected_current'],'2b':x['expected_2b']}))
    def fields(x):
        return sum(fields(v) for v in x.values()) if isinstance(x,dict) else 1
    summary = {k:{'cases':len(v), 'matched':sum(r['match'] for r in v),
                  'fields':sum(fields(r['expected']) for r in v)}
               for k,v in groups.items()}
    diffs = {'base_incomparable': [dict(index=i, head=a, alternative=b)
             for i,(a,b) in enumerate(zip(tr,bt)) if a!=b]}
    for k,vals in mutations.items():
        diffs[k]=[dict(index=i,name=res['cases'][i]['name'],head=projection(a),
                      alternative=projection(b))
                  for i,(a,b) in enumerate(zip(rr,vals)) if projection(a)!=projection(b)]
    same_inputs = [i for i,(a,b) in enumerate(zip(tx,ox)) if a==b]
    expected_changes = [i for i,(a,b) in enumerate(zip(trans['cases'],old['cases']))
                        if a['expected']!=b['expected']]
    changed_objects = [i for i,(a,b) in enumerate(zip(trans['cases'],old['cases'])) if a!=b]
    require(len(rr)==41 and len(tr)==len(br)==13 and len(ca)==len(cb)==4,'case counts')
    require(trans['transfer']==old['transfer'] and len(same_inputs)==13,'transfer input drift')
    require(all(v['matched']==v['cases'] for v in summary.values()),'fixture mismatch')
    require(expected_changes==[10] and changed_objects==[10], 'transfer delta')
    require([r['index'] for r in diffs['base_incomparable']]==[10], 'base contrast')
    require([r['index'] for r in diffs['inclusive_checkpoint']]==[30], 'checkpoint contrast')
    require([r['index'] for r in diffs['equal_endpoint_keys_close_window']]==[36],
            'equal endpoint keys contrast')
    return {'scope':'Conditional model derivation; no evidence establishment or full admission',
            'summary':summary, 'groups':groups, 'counterfactual_changes':diffs,
            'transfer_delta':{'identical_modeled_inputs':same_inputs,
                'changed_case_objects':changed_objects,'changed_expected':expected_changes},
            'notes':['Conditional signer cases are informative, not normative.',
                'No terminal signer, anchor, checkpoint, or completeness proof is verified.',
                'successors_only removes the artifact terminal step, including completeness; overlay_only_removed retains completeness to isolate rules 1-4. Neither defines an alternative complete specification.',
                'All comparisons use fixture projections; unverifiable is an outcome, not a fourth in-force state.',
                'Key labels do not select the normative resolution state. The equal-endpoint counterfactual treats identical explicit labels at the ordinary incident binding and admitted recovery successor as closing the window; absent labels do not imply equality.']}


if __name__ == '__main__':
    try:
        require(len(sys.argv)==2, 'usage: reproduce.py <input-root>')
        result=main(Path(sys.argv[1]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
