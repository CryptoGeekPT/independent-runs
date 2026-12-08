#!/usr/bin/env python3
"""Scoped independent normative derivation, not a general verifier."""
import hashlib
import json
from pathlib import Path
import sys

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read_inputs(root, pins):
    data = {}
    for path, (size, sha, blob, obj) in pins.items():
        raw = (root / path).read_bytes()
        require(len(raw) == size and hashlib.sha256(raw).hexdigest() == sha,
                'input identity mismatch: ' + path)
        require(hashlib.sha1(b'blob ' + str(size).encode('ascii') + b'\0' + raw).hexdigest() == blob,
                'blob identity mismatch: ' + path)
        data[path] = raw
    return data

def emit(result):
    sys.stdout.buffer.write((json.dumps(result, indent=2, sort_keys=True,
                         ensure_ascii=True) + '\n').encode('ascii'))

PINS = {
    'base/erc-8373.md': (59669, '2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c', '4304718a532b7a3f49077050f0dfef9c22b29db1', '26d98cf60817ded11bf7a2fe56b964071fca908d:ERCS/erc-8373.md'),
    'base/README.md': (12646, '65b97fb67a46f2ea81b2c99adc22aeddffd4db0b9fde3b006419fe0f987d28e7', 'b626be3338da7e8f2f62e5cf805e7c6d281c1c23', '26d98cf60817ded11bf7a2fe56b964071fca908d:assets/erc-8373/README.md'),
    'head/erc-8373.md': (66209, 'abf88094f838afeba03e5894f1553e75b21e4d2392e705f4c56ccb48523a2a27', '388f3c64792e220799b78819830896a5bdfcf644', 'b135281f7e5e196be69ca6a29bda54108f34740f:ERCS/erc-8373.md'),
    'head/README.md': (13329, '6a6dbf15385a1fcfa2f516a759c34929c1ef8bf0fcbfd1ba8136358622468bf1', '4f26086bf36c1cb433b84d146d3b3c5878d0e37c', 'b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/README.md'),
    'head/pq-key-binding-v1.terminal-transfer-vectors.json': (9965, '02c293c7298f5c74faa1568ae6b297367a83011b9192d98505561a2befd92c78', '93d08aa8a032142dce27a86dde87096fdc638af5', 'b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json'),
    'head/recovery-classes-vectors.json': (24077, '6f3edadd4c3dc6c55d053f335c1b44c8d18962ac52f51871c28865189b8b2fa3', 'b89114536e963cb9bf0c084297b847cba10e670f', 'b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/recovery-classes-vectors.json'),
    'head/recovery-d5-transition-vectors.json': (62560, '81e202b18323b4637fff97ca25f35eaee5eee0ae23aa0def9129401759f3d1dd', '03a20af6bfbdafe64def89f2eed12e8e97788f92', 'b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/recovery-d5-transition-vectors.json'),
    'head-previous/erc-8373.md': (65427, 'bef8bd0ee5053ea077fbb2ce06bf3f88d8cbc187c4172101ebfaca781764c280', 'c0aa9a74551651280d30fe307ffe56a0081e0306', 'e89d4aa0cacea03134da02be5cf220c68f5cf254:ERCS/erc-8373.md'),
    'cross-pr2338/pq-key-binding-v1.custody-vectors.json': (21018, 'eae92f86d2200f3d2a5c5d61dfded929942ac4b7d9d50bd352a163c17048b695', '023b0a4e3b2da54f2aa666fa88f4cfd629a81532', 'd49809feab495cefec2a4f4d8b2e10f4ec459290:assets/erc-8373/pq-key-binding-v1.custody-vectors.json'),
}


def position_order(a,b):
    if a is None or b is None or a['chainId'] != b['chainId']:
        return 'incomparable'
    x=tuple(a[k] for k in ('blockNumber','transactionIndex','logIndex'))
    y=tuple(b[k] for k in ('blockNumber','transactionIndex','logIndex'))
    return 'before' if x<y else 'after' if x>y else 'incomparable'


