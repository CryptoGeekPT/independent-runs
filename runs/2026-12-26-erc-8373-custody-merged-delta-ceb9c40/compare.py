#!/usr/bin/env python3
"""Compare only the frozen primary predictions with the pinned custody vectors."""
from copy import deepcopy
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "inputs/ERC-8373-MASTER-CEB9C40-CUSTODY-DELTA-INPUTS-v1.zip"
RELEASE = ROOT / "inputs/ERC-8373-MASTER-CEB9C40-CUSTODY-DELTA-PHASE2-WITHHELD-v1.zip"
FROZEN = ROOT / "derivation.json"
DERIVE = "ac40aa2610b58a943f47fb49cd429ce9de6b88cc473b17bcbc8c1bcd9fab9421"
FREEZE = "9370e284ce7c8a4564324818749fe3ddf3bf27ab87a9f9301506b3cdeec95a5f"
RELEASE_PIN = "44ffb8437db90d32a5ee0b7c0302cb5703dfee664e777561ad260f2bef57f959"
BLOB = "1aece33d5fee55654bee1a8c063f13af197a5f3b"
ORIGINAL_PIN = "9260f2b7482156cbdbeacc9d3f0446bf3ff7441581c92a46b60a6082ce51462f"
ORIGINAL = "custody-vectors-ceb9c40.json"
EXTRACT = "EXPECTED-ceb9c40.json"
CHANGED = (8, 9, 12)
FIELDS = ("resolved", "resolution_reason", "rule", "evidence", "decision")
AUTHORITY = "erc8547_anchor_time_authority"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encode(document):
    return (json.dumps(document, indent=2, ensure_ascii=True) + "\n").encode("ascii")


def load_deriver():
    path = ROOT / "derive.py"
    require(digest(path.read_bytes()) == DERIVE, "derive.py pin mismatch")
    return runpy.run_path(str(path))


def release_files(path):
    data = path.read_bytes()
    require(digest(data) == RELEASE_PIN, "release ZIP pin mismatch")
    names = [EXTRACT, ORIGINAL, "RELEASE.txt"]
    with ZipFile(BytesIO(data)) as z:
        require(sorted(z.namelist()) == sorted(names + ["SHA256SUMS"]), "release members")
        raw = {n: z.read(n) for n in names}
        lines = z.read("SHA256SUMS").decode("ascii").splitlines()
        require(sorted(lines) == sorted(digest(raw[n]) + "  " + n for n in names),
                "release manifest")
    return raw


def verify_redaction(original, redacted, extract, merge):
    # Rebuild both the masked document and the release extract from the original.
    require(len(original["cases"]) == 12, "case count")
    masked = deepcopy(original)
    restored = {}
    paths = []
    for n in CHANGED:
        case = masked["cases"][n - 1]
        prefix = "/cases/%d/" % (n - 1)
        keep = {"name": case["name"]}
        if case["name"].startswith("NEGATIVE: "):
            case["name"] = case["name"].removeprefix("NEGATIVE: ")
            paths.append(prefix + "name")
        for field in ("expected", AUTHORITY, "note"):
            keep[field] = case[field]
            case[field] = "[withheld]"
            paths.append(prefix + field)
        notes = {}
        for j, binding in enumerate(case["bindings"]):
            if "note" in binding:
                notes[binding["name"]] = binding["note"]
                binding["note"] = "[withheld]"
                paths.append(prefix + "bindings/%d/note" % j)
        if notes:
            keep["binding_notes"] = notes
        restored[str(n)] = keep
    require(encode(masked) == redacted, "redaction differs from the declared transformation")
    source = "ethereum/ERCs " + merge + " assets/erc-8373/pq-key-binding-v1.custody-vectors.json"
    require(encode({"source": source, "cases": restored}) == encode(extract),
            "release extract differs from original")
    return paths


