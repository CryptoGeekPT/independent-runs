#!/usr/bin/env python3
"""Independent normative derivation of the twelve abstract ERC-8404 controls.

Usage: python3 -I derive.py ERC-8404-PR2397-INPUTS-v1.zip > derivation.json
No network, third-party packages, example reports or comparison files needed.
"""
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

HEAD = 'a479a7b01dc640bc09c4b74d0cca7acd4ec6984c'
ZIP_HASH = '35f04fb4013de642701ae6d627f5876252a385a422d5551c9ae0c05fa8f28827'
PREFIX = 'ERC-8404-PR2397-INPUTS-v1/'
TEXT = 'erc-8404-a479a7b-REDACTED.md'
HASHES = {
    TEXT: 'c38d88a5476d8527faffff55ae27af83d7b762d73b72a8bcade9e4fe3815684b',
    'PINS.txt': 'c0b7488b5af930e4a5a8cf78fa85b1981b26c4c241adcb412166aaee9276eddd',
    'CONDITIONS.txt': '0a83cd18ce9fbcf73bdb68b075cb313c4b6a0522e02238fa5d7b22763a3fe4aa',
    'SHA256SUMS': '06eb525105681f5759402321b95d4970d3c26d470f7417657955213a08b0bd9d',
}
ROWS = dict(zip(('C1','C2','C3','C4','C5','C6','C7','A1','A2','A3','K1','K2'),
                (705,706,707,708,709,710,711,719,720,721,479,479)))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def conditions(path):
    # Hash the complete byte sequence, including any data after the ZIP trailer.
    raw = path.read_bytes()
    require(sha(raw) == ZIP_HASH and len(raw) == 27543, 'input ZIP pin mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = [PREFIX] + [PREFIX + p for p in HASHES]
        require(sorted(z.namelist()) == sorted(names), 'archive members')
        blobs = {k: z.read(PREFIX + k) for k in HASHES}
    for path, digest in HASHES.items():
        require(sha(blobs[path]) == digest, 'pin: ' + path)
    manifest = [r.split('  ') for r in blobs['SHA256SUMS'].decode('ascii').splitlines()]
    require(len(manifest) == 3 and {p: h for h, p in manifest} ==
            {k: v for k, v in HASHES.items() if k != 'SHA256SUMS'}, 'manifest')
    require(HEAD in blobs['PINS.txt'].decode('ascii'), 'head pin')
    source = blobs[TEXT]
    require(len(source) == 82135 and b'\r' not in source and source.count(b'\n') == 805,
            'redacted text layout')
    lines = [''] + source.decode('utf-8').split('\n')
    require([i for i, line in enumerate(lines) if '[withheld]' in line] ==
            [n for n in ROWS.values() if n != 479], 'redaction boundaries')
    cases = {}
    for case, number, condition in re.findall(
            r'^([CAK][0-9]+)  L([0-9]+)  (.+)$',
            blobs['CONDITIONS.txt'].decode('ascii'), re.M):
        n = int(number)
        require(case not in cases and ROWS[case] == n, 'row identity')
        if n != 479:
            require(lines[n] == '| ' + condition + ' | [withheld] |', 'withheld row: ' + case)
        else:
            require(condition.split(': ', 1)[1] in lines[n], 'control: ' + case)
        cases[case] = condition
    require(list(cases) == list(ROWS), 'case set or order')
    return cases


# Manual transcription of the pinned conditions into input facts only.
# No status, reason from an example, step number or evaluation flag is an input.
FACTS = {
    'C1': ('schema_bad', 'manifest_mismatch'),
    'C2': ('manifest_mismatch', 'dependency_missing'),
    'C3': ('payload_missing', 'original_mismatch'),
    'C4': ('dependency_missing', 'projection_conflict'),
    'C5': ('dependency_mismatch', 'dialect_claim'),
    'C6': ('original_mismatch', 'projection_conflict'),
    'C7': ('projection_conflict', 'resolved_bytes_bad'),
    'A1': ('no_original', 'equal_result', 'other_identities_equal', 'projections_equal'),
    'A2': ('no_original', 'different_result', 'candidate_verified'),
    'A3': ('no_original', 'equal_result', 'projection_conflict'),
}
BLOCKERS = ('dependency_missing', 'dependency_mismatch', 'payload_missing')


def derive(facts):
    """First terminal check. Inputs describe only the domain of these controls."""
    invoked = False
    raw = 'NOT_PERFORMED'
    checks = 'NOT_REACHED'
    path = []

    def stop(step, check, disposition, label, why, lines):
        gate = disposition == 'GATE_REJECTED'
        bearing = disposition in ('REPRODUCED', 'DIVERGED')
        arm = (442 if invoked else 441) if gate else (
            443 if not invoked else 445 if disposition == 'REPRODUCED' else 446)
        out = dict(terminalStep=step, terminalCheck=check, disposition=disposition,
                   evaluationPerformed=invoked, localLabel=label,
                   originalValidationScope=dict(originalChecks=checks, rawOriginal=raw),
                   observationArm='admissionDisposition' if gate else 'recomputationStatus',
                   associatedResult='exact valid candidate bytes' if bearing else 'absent',
                   why=why, rules=lines + ['L' + str(arm)], path=path + [step])
        if bearing:
            out['verificationOutcomeScope'] = 'CANDIDATE'
            out['requiredButUnspecified'] = ['canonicalResultDigest']
            if 'candidate_verified' in facts:
                out['verificationOutcome'] = 'VERIFIED'
            else:
                out['requiredButUnspecified'].append('verificationOutcome')
        return out

    # L400: generic receipt, independent bootstrap, generic manifest envelope.
    if 'schema_bad' in facts:
        return stop('1', 'generic manifest schema validation', 'GATE_REJECTED',
                    'envelope_shape',
                    'The authenticated generic schema rejects the manifest before its identity can be compared at step 2.',
                    ['L212-L233','L350','L400-L401'])
    path.append('1')
    if 'manifest_mismatch' in facts:
        return stop('2', 'verificationProfileDigest comparison', 'GATE_REJECTED',
                    'profile_identity',
                    'The canonical manifest hash differs from the receipt commitment. Neither the next pin comparison nor dependency retrieval is reached.',
                    ['L125-L132','L350','L401-L402'])
    path.append('2')
    if 'dependency_missing' in facts:
        return stop('3', 'required dependency resolution', 'CANNOT_RECOMPUTE',
                    'package_gap',
                    'No bytes are available for a required dependency. This blocks invocation before any projection check.',
                    ['L62','L244','L339-L348','L402','L411','L420'])
    if 'dependency_mismatch' in facts:
        return stop('3', 'required dependency byte pin', 'CANNOT_RECOMPUTE',
                    'package_integrity',
                    'The required bytes fail their SHA-256 pin. They cannot be interpreted, including any claim about dialect support. No projection check is reached.',
                    ['L62','L339-L348','L386','L402','L405-L407'])
    path.append('3.dependencies')
    if 'payload_missing' in facts:
        return stop('3', 'enumerable PRESENT payload availability', 'CANNOT_RECOMPUTE',
                    'payload_gap',
                    'The descriptor commits to PRESENT and the payload cannot be resolved. This precedes any supplied-result digest or projection check.',
                    ['L153-L163','L184','L402','L411'])
    # An untrusted dialect claim cannot supply a capability finding at step 3.
    require('dialect_claim' not in facts, 'outside modeled dialect conditions')
    path.extend(['3.availability','4.capability','4a','4b','4c'])
    absent = 'no_original' in facts
    if not absent:
        raw = 'INGRESS_PASSED'
        checks = 'FAILED'
        if 'original_mismatch' in facts:
            return stop('4d', 'supplied canonical result digest', 'GATE_REJECTED',
                        'supplied_identity',
                        'After ingress and shape checks, compare the canonical digest first. Its mismatch ends 4d before either projection comparison. The same substep does not make these checks simultaneous.',
                        ['L134-L135','L297-L303','L411','L424','L452'])
        if 'projection_conflict' in facts:
            return stop('4d', 'supplied result projections', 'GATE_REJECTED',
                        'supplied_projection',
                        'The supplied result passes its digest check. A receipt projection then disagrees. A resolved payload passed availability even if its bytes are wrong. Consistency belongs to step 5.',
                        ['L163','L392-L394','L402','L409','L411','L413'])
        checks = 'SUPPLIED_VALIDATED'
    path.append('4d.defer' if absent else '4d.supplied')
    if 'resolved_bytes_bad' in facts:
        return stop('5', 'resolved PRESENT byte consistency', 'GATE_REJECTED',
                    'payload_consistency',
                    'Resolution succeeded at step 3. With the original checks deferred, the descriptor mismatch is terminal before any possible witness comparison.',
                    ['L163','L402','L411','L413','L420'])
    path.extend(['5','6'])
    # L415-416: all cases reaching this point stipulate a valid candidate.
    invoked = True
    path.extend(['7','8'])
    require(absent, 'outside modeled post-evaluation paths')
    if 'different_result' in facts:
        checks = 'NO_MATCHING_WITNESS'
        return stop('9', 'candidate result digest inequality', 'DIVERGED',
                    'candidate_difference',
                    'The candidate digest differs. No matching witness exists. The original shape and projections remain unvalidated. VERIFIED describes the candidate alone. Step 10 is unnecessary.',
                    ['L61','L411','L415-L419','L448','L450'])
    require('equal_result' in facts, 'missing digest relation')
    if 'projection_conflict' in facts:
        checks = 'FAILED'
        return stop('9', 'matching witness projections', 'GATE_REJECTED',
                    'witness_projection',
                    'Equal digests permit use of the exact candidate bytes as witness. A projection fails after invocation. No status, outcome or candidate bytes attach to this gate, even if another identity differs.',
                    ['L64','L392-L394','L411','L415-L417','L420','L437','L450'])
    require('projections_equal' in facts and 'other_identities_equal' in facts,
            'outside modeled identity comparisons')
    checks = 'MATCHING_WITNESS_VALIDATED'
    path.append('9.witness')
    return stop('10', 'all four identities equal', 'REPRODUCED',
                'four_way_equality',
                'Both projections match the reconstructed witness. Claim, evidence set, profile and canonical result identities all match. No defect decides. No supplied representation was examined.',
                ['L60','L73-L78','L411','L414-L417','L420','L422','L448','L450'])


def controls():
    # L479 is a requirement on a pair of tests. Vary only the step-3
    # obstacle within a pair. It does not specify a concrete receipt.
    routes = {
        'supplied': ('projection_conflict',),
        'reconstructed': ('no_original', 'equal_result', 'projection_conflict'),
    }
    blocked = {}
    restored = {}
    for route, base in routes.items():
        restored[route] = derive(base)
        for blocker in BLOCKERS:
            result = derive((blocker,) + base)
            if blocker in blocked:
                require(blocked[blocker] == result, 'control depends on later route')
            blocked[blocker] = result
    return {'K1': blocked, 'K2': restored}


def shared(variants):
    first = next(iter(variants.values()))
    return {k: v for k, v in first.items() if all(row.get(k) == v for row in variants.values())}


def record(labels):
    out = {}
    for case, facts in FACTS.items():
        result = derive(facts)
        out[case] = dict(line='L' + str(ROWS[case]), condition=labels[case],
                         premises='L701' if case.startswith('C') else 'L715',
                         facts=list(facts), result=result)
    for case, variants in controls().items():
        out[case] = dict(line='L479', condition=labels[case], invariant=shared(variants),
                         alternatives=variants)
    findings = [
        dict(id='F1', cases=['K1'], lines=['L402','L473-L475','L479'],
             scope='control specificity',
             detail='L479 fixes step 3 and precedence, without naming the obstacle. A missing required dependency, failed required pin or unresolved committed-present payload each suffices. Restoring a failed pin requires providing the correct bytes. If restoration means retrieval alone, only the two missing-input realizations fit. The subcheck and local label are conditional.'),
        dict(id='F2', cases=['K2'], lines=['L398','L411','L415-L417','L420','L441-L442','L450','L478-L479','L486'],
             scope='control specificity',
             detail='L479 requires reaching the projection gate after restoration. It does not explicitly require original bytes. With supplied bytes and a matching digest, 4d rejects before invocation. With permitted reconstruction and a matching candidate digest, 9 rejects after invocation. The latter requires a reconstruction-capable profile. An unequal digest on that route never reaches the projection gate. The gate and absence of an associated result are invariant.'),
        dict(id='F3', cases=['C4','C6','C7','A3','K1','K2'], lines=['L392-L394','L409','L411','L420','L424','L452'],
             scope='projection granularity',
             detail='A contradictory projection need not specify outcome versus reasonCode. There is no prescribed order between those two comparisons. A contradiction is distinct from a generic receipt error or namespace violation. No particular projection, tie-break or diagnostic is inferred. C4, C6 and K1 do not reach the contradiction.'),
        dict(id='F4', cases=list(FACTS), lines=['L317','L424','L430-L437','L452','L456-L460','L670','L701','L715'],
             scope='semantic versus illustrative fields',
             detail='The text fixes the first terminal check and observation arm. It does not supply enough information to derive the local reason spellings, exact reduced field sets or report bytes. A contract may choose among separately established facts of the same substep and disposition. It cannot reach a skipped check. A1 does not specify a candidate outcome. Neither A1 nor A2 gives exact candidate bytes, an exact digest value or a profile reason.'),
    ]
    return dict(
        title='ERC-8404 independent normative derivation of combined failures',
        phase=1, head=HEAD, inputZipSha256=ZIP_HASH, redactedSha256=HASHES[TEXT],
        conditionsSha256=HASHES['CONDITIONS.txt'],
        source='https://github.com/ethereum/ERCs/blob/' + HEAD + '/ERCS/erc-8404.md',
        method='Ordered model of abstract conditions. No production verifier or local report encoding. Labels name checks, not example diagnostics. Evaluation flags describe the modeled invocation.',
        rulesForAll=[
            'L317, L398, L424, L426: the authenticated procedure controls. Stop at the first terminal check. Never substitute a stored answer.',
            'L60-L66, L415-L416, L430-L450: invocation begins at 7. A gate has no status or outcome. The named observation arm fixes applicable fields. Each result here is a derivation record. Labels and unspecified values are metadata outside the wire report.',
            'L432-L435, L450: scope describes actual original checks. A raw ingress pass alone does not validate the supplied result. No supplied ingress occurs on reconstruction.',
            'L670, L701, L715: the combined examples use status even for a gate. The original-availability examples use disposition for a gate. A reduced illustration need not display every semantic field.',
            'L701: unnamed inputs in C are valid and available. See the C7 presence boundary below. A receipt projection disagreement is only relational (L81, L392-L394, L409). The descriptor sequence is enumerable with usable statuses and locators (L402).',
            'L319-L321, L398, L411, L715, L723: A has no original bytes and earlier checks pass. Reconstruction is permitted and all applicable independent obligations are met. An unmet actual-byte requirement would instead stop at 4d.',
            'L414-L420, L422: a successful candidate uses the authenticated canonical-result contract. Only a matching witness permits projection checks without supplied bytes. Identity comparison at 10 follows successful original checks.'
        ],
        cases=out, findings=findings,
        boundaries=[
            dict(cases=['C7'], lines=['L398','L402','L411','L413','L701','L715'],
                 detail='C7 uses the L701 valid-and-available default for the original. If availability of an optional representation does not mean supplied or resolved, the condition alone lacks a presence bit. With no original and permitted reconstruction, the alternative below reaches step 5 first. The same gate and invocation flag then have a different cause. This is a sensitivity to the original-input premise, not a second run counted in the twelve.',
                 ifAbsentAndReconstructionPermitted=derive(('no_original','resolved_bytes_bad','projection_conflict'))),
            dict(cases=['C3'], lines=['L151-L163','L402','L701'],
                 detail='The missing payload is distinct from an unusable descriptor locator. L402 defers the whole sequence if enumeration, status or locator fails. L701 supplies no such defect. L153-L161 list no separate locator field, so the abstract control cannot identify the lookup mechanism.'),
            dict(cases=['C6'], lines=['L411','L424','L452','L753'],
                 detail='The supplied canonical digest check precedes projection checks within 4d. A separate local diagnostic cannot change the first terminal check.'),
            dict(cases=['A1','A2','A3'], lines=['L419-L422','L435','L445-L450','L486-L487'],
                 detail='Only A2 specifies the candidate outcome. A3 does not require the other identities to match. A matching digest alone would not prove all four identities equal.')
        ])


def main():
    require(len(sys.argv) == 2, 'usage: derive.py INPUT.zip')
    derived = record(conditions(Path(sys.argv[1])))
    sys.stdout.buffer.write((json.dumps(derived, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
