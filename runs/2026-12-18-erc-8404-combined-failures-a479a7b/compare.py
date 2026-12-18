#!/usr/bin/env python3
"""Compare the released example fields to the frozen ERC-8404 derivation."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

HEAD = 'a479a7b01dc640bc09c4b74d0cca7acd4ec6984c'
FROZEN = 'af757534acd5c64afa3d4cc3a51a57a29c5c3ac67f6025a4f0f9fda247ca9c09'
INPUT = '35f04fb4013de642701ae6d627f5876252a385a422d5551c9ae0c05fa8f28827'
RELEASE = '5887d8b602b2a22a85f6e7e20d0cdf8264767ce32221775f07d94e7c0c661445'
SOURCE = 'ef9e72db6643033bfc4381be67d6ccbfccc0da4f9a4dee4822b19ee7c96a9ff5'
BLOB = 'a2c0c55b3395b7bbfc8d4115ffc25665a4e471c2'
REPORTS = 'EXPECTED-a479a7b.json'
MARKDOWN = 'erc-8404-a479a7b-REDACTED.md'

# Post-freeze dictionary, keyed only by phase 1 predicates. The absence
# of a released spelling for the step 5 alternative is intentional.
REASONS = {
    'envelope_shape': 'PROFILE_SCHEMA_INVALID',
    'profile_identity': 'SELECTED_PROFILE_DIGEST_MISMATCH',
    'payload_gap': 'PRESENT_PAYLOAD_UNAVAILABLE',
    'package_gap': 'DEPENDENCY_UNAVAILABLE',
    'package_integrity': 'DEPENDENCY_DIGEST_MISMATCH',
    'supplied_identity': 'ORIGINAL_RESULT_DIGEST_MISMATCH',
    'supplied_projection': 'ORIGINAL_PROJECTION_MISMATCH',
    'witness_projection': 'ORIGINAL_PROJECTION_MISMATCH',
    'four_way_equality': 'IDENTICAL',
    'candidate_difference': 'RESULT_DIGEST_DIVERGED_ORIGINAL_UNVALIDATED',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_archive(path, size, digest, prefix, members):
    data = path.read_bytes()
    require(len(data) == size and sha(data) == digest, 'ZIP pin mismatch: ' + path.name)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = members + ['SHA256SUMS']
        require(sorted(archive.namelist()) == sorted([prefix] + [prefix + f for f in files]),
                'archive members')
        raw = {f: archive.read(prefix + f) for f in files}
    listed = raw['SHA256SUMS'].decode('ascii').splitlines()
    require(sorted(listed) == sorted(sha(raw[f]) + '  ' + f for f in members),
            'archive manifest')
    return raw


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'duplicate JSON member')
    return dict(pairs)


def load_inputs(first, second, frozen):
    data = frozen.read_bytes()
    require(len(data) == 26054 and sha(data) == FROZEN, 'derivation pin mismatch')
    model = json.loads(data, object_pairs_hook=unique)
    require(model['phase'] == 1 and model['head'] == HEAD, 'phase or revision')
    initial = read_archive(first, 27543, INPUT, 'ERC-8404-PR2397-INPUTS-v1/',
                           [MARKDOWN, 'PINS.txt', 'CONDITIONS.txt'])
    require(model['inputZipSha256'] == INPUT and
            sha(initial[MARKDOWN]) == model['redactedSha256'] and
            sha(initial['CONDITIONS.txt']) == model['conditionsSha256'], 'source pins')
    release = read_archive(second, 1909, RELEASE, 'ERC-8404-PR2397-PHASE2-WITHHELD-v1/',
                           [REPORTS, 'RELEASE.txt'])
    require(all(v in release['RELEASE.txt'].decode('ascii')
                for v in (HEAD, BLOB, FROZEN, '26054')), 'release binding')
    cells = json.loads(release[REPORTS], object_pairs_hook=unique)
    rows = {case['line']: case['condition'] for case in model['cases'].values()
            if 'result' in case}
    require(len(rows) == 10 and set(rows) == set(cells), 'released line set')
    lines = initial[MARKDOWN].splitlines(keepends=True)
    require(len(lines) == 805, 'line count')
    reports = {}
    for key, condition in rows.items():
        cell = cells[key]
        i = int(key[1:]) - 1
        require(cell['condition'] == condition and
                lines[i] == ('| ' + condition + ' | [withheld] |\n').encode(), key)
        literal = cell['report']
        require(literal.startswith('`') and literal.endswith('`'), 'cell framing')
        # Restore the original bytes including Markdown delimiters, without
        # serializing the inner JSON or altering any other line.
        lines[i] = lines[i].replace(b'[withheld]', literal.encode('ascii'))
        reports[key] = json.loads(literal[1:-1], object_pairs_hook=unique)
    source = b''.join(lines)
    oid = hashlib.sha1(b'blob ' + str(len(source)).encode() + b'\x00' + source).hexdigest()
    require(len(source) == 83257 and sha(source) == SOURCE and oid == BLOB,
            'reconstructed source mismatch')
    control = lines[478].decode('ascii').strip()
    for k in ('K1', 'K2'):
        row = model['cases'][k]
        require(row['line'] == 'L479' and row['condition'].split(': ', 1)[1] in control,
                'control text')
    return model, reports, control


def field(actual, prior, basis='direct'):
    same = type(actual) is type(prior) and actual == prior
    return dict(released=actual, comparedWith=prior, basis=basis, match=same)


def compare_fields(result, report):
    # L64, L701, L715. A gate in historical status is still an admission
    # disposition. Neither wire key determines the modeled check or scope.
    require(('status' in report) != ('disposition' in report), 'disposition encoding')
    wire = 'status' if 'status' in report else 'disposition'
    checked = {
        'disposition': dict(field(report[wire], result['disposition']), wireKey=wire),
        'evaluationPerformed': field(report['evaluationPerformed'], result['evaluationPerformed']),
        'decisivePredicate': dict(field(report['reason'], REASONS[result['localLabel']],
                                        'post-freeze name mapping'), wireKey='reason',
                                 predicate=result['localLabel']),
    }
    omitted = []
    for key in ('originalChecks', 'rawOriginal'):
        if key in report:
            checked[key] = field(report[key], result['originalValidationScope'][key])
        else:
            omitted.append(key)
    if 'candidateOutcome' in report:
        require(result.get('verificationOutcomeScope') == 'CANDIDATE', 'candidate scope')
        checked['candidateOutcome'] = field(report['candidateOutcome'], result['verificationOutcome'])
    unscored = {}
    if 'candidateReason' in report:
        unscored['candidateReason'] = dict(
            released=report['candidateReason'], classification='not determined in phase 1',
            basis='L54 and L419 leave the candidate reason to the profile or a named contract. A verification outcome alone does not determine it.')
    keys = [v.get('wireKey', k) for k, v in checked.items()] + list(unscored)
    require(sorted(keys) == sorted(report), 'unaccounted report field')
    return dict(terminalStep=result['terminalStep'], terminalCheck=result['terminalCheck'],
                checks=checked, omittedScopeFields=omitted, unscored=unscored,
                comparableFieldsAgree=all(v['match'] for v in checked.values()))


def crosscheck(variant, observed):
    # Reuse the same observable predicates without importing any example
    # as a control input. The projection gate has two possible scopes.
    result = compare_fields(variant, observed)
    return dict(terminalStep=variant['terminalStep'], predicate=variant['localLabel'],
                comparableFieldsAgree=result['comparableFieldsAgree'],
                fieldMatches={k: v['match'] for k, v in result['checks'].items()})


def controls(model, reports, text):
    first = model['cases']['K1']['alternatives']
    second = model['cases']['K2']['alternatives']
    checks = {}
    for name, row in first.items():
        checks[name] = (row['terminalStep'] == '3' and
                        row['disposition'] == 'CANNOT_RECOMPUTE' and
                        row['evaluationPerformed'] is False and
                        row['originalValidationScope']['originalChecks'] == 'NOT_REACHED')
    routes = {}
    for name, row in second.items():
        route = (row['terminalStep'], row['evaluationPerformed'], row['localLabel'],
                 row['originalValidationScope']['rawOriginal'])
        routes[name] = (row['disposition'] == 'GATE_REJECTED' and
                        row['originalValidationScope']['originalChecks'] == 'FAILED' and
                        route in [('4d', False, 'supplied_projection', 'INGRESS_PASSED'),
                                  ('9', True, 'witness_projection', 'NOT_PERFORMED')])
    return dict(
        requirement=text, line='L479', separateReports=0,
        K1=dict(
            invariant=model['cases']['K1']['invariant'],
            satisfiesPrecedence=checks,
            subcheckDeterminedByL479=False,
            tableRelation='C4 at L708 directly realizes the missing-dependency variant. L694 gives the same status for a missing required dependency. C3 and C5 demonstrate step 3 but lack the same projection conflict.',
            C4=crosscheck(first['dependency_missing'], reports['L708'])),
        K2=dict(
            invariant=model['cases']['K2']['invariant'], satisfiesProjectionGate=routes,
            timingDeterminedByL479=False,
            relatedText='L478 requires a projection control preserving the result digest. L695 covers either representation. L668 illustrates the post-invocation gate. None establishes a paired replay.',
            tableRelation='No released report identifies itself as the restored companion. C7 matches the supplied route but adds a wrong resolved payload. A3 matches the reconstructed route on a different original-input premise.',
            overlaps={line: {name: crosscheck(row, reports[line]) for name, row in second.items()}
                      for line in ('L711', 'L721')},
            reportedCompanion='none identified',
            isolatedRestoration='Remove only the missing dependency defect from C4 while retaining the L701 supplied-input reading. L411 rejects at 4d before invocation. The absent-original route instead needs a matching witness under L420.'),
        limits='L479 specifies a pair of controls. L402, L411, L420 and L441-L443 provide their consequences. The overlaps establish observable agreement only, without proving a paired execution.')


def compare(model, reports, text):
    cases = {}
    for key, case in model['cases'].items():
        if 'result' in case:
            cases[key] = dict(line=case['line'], **compare_fields(case['result'], reports[case['line']]))
    alt = next(b['ifAbsentAndReconstructionPermitted'] for b in model['boundaries']
               if 'ifAbsentAndReconstructionPermitted' in b)
    report = reports['L711']
    # The release provides no diagnostic spelling for the skipped step 5.
    # Compare the predicates themselves, without inventing a spelling.
    labels = sorted(k for k, v in REASONS.items() if v == report['reason'])
    cases['C7']['readings'] = dict(
        suppliedOriginal=cases['C7']['comparableFieldsAgree'],
        absentWithReconstruction=dict(terminalStep=alt['terminalStep'], predicate=alt['localLabel'],
            sameDisposition=alt['disposition'] == report['status'],
            sameInvocation=alt['evaluationPerformed'] is report['evaluationPerformed'],
            samePredicate=alt['localLabel'] in labels),
        presenceExplicitInCondition=False, availabilityDefault='L701',
        alternativeRetained=True,
        interpretation='The reason selects a projection. With no invocation this is 4d. L701 supplies availability, but L398 defines absence by actual supply or resolution. Without that link, the input premise remains material. Under permitted deferral, L413 would reject the payload first.')
    counts = {}
    for case in cases.values():
        for key, check in case['checks'].items():
            counts.setdefault(key, dict(compared=0, matched=0))
            counts[key]['compared'] += 1
            counts[key]['matched'] += int(check['match'])
    summary = dict(reports=len(cases), allComparableFieldsAgree=sum(
        v['comparableFieldsAgree'] for v in cases.values()), byField=counts,
        directCompared=sum(v['compared'] for k, v in counts.items() if k != 'decisivePredicate'),
        directMatched=sum(v['matched'] for k, v in counts.items() if k != 'decisivePredicate'),
        releasedFields=sum(map(len, reports.values())),
        unscoredFields=sum(len(v['unscored']) for v in cases.values()),
        controlsCountedAsReports=0)
    return dict(
        title='ERC-8404 combined failures | Field comparison', head=HEAD,
        frozenDerivationSha256=FROZEN, inputsSha256=INPUT, releaseSha256=RELEASE,
        restoredSource=dict(bytes=83257, sha256=SOURCE, gitBlob=BLOB),
        summary=summary, predicateToReason=REASONS, cases=cases,
        controls=controls(model, reports, text),
        limits=['Reason names were mapped after release. No report supplies an explicit step number.',
                'Missing scope fields in a reduced report are unobserved, never defaulted.',
                'No authenticated common report contract and options were supplied. No report-byte match is claimed under L456-L460.'])


def main():
    require(len(sys.argv) == 4, 'usage: compare.py INPUT.zip RELEASE.zip derivation.json')
    result = compare(*load_inputs(*(Path(p) for p in sys.argv[1:])))
    sys.stdout.buffer.write((json.dumps(result, indent=2, ensure_ascii=True) + '\n').encode('ascii'))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
