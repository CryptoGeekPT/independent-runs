"""ERC-8404. Compare a frozen derivation with released cells and the earlier record."""
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

SOURCE = "c1ba2f3d40874242d065c814c07fe117a2fd87788a7c46ead2529cce7113a4ba"
RELEASE = "374c573c49f2b1c4e063ef865f03dd00a7dc91823da294d6f18e5959f29bea22"
FROZEN = "675b2fc01199a674a323e686b1c41b26f1fb60aa8182e323bb3d7c72b63ce87d"
FULL = "a6f18d2dbbb54d6f6e66d3c4d4d28e820c35459e6b47edf8d9c0eee70322ce1f"
BLOB = "fc39e81124a0a7e105786cd41fc54161339e0f5c"
COMMIT = "1325d22d77de61030c2a4b7fe26a7b74c286486a"
PREVIOUS = "a479a7b01dc640bc09c4b74d0cca7acd4ec6984c"
TEXT = "erc-8404-1325d22-REDACTED.md"
EXPECTED = "EXPECTED-1325d22.json"
EARLIER = "previous-record/README.md"
GATE = "GATE_REJECTED"
N = {"N1": 721, "N2": 722}
V = {f"V{i}": 757+i for i in range(1, 9)}
OLD = {f"C{i}": (704+i, 713+i) for i in range(1, 8)}
OLD.update({f"A{i}": (718+i, 729+i) for i in range(1, 4)})

# Post-release translation. The keys are exact phase 1 predicates, never row IDs.
PREDICATES = {
    "A PRESENT member has no resolved payload.": "payload_gap",
    "The payload is available but its PRESENT descriptor lacks the required digest.": "missing_descriptor_digest",
    "Generic manifest validation fails before the profile digest comparison.": "envelope_shape",
    "The selected profile digest fails before dependency resolution.": "profile_identity",
    "The required dependency is missing before profile and original checks.": "package_gap",
    "The dependency fails its byte pin before dialect interpretation.": "package_integrity",
    "The supplied original fails its canonical digest check before either projection.": "supplied_identity",
    "The supplied original passes its digest check. A receipt projection then fails before evidence closure.": "supplied_projection",
    "All four identities match after the original checks succeed.": "four_way_equality",
    "The candidate digest differs. The original remains unvalidated and the candidate outcome has candidate scope.": "candidate_difference",
    "The matching reconstructed witness fails a receipt projection after invocation.": "witness_projection",
}
NEW_REASONS = {"payload_gap": "PRESENT_PAYLOAD_UNAVAILABLE",
               "missing_descriptor_digest": "CLOSURE_INVALID"}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, digest):
    data = Path(path).read_bytes()
    require(sha(data) == digest, "file pin")
    return data


def package(path, digest, names):
    with zipfile.ZipFile(io.BytesIO(read(path, digest))) as z:
        entries = [x for x in z.namelist() if not x.endswith("/")]
        require(len(entries) == len(names)+1 and set(entries) == names | {"SHA256SUMS"},
                "archive entries")
        lines = z.read("SHA256SUMS").decode("ascii").splitlines()
        files = {}
        for line in lines:
            checksum, name = line.split("  ")
            data = z.read(name)
            require(name in names and name not in files and sha(data) == checksum,
                    "member pin")
            files[name] = data
        require(set(files) == names, "manifest coverage")
        return files


def restore(redacted, released):
    lines = [""] + redacted.decode("ascii").splitlines(keepends=True)
    replacements = {754: [released["controls_common"]["sentence"]]}
    require(released["controls_common"]["line"] == 754, "common line")
    for section, index in (("combined", N), ("controls", V)):
        require(set(released[section]) == set(index), "release labels")
        for key, n in index.items():
            item = released[section][key]
            require(item["line"] == n, "release line")
            if section == "combined":
                text = item["report_text"]
                require(json.dumps(json.loads(text), sort_keys=True) ==
                        json.dumps(item["report"], sort_keys=True), "report forms")
                replacements[n] = ["`" + text + "`"]
            else:
                replacements[n] = [item["first_decision"], item["decision_after_change"]]
    require(len(lines) == 832, "line count")
    for i, line in enumerate(lines):
        parts = line.split("[withheld]")
        spans = replacements.get(i, [])
        require(len(parts) == len(spans)+1, "redaction layout")
        lines[i] = parts[0] + "".join(a+b for a, b in zip(spans, parts[1:]))
    raw = "".join(lines).encode("ascii")
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    require(len(raw) == 88341 and sha(raw) == FULL and
            hashlib.sha1(header+raw).hexdigest() == BLOB, "restored source")
    return lines


