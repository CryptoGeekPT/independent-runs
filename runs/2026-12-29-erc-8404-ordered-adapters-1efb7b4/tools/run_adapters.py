"""Capture two independent adapter invocations per pinned case."""
import argparse
import base64
import copy
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


COMMIT = "1efb7b40c8283ca3810de03438df1db100c8700e"
MANIFEST = "58c039f38cb80b755f4c7666043744141cf40f274eac4e2e3b35b555df399147"
PREDICTIONS = "a32d5c72283fb8ae856766f7c1a0d823f2f13295dcbf670c08299fdae7cf8f04"
TIMEOUT = 120


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=True, indent=2, allow_nan=False)
            + "\n").encode("ascii")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def command(args, cwd):
    proc = subprocess.run(args, cwd=cwd, stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=TIMEOUT, check=True)
    return proc.stdout


def preflight(checkout, inputs, predictions, out, snapshot):
    require(not out.exists() and not out.is_symlink(), "output already exists")
    head = command(["git", "rev-parse", "HEAD"], checkout).strip()
    require(head == COMMIT.encode("ascii"), "unexpected checkout HEAD")
    require(command(["git", "status", "--porcelain"], checkout) == b"",
            "checkout is not clean")

    manifest = (inputs / "SHA256SUMS").read_bytes()
    require(digest(manifest) == MANIFEST, "input SHA256SUMS pin mismatch")
    files = {}
    for line in manifest.decode("ascii").splitlines():
        expected, name = line.split("  ", 1)
        data = (inputs / name).read_bytes()
        require(digest(data) == expected, "input digest mismatch: " + name)
        files[name] = data

    source = checkout / "conformance" / "erc8404-1325d22d"
    package = source / "package"
    require(package.is_dir() and not package.is_symlink(), "missing package")
    require(not any(p.is_symlink() for p in package.rglob("*")),
            "unexpected package symlink")
    # Check the same package bytes that all 132 invocations will receive.
    shutil.copytree(package, snapshot / "package", copy_function=shutil.copyfile)
    supplied = {p.relative_to(inputs).as_posix() for p in
                (inputs / "package").rglob("*") if p.is_file()}
    require(supplied == {n for n in files if n.startswith("package/")},
            "unexpected input package file set")
    for name in sorted(supplied):
        require((snapshot / name).read_bytes() == files[name],
                "checkout bytes differ: " + name)
    require((snapshot / "package" / "vectors.json").is_file(), "missing checkout vectors.json")
    for script in ("adapter.py", "adapter.ts"):
        require((source / script).is_file(), "missing " + script)

    frozen = (predictions / "predictions.json").read_bytes()
    require(digest(frozen) == PREDICTIONS, "prediction pin mismatch")
    cases = json.loads(files["cases.json"])
    require([c["id"] for c in cases] == [p["id"] for p in json.loads(frozen)],
            "case order mismatch")
    bun = shutil.which("bun")
    require(bun is not None, "bun not found")
    bun = str(Path(bun).absolute())
    version = command([bun, "--version"], checkout).decode("ascii").strip()
    require(re.fullmatch(r"[a-zA-Z0-9._+-]+", version), "unexpected bun version")
    return source, cases, json.loads(files["examples/alpha.json"]), bun, version


def edit(doc, pkg, change):
    op = change["op"]
    if op == "original_text":
        raw = change["text"].encode("utf-8")
        doc["originalBase64"] = base64.b64encode(raw).decode("ascii")
        return
    path = change["path"]
    if op.startswith("package_"):
        target = pkg / path
        if op == "package_delete":
            target.unlink()
        elif op == "package_append_hex":
            with target.open("ab") as stream:
                stream.write(bytes.fromhex(change["hex"]))
        elif op == "package_write_text":
            target.write_bytes(change["text"].encode("utf-8"))
        elif op == "package_replace_text":
            text = target.read_bytes().decode("utf-8")
            old = change["old"]
            require(text.count(old) == 1, "expected exactly one replacement")
            target.write_bytes(text.replace(old, change["new"]).encode("utf-8"))
        else:
            raise ValueError("unrecognized package operation")
        return
    node = doc
    for key in path[:-1]:
        node = node[key]
    key = path[-1]
    if op == "set":
        node[key] = copy.deepcopy(change["value"])
    elif op == "append":
        node[key].append(copy.deepcopy(change["value"]))
    elif op == "delete":
        del node[key]
    else:
        raise ValueError("unrecognized input operation")


def capture(source, base, case, prefix, dest):
    # Rebuild even between languages so neither inherits the other's writes.
    with tempfile.TemporaryDirectory(prefix="rvr-") as directory:
        root = Path(directory).resolve()
        pkg = root / "package"
        shutil.copytree(source / "package", pkg, copy_function=shutil.copyfile)
        doc = copy.deepcopy(base)
        for change in case["ops"]:
            edit(doc, pkg, change)
        request = root / "input.json"
        request.write_bytes(encode(doc))
        args = prefix + ["--verify", str(request), "--package", str(pkg)]
        try:
            proc = subprocess.run(args, cwd=root, stdin=subprocess.DEVNULL,
                                  capture_output=True, timeout=TIMEOUT)
            stdout, stderr = proc.stdout, proc.stderr
            code, timed_out = proc.returncode, False
        except subprocess.TimeoutExpired as exc:
            stdout, stderr = exc.stdout or b"", exc.stderr or b""
            code, timed_out = None, True
        dest.write_bytes(stdout)
        return {"exitCode": code, "timedOut": timed_out,
                "stdoutSha256": digest(stdout), "stdoutBytes": len(stdout),
                "stderrBytes": len(stderr)}


def run(args):
    with tempfile.TemporaryDirectory(prefix="rvr-base-") as directory:
        return capture_all(args, Path(directory))


def capture_all(args, snapshot):
    checkout = args.checkout.resolve(strict=True)
    source, cases, base, bun, version = preflight(
        checkout, args.inputs_dir, args.predictions_dir, args.out_dir, snapshot)
    commands = {
        "py": [sys.executable, "-I", "-B", "-S", str(source / "adapter.py")],
        "ts": [bun, str(source / "adapter.ts")],
    }
    args.out_dir.mkdir(parents=True, exist_ok=False)
    observed = args.out_dir / "observed"
    observed.mkdir()
    log = {"commit": COMMIT, "python": list(sys.version_info), "bun": version,
           "inputsManifestSha256": MANIFEST, "predictionsSha256": PREDICTIONS,
           "runs": []}
    timeouts = nonzero = 0
    for case in cases:
        row = {"id": case["id"]}
        for key, prefix in commands.items():
            dest = observed / (case["id"] + "." + key + ".json")
            record = capture(snapshot, base, case, prefix, dest)
            row[key] = record
            timeouts += int(record["timedOut"])
            nonzero += int(record["exitCode"] not in (0, None))
        log["runs"].append(row)
    (observed / "runs.json").write_bytes(encode(log))
    print("cases={} invocations={} nonzero={} timeouts={}".format(
        len(cases), 2 * len(cases), nonzero, timeouts))
    return 2 if timeouts else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "inputs_dir", "predictions_dir", "out_dir"):
        parser.add_argument(name, type=Path)
    try:
        return run(parser.parse_args())
    except (OSError, ValueError, subprocess.SubprocessError, shutil.Error) as exc:
        detail = str(exc) if type(exc) is ValueError else type(exc).__name__
        print("Capture failed: " + detail, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
