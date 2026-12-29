"""Compare four observation fields and raw stdout for the frozen case set."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile


COMMIT = "1efb7b40c8283ca3810de03438df1db100c8700e"
MANIFEST = "58c039f38cb80b755f4c7666043744141cf40f274eac4e2e3b35b555df399147"
PREDICTIONS = "a32d5c72283fb8ae856766f7c1a0d823f2f13295dcbf670c08299fdae7cf8f04"
CONTRACT = "4ab71003386571e9cdc5b1cdf2e9010f7fc63b5f6df68c4e6478643e3a5be05d"
FIELDS = ("step", "disposition", "reason", "evaluationPerformed")
ARMS = {
    "admissionDisposition": ("GATE_REJECTED",),
    "recomputationStatus": ("CANNOT_RECOMPUTE", "DIVERGED", "REPRODUCED"),
    "localEvaluatorFailure": ("EVALUATION_FAILED",),
}
# report-contract.json: diagnostics, copied from the pinned input.
DIAGNOSTICS = {
    "1": {
        "GATE_REJECTED": [
            "RECEIPT_SHAPE",
            "PROFILE_SCHEMA_INVALID"
        ],
        "CANNOT_RECOMPUTE": [
            "MANIFEST_UNAVAILABLE",
            "BOOTSTRAP_UNAVAILABLE"
        ]
    },
    "2": {
        "GATE_REJECTED": [
            "SELECTED_PROFILE_DIGEST_MISMATCH",
            "BOOTSTRAP_PIN_MISMATCH"
        ]
    },
    "3": {
        "CANNOT_RECOMPUTE": [
            "DEPENDENCY_UNAVAILABLE",
            "DEPENDENCY_DIGEST_MISMATCH",
            "PRESENT_PAYLOAD_UNAVAILABLE"
        ]
    },
    "4": {
        "CANNOT_RECOMPUTE": [
            "PROFILE_UNSUPPORTED"
        ]
    },
    "5": {
        "GATE_REJECTED": [
            "CLOSURE_INVALID"
        ]
    },
    "7": {
        "EVALUATION_FAILED": [
            "INVOCATION_FAILED"
        ]
    },
    "8": {
        "EVALUATION_FAILED": [
            "INVALID_CANDIDATE_RESULT"
        ]
    },
    "9": {
        "GATE_REJECTED": [
            "ORIGINAL_PROJECTION_MISMATCH"
        ],
        "DIVERGED": [
            "RESULT_DIGEST_DIVERGED_ORIGINAL_UNVALIDATED"
        ]
    },
    "10": {
        "DIVERGED": [
            "IDENTITY_DIVERGED"
        ],
        "REPRODUCED": [
            "IDENTICAL"
        ]
    },
    "4a": {
        "GATE_REJECTED": [
            "DECLARATION_INVALID"
        ]
    },
    "4b": {
        "GATE_REJECTED": [
            "RESOURCE_BINDING",
            "MISSING_AUTHORITY",
            "INVALID_RESOURCE"
        ],
        "CANNOT_RECOMPUTE": [
            "UNSUPPORTED_CAPABILITY"
        ]
    },
    "4c": {
        "GATE_REJECTED": [
            "PROFILE_CONSTRAINT",
            "UNKNOWN_REASON",
            "INVALID_SCHEMA"
        ]
    },
    "4d": {
        "GATE_REJECTED": [
            "ORIGINAL_INGRESS_INVALID",
            "RAW_ORIGINAL_MISMATCH",
            "ORIGINAL_RESULT_INVALID",
            "ORIGINAL_RESULT_DIGEST_MISMATCH",
            "ORIGINAL_PROJECTION_MISMATCH",
            "DELIVERY_INVALID"
        ],
        "CANNOT_RECOMPUTE": [
            "ORIGINAL_UNAVAILABLE",
            "DELIVERY_UNAVAILABLE"
        ]
    }
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "duplicate JSON member")
        obj[key] = value
    return obj


def invalid_number(_):
    raise ValueError("invalid number")


def read_json(raw, report=False):
    options = {"object_pairs_hook": unique, "parse_constant": invalid_number}
    if report:
        options.update(parse_int=invalid_number, parse_float=invalid_number)
    obj = json.loads(raw.decode("utf-8"), **options)
    # Reject isolated surrogate escapes in any decoded string or key.
    json.dumps(obj, ensure_ascii=False).encode("utf-8")
    return obj


def project(raw):
    obj = read_json(raw, report=True)
    require(isinstance(obj, dict), "not an object")
    diag = obj.get("diagnostic")
    require(isinstance(diag, dict) and set(diag) == {"step", "reason"},
            "invalid diagnostic")
    step, reason = diag["step"], diag["reason"]
    require(isinstance(step, str) and isinstance(reason, str), "invalid types")
    observation = obj.get("observation")
    require(isinstance(observation, dict), "invalid observation")
    present = [key for key in ARMS if key in observation]
    require(len(present) == 1, "expected exactly one disposition arm")
    key = present[0]
    disposition = observation[key]
    require(disposition in ARMS[key], "invalid disposition arm")
    require(reason in DIAGNOSTICS.get(step, {}).get(disposition, ()),
            "unknown diagnostic for step and disposition")
    invoked = observation.get("evaluationPerformed")
    require(type(invoked) is bool, "expected Boolean evaluationPerformed")
    return dict(zip(FIELDS, (step, disposition, reason, invoked)))


def load_run(predictions_dir, observed):
    frozen = (predictions_dir / "predictions.json").read_bytes()
    require(digest(frozen) == PREDICTIONS, "prediction pin mismatch")
    predictions = read_json(frozen)
    log = read_json((observed / "runs.json").read_bytes())
    require(isinstance(log, dict) and log.get("commit") == COMMIT
            and log.get("inputsManifestSha256") == MANIFEST
            and log.get("predictionsSha256") == PREDICTIONS, "invalid run pins")
    version = log.get("python")
    require(isinstance(version, list) and len(version) == 5
            and all(type(version[i]) is int for i in (0, 1, 2, 4))
            and isinstance(version[3], str) and version[3]
            and isinstance(log.get("bun"), str) and log["bun"], "invalid versions")
    rows = log.get("runs")
    require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows)
            and [r.get("id") for r in rows] == [p["id"] for p in predictions],
            "missing, extra or unordered cases in runs.json")
    return predictions, rows


def inspect(path, meta, preferred, alternative):
    def failure(message, data=None):
        return {"observation": None, "matchesPreferred": None,
                "matchesAlternative": None, "differentFields": None,
                "error": message}, data

    try:
        raw = path.read_bytes()
    except OSError:
        return failure("missing or unreadable stdout")
    if not isinstance(meta, dict):
        return failure("missing run metadata", raw)
    if (type(meta.get("stdoutBytes")) is not int
            or meta["stdoutBytes"] != len(raw)
            or meta.get("stdoutSha256") != digest(raw)):
        return failure("stdout integrity failure", raw)
    if meta.get("timedOut") is True:
        return failure("adapter timed out", raw)
    if (meta.get("timedOut") is not False or type(meta.get("exitCode")) is not int
            or type(meta.get("stderrBytes")) is not int or meta["stderrBytes"] < 0):
        return failure("invalid run metadata", raw)
    try:
        actual = project(raw)
    except (ValueError, RecursionError):
        return failure("invalid report framing or projection", raw)
    mismatch = [f for f in FIELDS if actual[f] != preferred[f]]
    return {"observation": actual, "matchesPreferred": not mismatch,
            "matchesAlternative": None if alternative is None else actual == alternative,
            "differentFields": mismatch, "error": None}, raw


def display(value):
    if value is None:
        return "ERROR"
    return "/".join([value["step"], value["disposition"], value["reason"],
                     str(value["evaluationPerformed"]).lower()])


def flag(value):
    return {True: "yes", False: "no", None: "n/a"}[value]


def print_case(row):
    py, ts = row["python"], row["typescript"]
    line = ("{} preferred={} Python={} TypeScript={} bytes={}".format(
        row["id"], display(row["preferred"]), display(py["observation"]),
        display(ts["observation"]), flag(row["stdoutIdentical"])))
    if row["undecided"]:
        line += " alternative={} PythonAlt={} TypeScriptAlt={}".format(
            display(row["alternative"]), flag(py["matchesAlternative"]),
            flag(ts["matchesAlternative"]))
    for label, item in (("Python", py), ("TypeScript", ts)):
        if item["error"]:
            line += " {}Error={}".format(label, item["error"])
    print(line)


def compare(predictions_dir, out):
    observed = out / "observed"
    predictions, runs = load_run(predictions_dir, observed)
    cases = []
    summary = dict(cases=len(predictions), undecided=0, pythonPreferred=0,
                   typescriptPreferred=0, pythonAlternative=0, typescriptAlternative=0,
                   bothPreferred=0, stdoutIdentical=0, stdoutDifferent=0,
                   stdoutUnavailable=0, differenceCases=0, structuralErrorCases=0)
    for prediction, run in zip(predictions, runs):
        case_id = prediction["id"]
        preferred = {key: prediction[key] for key in FIELDS}
        alternative = prediction["alternative"]
        if alternative is not None:
            alternative = dict(alternative, evaluationPerformed=preferred["evaluationPerformed"])
            summary["undecided"] += 1
        row = dict(id=case_id, preferred=preferred, undecided=prediction["undecided"],
                   alternative=alternative)
        raw = []
        for name, ext in (("python", "py"), ("typescript", "ts")):
            path = observed / (case_id + "." + ext + ".json")
            item, data = inspect(path, run.get(ext), preferred, alternative)
            row[name] = item
            raw.append(data)
            summary[name + "Preferred"] += int(item["matchesPreferred"] is True)
            summary[name + "Alternative"] += int(item["matchesAlternative"] is True)
        same = None if None in raw else raw[0] == raw[1]
        row["stdoutIdentical"] = same
        summary[{None: "stdoutUnavailable", True: "stdoutIdentical",
                 False: "stdoutDifferent"}[same]] += 1
        pair = [row["python"], row["typescript"]]
        summary["bothPreferred"] += int(all(item["matchesPreferred"] for item in pair))
        if any(item["error"] for item in pair):
            summary["structuralErrorCases"] += 1
        elif not same or not all(item["matchesPreferred"] for item in pair):
            summary["differenceCases"] += 1
        print_case(row)
        cases.append(row)

    result = dict(commit=COMMIT, predictionsSha256=PREDICTIONS,
                  reportContractSha256=CONTRACT, cases=cases, summary=summary)
    target = out / "comparison.json"
    require(not target.is_symlink(), "invalid comparison destination")
    data = (json.dumps(result, indent=2, ensure_ascii=True) + "\n").encode("ascii")
    with tempfile.TemporaryDirectory(dir=out) as folder:
        tmp = Path(folder) / "comparison.json"
        tmp.write_bytes(data)
        tmp.replace(target)
    print("Summary " + " ".join("{}={}".format(k, v) for k, v in summary.items()))
    if summary["structuralErrorCases"]:
        return 2
    return 1 if summary["differenceCases"] else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions_dir", type=Path)
    parser.add_argument("out_dir", type=Path)
    args = parser.parse_args()
    try:
        return compare(args.predictions_dir, args.out_dir)
    except (OSError, ValueError, RecursionError) as exc:
        detail = str(exc) if type(exc) is ValueError else type(exc).__name__
        print("Comparison failed: " + detail, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