def derive(case, transfer, ignore_order=False, literal_hold=False,
           position_application=False, ignore_authority=False):
    # Verified transfer and abstract authority inputs are stipulated. Block
    # numbers are proxy times for this same-chain model, not global times.
    binding=case['binding']['position']; rows=[]
    for r in case['terminal_records']:
        pos=r['position']; order=position_order(pos,transfer)
        a=r['authority']
        if literal_hold:
            auth='unverifiable'
        elif ignore_authority:
            auth='verified'
        elif isinstance(a,dict):
            require(a=={'entitled_if':'before_transfer'}, 'unknown authority predicate')
            auth=('verified' if ignore_order or order=='before' else
                  'refuted' if order=='after' else 'unverifiable')
        else:
            require(a in ('verified','refuted','unverifiable'),'unknown authority')
            auth=a
        applies=None
        if auth=='verified':
            require(pos['chainId']==binding['chainId'] or ignore_order or ignore_authority,
                    'cross-chain applicability not modeled')
            # Mutants explicitly (and incorrectly) compare block proxies
            # across chains when they force authority to verified.
            applies=(position_order(pos,binding)=='before' if position_application
                     else pos['blockNumber']<=binding['blockNumber'])
        rows.append({'order_against_transfer':order,'authority':auth,
                     'applies_by_model':applies,'kind':r['kind'],'lifted':r.get('lifted',False)})
    if any(r['authority']=='unverifiable' for r in rows):
        result={'decision':'refuse','evidence':'unverifiable'}; step='1'
    elif any(r['applies_by_model'] and r['kind']=='terminal_owner' for r in rows):
        result={'decision':'refuse','evidence':'refuted'}; step='6a'
    elif any(r['applies_by_model'] and r['kind'] not in ('terminal_owner','terminal_incident') for r in rows):
        result={'decision':'refuse','evidence':'unverifiable'}; step='6b'
    elif any(r['applies_by_model'] and r['kind']=='terminal_incident' and not r['lifted'] for r in rows):
        ok=case['presented'].get('fleet_recovery') is True
        result={'decision':'admit' if ok else 'refuse','evidence':'verified' if ok else 'refuted'}
        step='7 stipulated recovery' if ok else '7a'
    else:
        result={'decision':'admit','evidence':'verified'}; step='terminal steps clear; step 8 not exercised'
    return {'result':result,'step':step,'terminals':rows,
            'full_admission_derived':False,'authentication_derived':False}