def cells(line):
    return [s.strip() for s in line.strip().strip("|").split("|")]


def prior(text):
    decisions, mappings = {}, {}
    for line in text.decode("ascii").splitlines():
        if not line.startswith("|"):
            continue
        parts = cells(line)
        if parts[0] in OLD and len(parts) == 5:
            require(parts[0] not in decisions and parts[3] in ("True", "False"), "old row")
            decisions[parts[0]] = dict(step=parts[1].split(",")[0], state=parts[2],
                                       evaluationPerformed=parts[3] == "True")
        if len(parts) == 2 and parts[0].startswith("`"):
            mappings[parts[0].strip("`")] = parts[1].strip("`")
    require(set(decisions) == set(OLD), "earlier table")
    return decisions, mappings


def load(input_zip, release_zip, derivation):
    source = package(input_zip, SOURCE, {TEXT, "PINS.txt", "CONDITIONS.txt"})
    rel = package(release_zip, RELEASE, {EXPECTED, EARLIER, "RELEASE.txt"})
    d = json.loads(read(derivation, FROZEN))
    require(d["phase"] == 1 and d["commit"] == COMMIT and d["previousCommit"] == PREVIOUS
            and d["inputSha256"] == SOURCE and d["redactedTextSha256"] == sha(source[TEXT]),
            "derivation provenance")
    for pin in (FROZEN, SOURCE, FULL, COMMIT, BLOB, sha(rel[EARLIER])):
        require(pin in rel["RELEASE.txt"].decode("ascii"), "release provenance")
    expected = json.loads(rel[EXPECTED])
    lines = restore(source[TEXT], expected)
    known, mappings = prior(rel[EARLIER])
    return d, expected, lines, known, mappings


def state(d):
    fields = [k for k in ("admissionDisposition", "recomputationStatus") if k in d]
    require(len(fields) == 1, "decision arm")
    return d[fields[0]]


def observation(d):
    return dict(step=d["step"], state=state(d), evaluationPerformed=d["evaluationPerformed"])


def decode(cell):
    m = re.fullmatch(r"Step ([0-9]+[a-d]?) (gate|`[A-Z_]+`)", cell)
    require(m, "control syntax")
    return dict(step=m[1], state=GATE if m[2] == "gate" else m[2].strip("`"))


def diff(a, b):
    require(set(a) == set(b), "field alignment")
    return [dict(field=k, derived=a[k], comparedWith=b[k]) for k in a
            if type(a[k]) is not type(b[k]) or a[k] != b[k]]


def tally(rows):
    changed = [r["case"] for r in rows if r["differences"]]
    return dict(compared=len(rows), matches=len(rows)-len(changed),
                differences=len(changed), differingCases=changed)


def compare_fields(key, d, left, right):
    return dict(case=key, derived=left, comparedWith=right, lines=d["lines"],
                differences=diff(left, right))


