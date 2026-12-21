"""Offline regression checks for the two pinned stages of this record."""
import copy
import hashlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
DERIVE = "4eb826654935fdc2c6efea67742ba31ea91139fbd9407ec248459fd611fa7cd0"
FROZEN = "675b2fc01199a674a323e686b1c41b26f1fb60aa8182e323bb3d7c72b63ce87d"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def script(name):
    return runpy.run_path(str(HERE / name))


def changed_archive(original):
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(original)) as src, zipfile.ZipFile(out, "w") as dst:
        for name in src.namelist():
            dst.writestr(name, b"garbage" if name.endswith(".json") else src.read(name))
    return out.getvalue()


def exercise_cli(source, release, optimized):
    flags = ["-I", "-O"] if optimized else ["-I"]
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)

        def run(name, paths, expected=0):
            p = subprocess.run([sys.executable, *flags, name, *paths], cwd=folder,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            check(p.returncode == expected and (not expected or p.stdout == b""), name)
            return p.stdout

        first = folder / source.name
        second = folder / release.name
        saved = folder / "derivation.json"
        first.write_bytes(source.read_bytes())
        (folder / "derive.py").write_bytes((HERE / "derive.py").read_bytes())
        frozen = run("derive.py", [first])
        check(sha(frozen) == FROZEN and frozen == (HERE / "derivation.json").read_bytes(),
              "isolated derivation")
        second.write_bytes(changed_archive(release.read_bytes()))
        (folder / "EXPECTED-1325d22.json").write_bytes(b"garbage")
        check(run("derive.py", [first]) == frozen, "release independence")
        saved.write_bytes(frozen)
        (folder / "compare.py").write_bytes((HERE / "compare.py").read_bytes())
        args = [first, second, saved]
        run("compare.py", args, 2)
        second.write_bytes(release.read_bytes())
        check(run("compare.py", args) == (HERE / "comparison.json").read_bytes(),
              "isolated comparison")
        for name, paths in (("derive.py", [first]), ("compare.py", args)):
            for path in paths:
                data = path.read_bytes()
                middle = len(data)//2
                flip = data[:middle] + bytes([data[middle] ^ 1]) + data[middle+1:]
                for bad in (data + b"x", data[:-1], flip):
                    path.write_bytes(bad)
                    run(name, paths, 2)
                path.write_bytes(data)


def exercise_comparison(c, source, release):
    inputs = c["load"](source, release, HERE / "derivation.json")
    score = c["score"]
    baseline = score(*inputs)
    check(json.loads((HERE / "comparison.json").read_bytes()) == baseline, "saved comparison")
    targets = {"newDecisions": 18, "combinedReports": 2, "controlCells": 16,
               "directFields": 36, "mappedReasons": 2, "commonStatement": 18,
               "previousCases": 10}
    for k, count in targets.items():
        check(baseline["counts"][k]["matches"] == count and
              baseline["counts"][k]["differences"] == 0, k)
    alt = baseline["V5ConditionalObservationOutsideCounts"]
    check([x["field"] for x in alt["before"]["differences"]] == ["step", "state"]
          and not alt["after"]["differences"], "V5 conditional comparison")

    # Mutations act on the parsed values only after pin and source validation.
    def mutate(key, when, field, replacement):
        frozen, released, lines, prior, mapping = copy.deepcopy(inputs)
        label = key
        if key in c["N"]:
            released["combined"][key]["report"][field] = replacement
        else:
            label += "." + when
            column = "first_decision" if when == "before" else "decision_after_change"
            released["controls"][key][column] = replacement
        result = score(frozen, released, lines, prior, mapping)
        check(result["counts"]["newDecisions"]["differingCases"] == [label], label)
        diffs = [x["field"] for row in result["combined"]+result["controls"]
                 for x in row["differences"]]
        check(diffs == [field], "field " + field)

    for k in c["N"]:
        for field, value in (("evaluationPerformed", 0), ("status", "changed"),
                             ("reason", "changed")):
            mutate(k, None, field, value)
    for row in baseline["controls"]:
        key, when = row["case"].split(".")
        cell = row["releasedCell"]
        _, step, state = cell.split()
        mutate(key, when, "step", "Step 10 " + state)
        other = "gate" if state != "gate" else "`CANNOT_RECOMPUTE`"
        mutate(key, when, "state", "Step " + step + " " + other)
    changed = copy.deepcopy(inputs)
    common = changed[1]["controls_common"]
    common["sentence"] = common["sentence"].replace("false", "true")
    result = score(*changed)
    check(result["counts"]["commonStatement"]["differences"] == 18 and
          result["counts"]["newDecisions"]["differences"] == 0, "common statement")
    for row in baseline["commonStatement"]["checks"]:
        changed = copy.deepcopy(inputs)
        key, _, part = row["case"].partition(".")
        item, = (r for r in changed[0]["withheldRows"] if r["id"] == key)
        item[part or "decision"]["evaluationPerformed"] = 0
        check(score(*changed)["counts"]["commonStatement"]["differingCases"] ==
              [row["case"]], "typed invocation")
    for key in c["OLD"]:
        for field in ("step", "state", "evaluationPerformed"):
            changed = copy.deepcopy(inputs)
            changed[3][key][field] = "changed"
            check(score(*changed)["counts"]["previousCases"]["differingCases"] == [key],
                  "historical field")
    for key in c["N"]:
        changed = copy.deepcopy(inputs)
        changed[0]["withheldRows"][int(key[1])-1]["decision"]["firstCheck"] = "other fact"
        check(score(*changed)["counts"]["mappedReasons"]["differingCases"] == [key + ".reason"],
              "predicate mapping")
    for section, field in (("withheldRows", "condition"), ("knownRows", "source"),
                           ("withheldRows", "change")):
        changed = copy.deepcopy(inputs)
        changed[0][section][-1][field] = "wrong"
        try:
            score(*changed)
        except ValueError:
            continue
        raise ValueError("unverified row binding")
    changed = copy.deepcopy(inputs)
    changed[2][731] = changed[2][731].replace("rvr.v0.digest_match", "other")
    updated = score(*changed)
    check(updated["counts"] == baseline["counts"] and
          updated["previousCases"][-2]["unscoredCandidateReason"] == "other",
          "A2 candidate reason")


def exercise_procedure(d):
    evaluate, present = d["evaluate"], d["present"]
    for facts in d["COMBINED"] + d["ABSENT"] + d["NEW"]:
        check(evaluate(dict(reversed(list(facts.items())))) == evaluate(facts), "fact order")
    for initial, change in d["CONTROLS"]:
        for facts in (initial, dict(initial, **change)):
            check(evaluate(dict(reversed(list(facts.items())))) == evaluate(facts), "pair order")
    cases = [
        (dict(members=[present(0, digest_missing=True)]), "3", "CANNOT_RECOMPUTE", False),
        (dict(members=[present(1, digest_missing=True)]), "5", "GATE_REJECTED", False),
        (dict(members=[d["unavailable"](""), present(0)]), "5", "GATE_REJECTED", False),
        (dict(snapshot="package", dependency="missing", bad_projection=True), "3", "CANNOT_RECOMPUTE", False),
        (dict(snapshot="bad_extraction", bad_projection=True), "4a", "GATE_REJECTED", False),
        (dict(snapshot="package", bad_projection=True), "4d", "GATE_REJECTED", False),
        (dict(absent=True, bad_projection=True), "9", "GATE_REJECTED", True),
        (dict(absent=True, bad_projection=True, candidate_digest_differs=True), "9", "DIVERGED", True),
        (dict(absent=True, bad_projection=True, members=[present(wrong_bytes=True)]), "5", "GATE_REJECTED", False),
    ]
    for facts, step, state, flag in cases:
        result = evaluate(facts)
        check(result["step"] == step and result["evaluationPerformed"] is flag and
              result.get("admissionDisposition", result.get("recomputationStatus")) == state,
              "conditional route")


def main(source, release):
    source, release = Path(source).resolve(), Path(release).resolve()
    check(sha((HERE / "derive.py").read_bytes()) == DERIVE, "frozen script")
    exercise_comparison(script("compare.py"), source, release)
    exercise_procedure(script("derive.py"))
    for optimized in (False, True):
        exercise_cli(source, release, optimized)
    print("PASS: frozen files, reconstruction, comparison, mutations, precedence and replay")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, ValueError, TypeError, IndexError, KeyError, zipfile.BadZipFile) as exc:
        print("test.py:", exc, file=sys.stderr)
        sys.exit(2)
