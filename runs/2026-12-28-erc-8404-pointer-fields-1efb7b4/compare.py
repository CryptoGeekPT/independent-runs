#!/usr/bin/env python3
"""Compare the frozen derivation with recorded adapter reports.

Usage: python3 -I compare.py DERIVATION OBSERVED [COMPARISON]
       python3 -I compare.py DERIVATION OBSERVED [COMPARISON] --record-only
The default destination is comparison.json in the current directory.
Exit 0 means agreement, or a completed comparison in record-only mode.
Exit 1 means a disagreement in normal mode. Exit 2 means invalid inputs
or an inability to write the comparison. The destination must be new.
Choose a destination outside the capture directory to keep its original
SHA256SUMS inventory intact. The exit code reflects the four requested
fields, byte equality of the two stdout streams, and baseline exit status.
No source or capture is modified.
"""

import argparse
import base64
import binascii
from hashlib import sha256
import json
from pathlib import Path
import sys


ARMS = ("admissionDisposition", "recomputationStatus", "localEvaluatorFailure")
FIELDS = ("step", "disposition", "reason", "evaluationPerformed")
SIDES = ("python", "bun")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate decoded JSON name")
        result[key] = value
    return result


def no_constant(token):
    raise ValueError("invalid JSON constant")


def read_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=no_constant)


def digest(raw):
    return sha256(raw).hexdigest()


def decode_capture(capture):
    need(type(capture) is dict and type(capture.get("exitCode")) is int,
         "invalid command exit code")
    streams = []
    for name in ("stdout", "stderr"):
        encoded = capture[name + "Base64"]
        need(type(encoded) is str, "invalid stream representation")
        raw = base64.b64decode(encoded.encode("ascii"), validate=True)
        need(base64.b64encode(raw).decode("ascii") == encoded,
             "noncanonical base64 stream")
        need(digest(raw) == capture[name + "Sha256"], "stream digest mismatch")
        streams.append(raw)
    return capture["exitCode"], streams[0], streams[1]


def expected_values(row):
    # The command line exposes a Boolean only. Even a true value would
    # establish an invocation, not the exact number of invocations.
    count = row["evaluations"]
    need(type(count) is str and count != "" and
         all(c in "0123456789" for c in count) and
         (count == "0" or count[0] != "0"), "invalid expected evaluation count")
    result = {k: row[k] for k in FIELDS[:-1]}
    need(all(type(v) is str for v in result.values()), "invalid expected diagnostic")
    result["evaluationPerformed"] = (count != "0")
    return result


def extract(exit_code, stdout):
    observed = dict.fromkeys(FIELDS)
    problems = []
    if exit_code != 0:
        return observed, False, ["adapter exit code is nonzero"], None
    try:
        report = read_json(stdout)
    except (ValueError, UnicodeError):
        return observed, False, ["stdout is not one valid UTF-8 JSON value"], None
    if type(report) is not dict:
        return observed, False, ["report is not a JSON object"], None
    diagnostic = report.get("diagnostic")
    observation = report.get("observation")
    arm = None
    if type(diagnostic) is dict:
        for name in ("step", "reason"):
            value = diagnostic.get(name)
            if type(value) is str:
                observed[name] = value
            else:
                problems.append("missing or nonstring diagnostic " + name)
    else:
        problems.append("missing diagnostic object")
    if type(observation) is dict:
        arms = [key for key in ARMS if key in observation]
        if len(arms) == 1 and type(observation[arms[0]]) is str:
            arm = arms[0]
            observed["disposition"] = observation[arm]
        else:
            problems.append("expected exactly one string disposition arm")
        flag = observation.get("evaluationPerformed")
        if type(flag) is bool:
            observed["evaluationPerformed"] = flag
        else:
            problems.append("missing or nonboolean evaluationPerformed")
    else:
        problems.append("missing observation object")
    return observed, not problems, problems, arm


