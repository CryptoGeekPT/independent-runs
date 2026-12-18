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
ARCHIVE = "30e70a83102239d4964c9bc906c04a0a0d121590562f323fa7b8f28e272bce5c"
PINS = "e3cc2d8048b0ca4aa70dcd4698da0f98f39b3a77ae4032718fbc2ec81dc5bf93"
PROJECTION = "3020dfd44cec641518ed82aabcab2a491a4fc853678d0e1187d9ba1e9a09cfb8"
SPEC = "erc-8281.md"
VECTORS = "assets/test-vectors.json"
PREFIX = "ERC-8281-INPUTS-v1/"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verified(read):
    pins = read("PINS.txt")
    check(sha(pins) == PINS, "PINS.txt")
    keep = {}
    for line in pins.decode("ascii").splitlines()[5:]:
        digest, blob, size, path = line.split()
        data = read(path)
        header = b"blob " + str(len(data)).encode("ascii") + b"\0"
        check(len(data) == int(size) and sha(data) == digest and
              hashlib.sha1(header + data).hexdigest() == blob, path)
        if path in (SPEC, VECTORS):
            keep[path] = data
    return keep[SPEC], keep[VECTORS]


def inputs(src):
    if src.is_dir():
        return verified(lambda name: (src / name).read_bytes())
    data = src.read_bytes()
    check(sha(data) == ARCHIVE, "archive")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return verified(lambda name: z.read(PREFIX + name))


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


def projected(data):
    # The standalone experiment accepts a JSON object with at most one final LF.
    check(data.endswith((b"}", b"}\n")), "JSON framing")
    result = project(data)
    check(sha(result) == PROJECTION, "projection")
    return result


def run(script, *args):
    return subprocess.run(PYTHON + [str(HERE / script), *map(str, args)],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)


def success(script, *args):
    p = run(script, *args)
    check(p.returncode == 0, script)
    return p.stdout


def negative(script, a, b):
    for path in (a, b):
        original = path.read_bytes()
        path.write_bytes(original + b"\n")
        p = run(script, a, b)
        path.write_bytes(original)
        check(p.returncode == 2 and p.stdout == b"", "appended byte accepted")


def tests(md, clean, suite, output):
    negative("derive.py", md, clean)
    negative("compare.py", suite, output)
    data = json.loads(suite.read_bytes())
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
    poisoned = json.dumps(data).encode("ascii")
    clean.write_bytes(projected(poisoned))
    check(success("derive.py", md, clean) == output.read_bytes(), "poisoning")


def main(args):
    if len(args) == 2 and args[0] == "--project":
        # Explicit projection experiment. Only the resulting bytes are pinned.
        return projected(Path(args[1]).read_bytes())
    test = args[:1] == ["--test"]
    if test:
        args = args[1:]
    check(len(args) in (1, 2), "usage")
    markdown, vectors = inputs(Path(args[0]))
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        md, clean = root / SPEC, root / "inputs.json"
        suite, output = root / "test-vectors.json", root / "output.json"
        md.write_bytes(markdown)
        clean.write_bytes(projected(vectors))
        derived = success("derive.py", md, clean)
        output.write_bytes(derived)
        suite.write_bytes(vectors)
        compared = success("compare.py", suite, output)
        results = {"output.json": derived, "comparison.json": compared}
        for name, blob in results.items():
            check((HERE / name).read_bytes() == blob, name)
        if test:
            tests(md, clean, suite, output)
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
        message = json.loads(compared)["agreement"] + " reproduced"
        if test:
            message += ", poisoning and appended-byte checks passed"
        return (message + "\n").encode("ascii")


try:
    result = main(sys.argv[2:])
except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError,
        zipfile.BadZipFile):
    print("reproduce.sh: check arguments, pins and reproduction", file=sys.stderr)
    sys.exit(2)
sys.stdout.buffer.write(result)
PY
