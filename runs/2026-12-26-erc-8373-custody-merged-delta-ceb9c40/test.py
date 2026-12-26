#!/usr/bin/env python3
"""Offline regression and sensitivity tests. Checks remain active under -O."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
API = runpy.run_path(str(ROOT / "compare.py"))
INPUT, RELEASE, FROZEN = (API[k] for k in ("INPUT", "RELEASE", "FROZEN"))
COMPARISON = ROOT / "comparison.json"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def rejects(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise ValueError("unexpected acceptance by " + fn.__name__)


def integrity():
    names = [p.relative_to(ROOT).as_posix() for p in (INPUT, RELEASE, FROZEN, COMPARISON)]
    names += ["derive.py", "compare.py", "test.py", "README.md"]
    entries = []
    for name in names:
        data = (ROOT / name).read_bytes()
        if not name.endswith(".zip"):
            check(data.isascii() and data.endswith(b"\n") and b"\r" not in data, name)
        entries.append(sha256(data).hexdigest() + "  " + name)
    check((ROOT / "SHA256SUMS").read_bytes() ==
          ("\n".join(sorted(entries, key=lambda x: x[66:])) + "\n").encode("ascii"),
          "run manifest")


def commands():
    flags = ["-I"] + (["-O"] if sys.flags.optimize else [])
    def run(script, args, expected=None):
        proc = subprocess.run([sys.executable, *flags, str(ROOT / script), *map(str, args)],
                              cwd=tmp, capture_output=True)
        if expected is None:
            check(proc.returncode == 2 and not proc.stdout, script + " negative")
        else:
            check(proc.returncode == 0 and proc.stdout == expected and not proc.stderr,
                  script + " replay: " + proc.stderr.decode("utf8", "replace"))

    with tempfile.TemporaryDirectory() as tmp:
        run("derive.py", [INPUT], FROZEN.read_bytes())
        run("compare.py", [], COMPARISON.read_bytes())
        paths = [INPUT, RELEASE, FROZEN]
        run("compare.py", paths, COMPARISON.read_bytes())
        for i, path in enumerate(paths):
            changed = Path(tmp) / path.name
            data = path.read_bytes()
            for mutation in (data + b"X", data[:-1], bytes([data[0] ^ 1]) + data[1:]):
                changed.write_bytes(mutation)
                if i == 0:
                    run("derive.py", [changed])
                run("compare.py", paths[:i] + [changed] + paths[i+1:])


def predictions(api, raw, frozen):
    doc = json.loads(raw[api["VECTORS"]])
    primary = api["primary"]
    rows = primary(doc)
    for n, row in rows.items():
        key = "blindCases" if n in API["CHANGED"] else "visibleCases"
        saved = frozen[key][str(n)]
        check(row["expected"] == saved["expected"], "primary")
        check(set(row["fieldSources"]) == set(API["FIELDS"]) and
              all(row["fieldSources"].values()), "field sources")
    poisoned = deepcopy(doc)
    poisoned["description"] = "unused"
    for case in poisoned["cases"]:
        for name in ("identity", "name", "expected", "note", API["AUTHORITY"]):
            case[name] = "unused"
        for binding in case["bindings"]:
            binding["note"] = "unused"
    check(primary(poisoned) == rows, "primary depends on excluded data")
    for mode, changes in (("remove", [9, 12]), ("swap", [9, 12]), ("key", [12]),
                          ("bypass", [10, 11, 12]), ("exclusive", [5])):
        variant = deepcopy(doc)
        for n, case in enumerate(variant["cases"], 1):
            chain, artifact = case["bindings"], case["artifact"]
            if mode == "remove" and n in (9, 12):
                chain.pop()
            if mode == "swap" and n in (9, 12):
                other = 12 if n == 9 else 9
                artifact["pq_companion"] = doc["cases"][other-1]["artifact"]["pq_companion"]
            if mode == "key" and artifact["pq_companion"]:
                artifact["pq_companion"]["pq_pubkey"] = chain[-1]["pq_pubkey"]
            if mode == "bypass" and artifact["anchor_time"] >= doc["consumer_cutoff"]:
                artifact["pq_companion"] = dict(present=True, valid=True,
                                                 pq_pubkey=chain[-1]["pq_pubkey"])
            if mode == "exclusive":
                for binding in chain:
                    binding["activated_at"] = binding["binding_anchor_time"] + 1
        after = primary(variant)
        check([n for n in rows if after[n]["expected"] != rows[n]["expected"]] == changes,
              mode + " changed fields")
        decisions = [n for n in rows if after[n]["expected"]["decision"] !=
                     rows[n]["expected"]["decision"]]
        check(decisions == ([] if mode == "exclusive" else changes), mode + " decisions")
        if mode == "remove":
            for n in changes:
                alt = frozen["blindCases"][str(n)]["ifSuccessionRefusedAndSellerTipOtherwiseEstablished"]
                check(after[n]["expected"] == alt["expected"], "conditional result")


def comparisons(api, raw, frozen):
    release = API["release_files"](RELEASE)
    original = json.loads(release[API["ORIGINAL"]])
    extract = json.loads(release[API["EXTRACT"]])
    redacted = raw[api["VECTORS"]]
    verify = API["verify_redaction"]
    paths = verify(original, redacted, extract, api["MERGE"])
    check(len(paths) == len(set(paths)) == 12, "mask paths")
    extra = json.loads(redacted)
    extra["cases"][7]["artifact"]["anchor_time"] += 1
    rejects(verify, original, API["encode"](extra), extract, api["MERGE"])
    corrupt = deepcopy(extract)
    corrupt["cases"]["9"]["expected"]["decision"] = "invalid"
    rejects(verify, original, redacted, corrupt, api["MERGE"])
    score = API["score"]
    baseline = score(frozen, original, extract)
    check(baseline["withheld"]["fieldsMatched"] == 15 and
          baseline["visible"]["fieldsMatched"] == 45 and
          baseline["total"]["casesMatched"] == 12, "baseline")
    other = deepcopy(frozen)
    for n in ("9", "12"):
        other["blindCases"][n]["ifSuccessionRefusedAndSellerTipOtherwiseEstablished"] = None
    check(score(other, original, extract) == baseline, "conditional case was scored")
    for n in range(1, 13):
        hidden = n in API["CHANGED"]
        group = "withheld" if hidden else "visible"
        source = extract["cases"][str(n)] if hidden else original["cases"][n-1]
        for field in API["FIELDS"]:
            value = source["expected"][field]
            source["expected"][field] = "poison"
            result = score(frozen, original, extract)
            source["expected"][field] = value
            check(result["total"]["fieldsMatched"] == 59 and
                  result["total"]["casesMatched"] == 11 and
                  not result[group]["cases"][str(n)]["fields"][field]["match"],
                  "undetected change in %d/%s" % (n, field))


def main():
    integrity()
    commands()
    api = API["load_deriver"]()
    raw = api["read"](INPUT)
    frozen = json.loads(FROZEN.read_bytes())
    predictions(api, raw, frozen)
    comparisons(api, raw, frozen)
    print("PASS: manifest, replays, 12 input negatives, isolation, 5 sensitivity checks, "
          "redaction, extract, 60 field mutations")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