def compare(derivation_raw, observed_raw):
    rows = read_json(derivation_raw)
    recorded = read_json(observed_raw)
    need(type(recorded) is dict, "observed file must be an object")
    need(recorded["derivationSha256"] == digest(derivation_raw),
         "capture is bound to a different derivation")
    cases = recorded["cases"]
    need(type(rows) is list and type(cases) is list and len(rows) == len(cases) == 8,
         "expected eight cases in each file")
    base_code, _, _ = decode_capture(recorded["base"])
    results = []
    field_matches = 0
    adapter_matches = 0
    byte_matches = 0
    case_matches = 0
    for i, (row, case) in enumerate(zip(rows, cases), 1):
        need(type(row) is dict and type(case) is dict, "invalid case object")
        identity = {k: row[k] for k in ("field", "scalar", "run", "manifestDigest")}
        need(all(type(v) is str and case.get(k) == v for k, v in identity.items()),
             "case identity mismatch at row %d" % i)
        need(case["case"] == "c%02d" % i, "case order mismatch")
        expected = expected_values(row)
        need(set(case["adapters"]) == set(SIDES), "adapter set mismatch")
        adapters, streams = {}, {}
        for side in SIDES:
            capture = case["adapters"][side]
            code, stdout, _ = decode_capture(capture)
            streams[side] = stdout
            observed, complete, problems, arm = extract(code, stdout)
            fields = {}
            for name in FIELDS:
                value = observed[name]
                equal = type(value) is type(expected[name]) and value == expected[name]
                fields[name] = {"expected": expected[name], "observed": value,
                                "matches": equal}
                field_matches += int(equal)
            agrees = complete and all(value["matches"] for value in fields.values())
            adapter_matches += int(agrees)
            adapters[side] = {
                "exitCode": code,
                "observationAvailable": complete,
                "dispositionField": arm,
                "issues": problems,
                "expectedEvaluations": row["evaluations"],
                "fields": fields,
                "matches": agrees,
            }
        byte_equal = streams["python"] == streams["bun"]
        byte_matches += int(byte_equal)
        match = byte_equal and all(adapters[s]["matches"] for s in SIDES)
        case_matches += int(match)
        results.append({
            "case": case["case"],
            **identity,
            "adapters": adapters,
            "stdoutBytesIdentical": byte_equal,
            "matches": match,
        })
    base_ok = base_code == 0
    return {
        "commit": recorded["commit"],
        "derivationSha256": digest(derivation_raw),
        "observedSha256": digest(observed_raw),
        "baseExitCode": base_code,
        "baseCompleted": base_ok,
        "summary": {
            "fieldMatches": field_matches,
            "fieldsCompared": len(cases) * len(SIDES) * len(FIELDS),
            "adapterMatches": adapter_matches,
            "adapterComparisons": len(cases) * len(SIDES),
            "identicalStdoutPairs": byte_matches,
            "stdoutPairs": len(cases),
            "caseMatches": case_matches,
            "casesCompared": len(cases),
            "allMatch": base_ok and case_matches == len(cases),
        },
        "cases": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("derivation", type=Path)
    parser.add_argument("observed", type=Path)
    parser.add_argument("comparison", nargs="?", type=Path,
                        default=Path("comparison.json"))
    parser.add_argument("--record-only", action="store_true",
                        help="record differences without exit 1; input errors still fail")
    args = parser.parse_args()
    try:
        dest = args.comparison.resolve()
        need(dest not in (args.derivation.resolve(), args.observed.resolve()),
             "comparison must not overwrite an input")
        result = compare(args.derivation.read_bytes(), args.observed.read_bytes())
        payload = (json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False)
                   + "\n").encode("ascii")
        # Never overwrite an existing report or another artifact.
        with args.comparison.open("xb") as stream:
            stream.write(payload)
    except (OSError, ValueError, KeyError, TypeError, binascii.Error) as exc:
        print("Error: " + str(exc), file=sys.stderr)
        return 2
    return 0 if result["summary"]["allMatch"] or args.record_only else 1


if __name__ == "__main__":
    sys.exit(main())