def score(frozen, original, extract):
    result = {}
    for group, key, numbers in [
            ("withheld", "blindCases", CHANGED),
            ("visible", "visibleCases", tuple(n for n in range(1, 13) if n not in CHANGED))]:
        require(set(frozen[key]) == set(map(str, numbers)), "case partition")
        cases = {}
        for n in numbers:
            row = frozen[key][str(n)]
            prediction = row["expected"]
            reference = (extract["cases"][str(n)] if group == "withheld"
                         else original["cases"][n - 1])["expected"]
            require(set(prediction) == set(reference) == set(FIELDS), "expected schema")
            fields = {}
            for field in FIELDS:
                a, b = prediction[field], reference[field]
                fields[field] = dict(predicted=a, expected=b, match=a == b)
            cases[str(n)] = dict(match=all(f["match"] for f in fields.values()), fields=fields)
        result[group] = dict(
            casesMatched=sum(c["match"] for c in cases.values()), casesTotal=len(cases),
            fieldsMatched=sum(f["match"] for c in cases.values() for f in c["fields"].values()),
            fieldsTotal=len(FIELDS) * len(cases), cases=cases)
    result["total"] = {k: sum(g[k] for g in result.values())
                       for k in ("casesMatched", "casesTotal", "fieldsMatched", "fieldsTotal")}
    return result


def compare(input_path, release_path, frozen_path):
    api = load_deriver()
    raw = api["read"](input_path)
    data = frozen_path.read_bytes()
    require(digest(data) == FREEZE and len(data) == 28244, "derivation.json pin mismatch")
    require(encode(api["build"](raw)) == data, "frozen replay mismatch")
    frozen = json.loads(data)
    # No release content enters the replay above.
    rel = release_files(release_path)
    blob = rel[ORIGINAL]
    require(digest(blob) == ORIGINAL_PIN and len(blob) == 25693, "vector bytes")
    oid = sha1(b"blob " + str(len(blob)).encode("ascii") + b"\0" + blob).hexdigest()
    require(oid == BLOB, "vector Git blob mismatch")
    receipt = rel["RELEASE.txt"].decode("utf8")
    pins = raw["PINS.txt"].decode("utf8")
    require(all(s in receipt for s in (FREEZE, api["PIN"], oid, ORIGINAL_PIN,
                                       api["MERGE"], digest(rel[EXTRACT]))), "release pins")
    require(oid in pins and ORIGINAL_PIN in pins, "original not pinned in phase 1")
    original, extract = json.loads(blob), json.loads(rel[EXTRACT])
    require(encode(original) == blob, "original serialization")
    masked = raw[api["VECTORS"]]
    paths = verify_redaction(original, masked, extract, api["MERGE"])
    old = json.loads(raw[api["OLD_VECTORS"]])
    changes = [i for i, (a, b) in enumerate(zip(old["cases"], original["cases"]), 1)
               if a != b]
    require(tuple(changes) == CHANGED, "unexpected historical changes")
    artifacts = [c["artifact"] for c in original["cases"]]
    return dict(
        title="ERC-8373 custody delta | comparison after release",
        merged=api["MERGE"], previous=api["PREVIOUS"],
        numbering="One-based case numbers. JSON pointers use zero-based array indices.",
        freeze=dict(derivationSha256=FREEZE, deriveSha256=DERIVE, replayByteIdentical=True),
        inputs=dict(inputSha256=api["PIN"], releaseSha256=RELEASE_PIN,
                    manifestsVerified=True, originalBytes=len(blob), originalSha256=digest(blob),
                    originalGitBlob=oid, extractSha256=digest(rel[EXTRACT]),
                    extractMatchesOriginal=True, redactedSha256=digest(masked),
                    redactionByteIdentical=True, redactionPaths=paths,
                    changedCasesSincePrevious=changes),
        artifactObservations=dict(keysAcrossCases=sorted(set().union(*artifacts)),
                                  cases8And12Identical=artifacts[7] == artifacts[11]),
        scope="Five primary fields only. Conditional histories and external authority are unscored.",
        **score(frozen, original, extract))


def main(args):
    if args:
        require(len(args) == 3, "usage: compare.py [INPUT.zip RELEASE.zip derivation.json]")
        paths = tuple(map(Path, args))
    else:
        paths = (INPUT, RELEASE, FROZEN)
    result = compare(*paths)
    sys.stdout.buffer.write(encode(result))
    return int(result["total"]["fieldsMatched"] != result["total"]["fieldsTotal"])


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