def main(root):
    data=read_inputs(root,PINS)
    base,head=data['base/erc-8373.md'],data['head/erc-8373.md']
    start=head.index(b'#### Transfers of the identity and terminal-record authority\n')
    end=head.index(b'### Verification procedure\n',start)
    row=b'| Transfers and terminal-record authority | `pq-key-binding-v1.terminal-transfer-vectors.json` |\n'
    reduced=(head[:start]+head[end:]).replace(row,b'')
    security=[line for line in reduced.splitlines(keepends=True) if line.startswith(b'- **A transfer is not a recovery.**')]
    require(len(security)==1 and reduced.replace(security[0],b'')==base,'unexpected specification diff')
    previous=data['head-previous/erc-8373.md'].splitlines(keepends=True)
    current=head.splitlines(keepends=True)
    require(len(previous)==len(current), 'unexpected line count delta')
    changed=[i for i,(a,b) in enumerate(zip(previous,current),1) if a!=b]
    require(changed==[270,278], 'unexpected head delta')
    require(b"no terminal record's authority check can run" in previous[269]
            and b"no terminal record's authority check can run" not in current[269]
            and b'The check does run where no transfer bears on the record' in current[269]
            and b'Writing the authority rule does not end every hold.' in current[269]
            and b'under *Positions*' in current[269]
            and b'cases 8 and 11 (zero-based)' in current[277],
            'unexpected revised wording')
    # These four current blob IDs equal the independently pinned previous
    # head blob IDs. Bytes are checked by read_inputs above.
    previous_unchanged = {'head/README.md': '4f26086bf36c1cb433b84d146d3b3c5878d0e37c', 'head/pq-key-binding-v1.terminal-transfer-vectors.json': '93d08aa8a032142dce27a86dde87096fdc638af5', 'head/recovery-classes-vectors.json': 'b89114536e963cb9bf0c084297b847cba10e670f', 'head/recovery-d5-transition-vectors.json': '03a20af6bfbdafe64def89f2eed12e8e97788f92'}
    require(all(PINS[k][2]==v for k,v in previous_unchanged.items()),
            'unexpected fixture or README delta')
    doc=json.loads(data['head/pq-key-binding-v1.terminal-transfer-vectors.json'])
    cases=doc['cases']; transfer=doc['transfer']['position']; require(len(cases)==13,'case count')
    derived=[derive(c,transfer) for c in cases]
    variants={name:[derive(c,transfer,**kw) for c in cases] for name,kw in (
        ('ignore_transfer_order',{'ignore_order':True}),('historical_literal_no_authority_check',{'literal_hold':True}),
        ('position_instead_of_anchor_time',{'position_application':True}),('ignore_authority',{'ignore_authority':True}))}
    # Historical analysis of the previous head's universal prohibition.
    # Identify owner-authenticated records before reading frozen labels.
    rec=json.loads(data['head/recovery-classes-vectors.json'])['cases']; affected=[]
    for c in rec:
        if c['mode']=='classify':
            s=c['statement']
            if s.get('class')=='agent_terminal' and s.get('auth',{}).get('path')=='siwe_owner':
                affected.append({'case_id':c['case_id'],'mode':'classify',
                                 'literal_status':'authority unavailable; cannot establish termination'})
        elif any(s.get('class')=='agent_terminal' and s.get('auth',{}).get('path')=='siwe_owner' for s in c.get('prior_statements',[])):
            affected.append({'case_id':c['case_id'],'mode':'bind_gate','literal_status':'hold at step 1 if treated as successor',
                             'literal_decision':'refuse','literal_evidence':'unverifiable'})
    transitions=json.loads(data['head/recovery-d5-transition-vectors.json'])['cases']
    reference=[{'case_id':c['case_id'],'subject':c['state']['subject'],'history':c['state']['history'],
                'tip':c['state']['tip'],'terminals':c['state']['terminals']} for c in transitions]
    custody=json.loads(data['cross-pr2338/pq-key-binding-v1.custody-vectors.json'])['cases']
    cross_cases=[]
    for i in (8,11):
        c=custody[i]; b=c['bindings']; require(len(b)==1,'buyer chain shape')
        cross_cases.append({'index':i,'binding_name':b[0]['name'],'binding_count':len(b),
                            'predecessor_present':'predecessor_content_address' in b[0],
                            'subject_present':'subject' in b[0],
                            'candidate_a':'not derivable: predecessor, continuity and inherited state missing',
                            'candidate_b':'one stipulated genesis; separate admission not proved'})
    # Only now read comparison fields, including reference labels.
    by_id={c['case_id']:c for c in rec}
    for r in affected:
        r['frozen_verdict']=by_id[r['case_id']]['expected_verdict']
    for r,c in zip(reference,transitions):
        r['reference_verdict']=c['expected_verdict']; r['reference_evidence']=c['expected_evidence']
    for r in cross_cases:
        e=custody[r['index']]['expected']; r['expected_decision']=e['decision']; r['expected_resolved']=e['resolved']
    records=[{'index':i,'derived':d,'expected':c['expected'], 'match':d['result']==c['expected'],
              'counterfactuals':{k:v[i]['result'] for k,v in variants.items()}} for i,(c,d) in enumerate(zip(cases,derived))]
    out={'records':records,'matched_model_cases':sum(r['match'] for r in records),
         'matched_model_fields':sum(sum(r['derived']['result'][k]==v for k,v in r['expected'].items()) for r in records),
         'changed_decisions':{k:[i for i,r in enumerate(v) if r['result']['decision']!=derived[i]['result']['decision']] for k,v in variants.items()},
         'changed_pairs':{k:[i for i,r in enumerate(v) if r['result']!=derived[i]['result']] for k,v in variants.items()},
         'owner_auth_reference_cases':affected,'transition_reference':reference,'cross_pr_cases':cross_cases,
         'historical_literal_reference_only':True,
         'head_delta':{'previous_commit':PINS['head-previous/erc-8373.md'][3].split(':')[0],
                       'current_commit':PINS['head/erc-8373.md'][3].split(':')[0],
                       'changed_lines':changed,'unchanged_previous_blob_ids':previous_unchanged,
                       'cross_pr_commit':PINS['cross-pr2338/pq-key-binding-v1.custody-vectors.json'][3].split(':')[0]}}
    emit(out); return 0 if out['matched_model_cases']==13 else 1

if __name__ == '__main__':
    try:
        sys.exit(main(Path(sys.argv[1])))
    except (ValueError, KeyError, OSError, IndexError, TypeError) as e:
        print(str(e), file=sys.stderr); sys.exit(2)
