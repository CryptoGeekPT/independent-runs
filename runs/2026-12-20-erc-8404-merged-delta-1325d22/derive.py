"""Reproduce the ERC-8404 phase 1 analysis from the redacted input ZIP."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

ARCHIVE = "c1ba2f3d40874242d065c814c07fe117a2fd87788a7c46ead2529cce7113a4ba"
COMMIT = "1325d22d77de61030c2a4b7fe26a7b74c286486a"
PREVIOUS = "a479a7b01dc640bc09c4b74d0cca7acd4ec6984c"
TEXT = "erc-8404-1325d22-REDACTED.md"
GATE = "GATE_REJECTED"
HOLD = "CANNOT_RECOMPUTE"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_source(path):
    blob = Path(path).read_bytes()
    check(sha(blob) == ARCHIVE, "archive")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        members = {"CONDITIONS.txt", "PINS.txt", TEXT}
        check(len(z.namelist()) == 4 and set(z.namelist()) == members | {"SHA256SUMS"},
              "members")
        sums = z.read("SHA256SUMS").decode("ascii").splitlines()
        check(len(sums) == len(members), "manifest")
        files = {}
        for line in sums:
            digest, name = line.split("  ")
            data = z.read(name)
            check(sha(data) == digest, "member digest")
            files[name] = data
        check(set(files) == members, "coverage")
    pins = files["PINS.txt"].decode("ascii")
    check(COMMIT in pins and PREVIOUS in pins, "commits")
    lines = [""] + files[TEXT].decode("ascii").splitlines()
    marks = {n: line.count("[withheld]") for n, line in enumerate(lines)
             if "[withheld]" in line}
    wanted = {721: 1, 722: 1, 754: 1}
    wanted.update({i: 2 for i in range(758, 766)})
    check(len(lines) == 832 and marks == wanted, "redaction layout")
    return lines, sha(files[TEXT])


def present(entries=1, **fields):
    # Count logical entries before any map or byte deduplication (L165).
    return dict({"id": "p", "status": "PRESENT", "entries": entries}, **fields)


def unavailable(locator="u"):
    return {"id": locator, "status": "UNAVAILABLE", "entries": 0}


# Manual translations of the visible conditions into predicates. Values
# omitted here have the success defaults specified by L710, L726 or L754.
# Each control is a pair (initial facts, replacement facts).
NEW = [
    dict(members=[present(0, digest_missing=True)]),
    dict(members=[present(1, digest_missing=True)]),
]
CONTROLS = [
    (dict(bootstrap_missing=True, code=False), dict(code="unlisted")),
    (dict(code="unlisted", dependency="missing"), dict(dependency="valid")),
    (dict(members=[present(0), unavailable("")]),
     dict(members=[present(0), unavailable()])),
    (dict(members=[present(2)]), dict(members=[present(0)])),
    (dict(snapshot="package", dependency="missing", bad_projection=True),
     dict(dependency="valid")),
    (dict(snapshot="no_source", bad_projection=True), dict(snapshot="package")),
    (dict(snapshot="member", members=[unavailable("p")]),
     dict(members=[present(0)])),
    (dict(digest_only_rule=True, delivery_missing=True),
     dict(policy="RECONSTRUCTION_PERMITTED")),
]
COMBINED = [
    dict(bad_manifest=True, wrong_profile_digest=True),
    dict(wrong_profile_digest=True, dependency="missing"),
    dict(members=[present(0)], wrong_original_digest=True),
    dict(dependency="missing", bad_projection=True),
    dict(dependency="wrong_pin", unsupported_dialect=True),
    dict(wrong_original_digest=True, bad_projection=True),
    dict(bad_projection=True, members=[present(wrong_bytes=True)]),
]
ABSENT = [
    dict(absent=True),
    dict(absent=True, candidate_digest_differs=True, candidate_outcome="VERIFIED"),
    dict(absent=True, bad_projection=True),
]


def evaluate(f):
    """Apply the ordered predicates needed by these rows. No case ID or report input."""
    invoked = False
    trace = []

    def note(message, *refs):
        trace.append(dict(fact=message, lines=[f"L{n}" for n in refs]))

    def stop(step, value, message, line, *refs):
        if value == GATE:
            field = "admissionDisposition"
            arm = 448 if invoked else 447
        else:
            field = "recomputationStatus"
            arm = {HOLD: 449, "REPRODUCED": 451, "DIVERGED": 452}[value]
        check(invoked == (arm in (448, 451, 452)), "invocation")
        result = {"step": step, field: value, "evaluationPerformed": invoked,
                  "firstCheck": message,
                  "lines": [f"L{n}" for n in dict.fromkeys((line, *refs, 430, 421, arm))]}
        if trace:
            result["path"] = trace
        return result

    # L406: type and shape precede bootstrap, which precedes manifest checks.
    code = f.get("code", "listed")
    if not isinstance(code, str):
        return stop("1", GATE, "The receipt code is Boolean. The string check precedes bootstrap access.", 406, 81)
    if code == "unlisted":
        note("A string passes the generic type test. Membership waits for 4c.", 406, 415)
    if f.get("bootstrap_missing"):
        return stop("1", HOLD, "The trusted bootstrap schema is unavailable.", 406, 356)
    if f.get("bad_manifest"):
        return stop("1", GATE, "Generic manifest validation fails before the profile digest comparison.", 406, 407)
    if f.get("wrong_profile_digest"):
        return stop("2", GATE, "The selected profile digest fails before dependency resolution.", 407, 408)

    # L408: complete the dependency checks before the sequence-wide test.
    snapshot = f.get("snapshot")
    dep = f.get("dependency", "valid")
    if dep == "missing":
        if snapshot == "package":
            return stop("3", HOLD, "The required package source is unresolved before original projections.", 408, 317, 319, 417)
        return stop("3", HOLD, "The required dependency is missing before profile and original checks.", 408, 415, 417)
    if dep == "wrong_pin":
        return stop("3", HOLD, "The dependency fails its byte pin before dialect interpretation.", 408, 354, 392)
    members = f.get("members", [])
    defer = any(not isinstance(m["id"], str) or not m["id"] or
                m["status"] not in ("PRESENT", "UNAVAILABLE") for m in members)
    if defer:
        note("An empty ID defers the whole sequence. No payload lookup runs at step 3.", 408, 186)
    else:
        for m in members:
            if m.get("digest_missing"):
                note("A usable ID and status permit lookup even without the descriptor digest.", 408)
            if m["status"] == "PRESENT" and not m["entries"]:
                return stop("3", HOLD, "A PRESENT member has no resolved payload.", 408, 186)
        if members:
            note("Every PRESENT member has at least one entry. Shape, count and byte checks wait for step 5.", 408, 419)
    # L409-L415: required implementation and unrelated constraints succeed.
    if snapshot == "no_source":
        return stop("4a", GATE, "Required external bytes have no declared source. There was no declared input to miss at step 3.", 411, 317, 319)
    if snapshot == "bad_extraction":
        return stop("4a", GATE, "The package dependency passes its pin but snapshot extraction fails.", 411, 319)
    if snapshot == "package":
        note("The package dependency is available and pinned. Its declaration and snapshot pass.", 408, 411, 319)
    if snapshot == "member":
        note("The declaration has a usable member ID. Member closure waits for step 5.", 319, 419)
    if f.get("digest_only_rule"):
        if f.get("policy") == "RECONSTRUCTION_PERMITTED":
            return stop("4a", GATE, "The explicit policy omits the delivery obligation imposed by the rule.", 411, 325, 327, 329)
        note("The non-null rule requires delivery evidence even without an explicit policy. It consumes no original bytes.", 325, 327, 329)
    if f.get("unsupported_dialect"):
        return stop("4b", HOLD, "A required applicable dialect is unsupported.", 413)
    if code == "unlisted":
        return stop("4c", GATE, "The code is outside the pinned verification namespace.", 415, 308)

    # L417: a supplied original has its own ordered checks.
    if f.get("absent"):
        note("No original is supplied. Reconstruction is permitted and the original checks move to step 9.", 417, 325)
    else:
        if f.get("wrong_original_digest"):
            return stop("4d", GATE, "The supplied original fails its canonical digest check before either projection.", 417)
        if f.get("bad_projection"):
            return stop("4d", GATE, "The supplied original passes its digest check. A receipt projection then fails before evidence closure.", 417, 398, 400, 419)
    if f.get("digest_only_rule") and f.get("delivery_missing"):
        return stop("4d", HOLD, "Required delivery evidence is absent. Identifying the original by digest cannot establish delivery.", 417, 329, 331)

    # L419: no ordering between concurrent defects within the same gate is inferred.
    if defer:
        return stop("5", GATE, "Closure fails on the unusable ID. The deferred PRESENT member also lacks its required entry.", 419, 151, 163, 408)
    for m in members:
        if m["status"] == "PRESENT":
            if m.get("digest_missing"):
                return stop("5", GATE, "The payload is available but its PRESENT descriptor lacks the required digest.", 419, 153, 160, 163)
            if m["entries"] != 1:
                return stop("5", GATE, "Two logical entries count twice even with identical bytes.", 419, 163, 165)
            if m.get("wrong_bytes"):
                return stop("5", GATE, "Resolved bytes disagree with the descriptor.", 419, 163)
    if snapshot == "member" and not any(m["id"] == "p" and m["status"] == "PRESENT" for m in members):
        return stop("5", GATE, "The designated snapshot member must be PRESENT. UNAVAILABLE fails closure.", 419, 317, 319)

    invoked = True
    note("Candidate identities are recomputed. Evaluation runs and produces a valid canonical result.", 420, 421, 422)
    if f.get("absent"):
        if f.get("candidate_digest_differs"):
            if "candidate_outcome" in f:
                note("The evaluated " + f["candidate_outcome"] + " outcome applies to the candidate alone.", 425, 454)
            return stop("9", "DIVERGED", "The candidate digest differs. The original remains unvalidated and the candidate outcome has candidate scope.", 425, 423, 454)
        if f.get("bad_projection"):
            return stop("9", GATE, "The matching reconstructed witness fails a receipt projection after invocation.", 426, 423, 456)
        note("The digest matches and both projections validate on the reconstructed witness.", 423, 426)
    return stop("10", "REPRODUCED", "All four identities match after the original checks succeed.", 428, 60)


def main(path):
    lines, digest = read_source(path)

    def cells(n):
        return [v.strip() for v in lines[n].strip("|").split("|")]

    def single(prefix, i, start, facts, old=None):
        n = start + i
        row = dict(id=prefix + str(i+1), source=f"L{n}", condition=cells(n)[0],
                   decision=evaluate(facts))
        if old is not None:
            row["previousSource"] = f"L{old+i}"
        return row

    blind = [single("N", i, 721, f) for i, f in enumerate(NEW)]
    for i, (initial, change) in enumerate(CONTROLS):
        n = 758 + i
        row = dict(id="V" + str(i+1), source=f"L{n}", condition=cells(n)[0],
                   change=cells(n)[2], before=evaluate(initial),
                   after=evaluate(dict(initial, **change)))
        if initial.get("snapshot") == "package":
            row["conditionalReading"] = dict(
                condition="Only if the dependency itself resolves and passes its pin but the required snapshot cannot be extracted from it.",
                before=evaluate(dict(initial, dependency="valid", snapshot="bad_extraction")),
                after=row["after"])
        blind.append(row)
    public = [single("C", i, 714, f, 705) for i, f in enumerate(COMBINED)]
    public += [single("A", i, 730, f, 719) for i, f in enumerate(ABSENT)]
    # Only the already public rows are checked against their visible fields.
    for row in public:
        d = row["decision"]
        visible = json.loads(cells(int(row["source"][1:]))[1].strip("`"))
        row["previousResultRetained"] = (
            visible["evaluationPerformed"] is d["evaluationPerformed"] and
            visible.get("status", visible.get("disposition")) ==
            d.get("recomputationStatus", d.get("admissionDisposition"))
        )
    report = dict(phase=1, repository="ethereum/ERCs", commit=COMMIT,
                  previousCommit=PREVIOUS, inputSha256=ARCHIVE, redactedTextSha256=digest,
                  procedure="L402-L430", defaults=dict(N="L710", V="L754", C="L710", A="L726"),
                  withheldRows=blind, knownRows=public)
    return (json.dumps(report, indent=2, ensure_ascii=True) + "\n").encode("ascii")


if __name__ == "__main__":
    try:
        payload = main(*sys.argv[1:])
    except (OSError, ValueError, TypeError, KeyError, IndexError, zipfile.BadZipFile):
        print("derive.py: input or consistency check failed", file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write(payload)
