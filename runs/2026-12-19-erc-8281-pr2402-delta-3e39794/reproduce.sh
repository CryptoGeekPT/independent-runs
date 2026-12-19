#!/bin/sh
set -eu
case "${1-}" in
    -O) shift; set -- -I -O - "$0" "$@" ;;
    *) set -- -I - "$0" "$@" ;;
esac
exec python3 "$@" <<'PY'
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(sys.argv[1]).resolve().parent
PYTHON = [sys.executable, "-I"] + (["-O"] if sys.flags.optimize else [])
ARCHIVE = "29146afdabc203e32abc77cd750e77cbca264adc023c1c46ccf690c99ab1d927"
PREFIX = "ERC-8281-PR2402-INPUTS-v1/"
SIDES = ("head", "base")
PROJECTIONS = {
    "base": "3020dfd44cec641518ed82aabcab2a491a4fc853678d0e1187d9ba1e9a09cfb8",
    "head": "4192bd7d957f582913168665d2b8ca7b6bfddc1f7b0067bff144b4fe9b6e599f",
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inputs(blob):
    check(sha(blob) == ARCHIVE, "archive")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        files = {}
        for line in z.read(PREFIX + "SHA256SUMS").decode("ascii").splitlines():
            digest, path = line.split()
            files[path] = z.read(PREFIX + path)
            check(sha(files[path]) == digest, path)
        pins = files["PINS.txt"].decode("ascii").splitlines()
        for side in SIDES:
            for leaf in ("erc-8281.md", "test-vectors.json"):
                path = side + "/" + leaf
                i = pins.index(path)
                data = files[path]
                header = b"blob " + str(len(data)).encode("ascii") + b"\0"
                check(hashlib.sha1(header + data).hexdigest() == pins[i+2].split()[-1]
                      and sha(data) == pins[i+3].split()[-1]
                      and len(data) == int(pins[i+4].split()[-1]), path)
        return files


def project(data):
    rows = []
    for v in json.loads(data)["vectors"]:
        if "constants" in v:
            sig = {k: v["constants"][k] for k in
                   ("topic0_signature", "interface_id_signature")}
            rows.append({"id": v["id"], "signatures": sig})
        else:
            rows.append({k: v[k] for k in
                         ("id", "observation_hex", "envelope", "fixtures")})
    return (json.dumps(rows, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def projected(data, side):
    result = project(data)
    check(sha(result) == PROJECTIONS[side], "projection")
    return result


def success(script, *args):
    p = subprocess.run(PYTHON + [str(HERE / script), *map(str, args)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    check(p.returncode == 0, script)
    return p.stdout


def poison(source):
    data = json.loads(source)
    junk = ["invalid", {"junk": 7}]
    for v in data["vectors"]:
        for k in ("expect", "reject_reason", "name", "note", "rule"):
            v[k] = junk
        if "constants" in v:
            for k in ("topic0", "interface_id"):
                v["constants"][k] = junk
    for k in list(data):
        if k != "vectors":
            data[k] = junk
    return json.dumps(data).encode("ascii")


def tests(root, files, blob, derived):
    for side in SIDES:
        changed = poison(files[side + "/test-vectors.json"])
        (root / side / "inputs.json").write_bytes(projected(changed, side))
    check(success("derive.py", root) == derived, "poisoning")
    bad = root / "changed.zip"
    for mutation in (blob + b"\n", blob[:-1]):
        bad.write_bytes(mutation)
        flags = ["-O"] if sys.flags.optimize else []
        p = subprocess.run(["sh", sys.argv[1], *flags, str(bad)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        check(p.returncode == 2 and not p.stdout, "ZIP length")


def main(args):
    if len(args) == 3 and args[0] == "--project":
        return projected(Path(args[2]).read_bytes(), args[1])
    test = args[:1] == ["--test"]
    if test:
        args = args[1:]
    check(len(args) in (1, 2), "usage")
    archive = Path(args[0]).read_bytes()
    files = inputs(archive)
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        for side in SIDES:
            folder = root / side
            folder.mkdir()
            (folder / "erc-8281.md").write_bytes(files[side + "/erc-8281.md"])
            data = files[side + "/test-vectors.json"]
            (folder / "inputs.json").write_bytes(projected(data, side))
        derived = success("derive.py", root)
        check(derived == (HERE / "output.json").read_bytes(), "frozen output")
        if test:
            tests(root, files, archive, derived)
        output = root / "output.json"
        output.write_bytes(derived)
        suites = []
        for side in SIDES:
            path = root / (side + ".json")
            path.write_bytes(files[side + "/test-vectors.json"])
            suites.append(path)
        compared = success("compare.py", *suites, output)
        check(compared == (HERE / "comparison.json").read_bytes(), "comparison")
        results = {"output.json": derived, "comparison.json": compared}
        if len(args) == 2:
            dest = Path(args[1])
            dest.mkdir(parents=True, exist_ok=True)
            for name, blob in results.items():
                target = dest / name
                check(not target.is_symlink() and
                      (not target.exists() or target.read_bytes() == blob), name)
            for name, blob in results.items():
                target = dest / name
                if not target.exists():
                    with target.open("xb") as f:
                        f.write(blob)
        messages = []
        for model, result in json.loads(compared)["head"]["summary"].items():
            messages.append(f"{model}  verdicts {result['verdicts']}  "
                            f"reasons {result['rejection_reasons']}  "
                            f"full {result['full_agreement']}")
        if test:
            messages.append("Poisoning and both ZIP length checks passed.")
        return ("\n".join(messages) + "\n").encode("ascii")


try:
    result = main(sys.argv[2:])
except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError,
        zipfile.BadZipFile):
    print("reproduce.sh: check arguments, pins and reproduction", file=sys.stderr)
    sys.exit(2)
sys.stdout.buffer.write(result)
PY