def score(frozen, expected, lines, known, mappings):
    rows = frozen["withheldRows"] + frozen["knownRows"]
    require([r["id"] for r in rows] == list(N)+list(V)+list(OLD), "frozen labels")
    nrows, vrows, history, checks = [], [], [], []
    sentence = expected["controls_common"]["sentence"]
    flag = re.fullmatch(r"Every case has `evaluationPerformed = (true|false)`\.", sentence)
    require(flag, "L754 syntax")
    common = {"evaluationPerformed": flag[1] == "true"}
    conditional = {}
    for row in rows:
        key = row["id"]
        if key in OLD:
            old, n = OLD[key]
            require(row["previousSource"] == f"L{old}", "historical line")
        else:
            n = N[key] if key in N else V[key]
        fields = cells(lines[n])
        require(row["source"] == f"L{n}" and row["condition"] == fields[0], "condition")
        if key in V:
            require(row["change"] == fields[2], "change")
            for when, column in (("before", "first_decision"), ("after", "decision_after_change")):
                label = key+"."+when
                d = row[when]
                cell = expected["controls"][key][column]
                actual = dict(step=d["step"], state=state(d))
                item = compare_fields(label, d, actual, decode(cell))
                item.update(source=row["source"], releasedCell=cell)
                vrows.append(item)
                checks.append((label, d))
                if "conditionalReading" in row:
                    alt = row["conditionalReading"]
                    conditional["condition"] = alt["condition"]
                    a = alt[when]
                    conditional[when] = compare_fields(label, a, dict(step=a["step"], state=state(a)), decode(cell))
                    conditional[when]["evaluationPerformed"] = a["evaluationPerformed"]
        elif key in N:
            d = row["decision"]
            predicate = PREDICATES.get(d["firstCheck"])
            actual = dict(status=state(d), evaluationPerformed=d["evaluationPerformed"],
                          reason=NEW_REASONS.get(predicate))
            report = expected["combined"][key]["report"]
            item = compare_fields(key, d, actual, report)
            item.update(source=row["source"], derivedStepOnly=d["step"],
                        firstCheck=d["firstCheck"], predicate=predicate)
            nrows.append(item)
            checks.append((key, d))
        else:
            d = row["decision"]
            report = json.loads(fields[1].strip("`"))
            predicate = PREDICATES.get(d["firstCheck"])
            left, right = observation(d), dict(known[key])
            left["reason"] = mappings.get(predicate)
            right["reason"] = report["reason"]
            item = compare_fields(key, d, left, right)
            item.update(previousSource=row["previousSource"], source=row["source"],
                        predicate=predicate, firstCheck=d["firstCheck"])
            public = dict(state=report.get("status", report.get("disposition")),
                          evaluationPerformed=report["evaluationPerformed"])
            item["mergedReport"] = public
            item["differences"].extend(
                dict(x, basis="merged report") for x in diff({k: left[k] for k in public}, public))
            if "candidateReason" in report:
                item["unscoredCandidateReason"] = report["candidateReason"]
            history.append(item)

    flags = [compare_fields(k, d, {"evaluationPerformed": d["evaluationPerformed"]}, common)
             for k, d in checks]
    direct = nrows + vrows
    counts = dict(newDecisions=tally(direct), controlCells=tally(vrows),
                  combinedReports=tally(nrows), commonStatement=tally(flags),
                  previousCases=tally(history))
    for label, group, keys in (
            ("directFields", direct, ("status", "step", "state", "evaluationPerformed")),
            ("mappedReasons", nrows, ("reason",))):
        fields = [dict(case=r["case"]+"."+k, differences=[x for x in r["differences"]
                       if x["field"] == k]) for r in group for k in r["derived"] if k in keys]
        counts[label] = tally(fields)
    return dict(repository="ethereum/ERCs", commit=COMMIT, previousCommit=PREVIOUS,
                sourceZipSha256=SOURCE, releaseZipSha256=RELEASE,
                frozenDerivationSha256=FROZEN,
                restoredSource=dict(bytes=88341, lines=831, sha256=FULL, gitBlob=BLOB),
                counts=counts, combined=nrows, controls=vrows,
                commonStatement=dict(source="L754", sentence=sentence, checks=flags),
                V5ConditionalObservationOutsideCounts=conditional,
                previousCases=history)


def main(*paths):
    result = score(*load(*paths))
    return (json.dumps(result, indent=2, ensure_ascii=True) + "\n").encode("ascii")


if __name__ == "__main__":
    try:
        payload = main(*sys.argv[1:])
    except (OSError, ValueError, TypeError, IndexError, KeyError, zipfile.BadZipFile):
        print("compare.py: invalid input or failed integrity check", file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write(payload)
