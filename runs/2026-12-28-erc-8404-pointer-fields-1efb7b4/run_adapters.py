#!/usr/bin/env python3
"""Run the pinned ERC-8404 adapter commands and preserve their exact outputs.

Usage: python3 -I run_adapters.py CLONE COMMIT DERIVATION OUTPUT
The current Python interpreter is used for the Python commands. Bun and Git
must be available on PATH. Use a fresh output directory, preferably outside
the clone. A completed capture can contain failed commands. Compare it with
compare.py. Output contains the four package copies, eight inputs,
observed.json and SHA256SUMS. Each capture records exitCode and exact
stdout/stderr as base64 with separate SHA-256 digests. The process streams
are not redacted. The script adds no location or time metadata.
The script does not check out commits or fetch remote data.
"""

import argparse
import base64
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


FOLDER = Path("conformance/erc8404-1325d22d")
EDITS = (
    ("canonicalResultContract", "reasonCodeProjection", "/reason", "Code"),
    ("evidenceSetContract", "schemaPointer", "#/$defs/evidence", "Set"),
)
SCALARS = (0x2028, 0x0085)
ESCAPES = {34: '\\"', 92: '\\\\', 8: '\\b', 9: '\\t', 10: '\\n',
           12: '\\f', 13: '\\r'}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def is_hex(value, size):
    return (type(value) is str and len(value) == size and
            all(c in "0123456789abcdef" for c in value))


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate decoded JSON name")
        result[key] = value
    return result


def forbidden(token):
    raise ValueError("number outside RVR JSON domain")


def parse(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                     parse_int=forbidden, parse_float=forbidden,
                     parse_constant=forbidden)
    canonical(obj)  # Check the scalar and value domain as well.
    return obj


def quote(text):
    parts = ['"']
    for char in text:
        code = ord(char)
        need(not 0xD800 <= code <= 0xDFFF, "lone surrogate")
        if code in ESCAPES:
            parts.append(ESCAPES[code])
        elif code < 32:
            parts.append("\\u%04x" % code)
        else:
            parts.append(char)
    parts.append('"')
    return "".join(parts)


def serialize(value):
    # ERC-8404 at 1325d22d, L89-L121: scalar order, literal noncontrol
    # characters, exact escapes, no numbers, no normalization or whitespace.
    if value is None:
        return "null"
    if type(value) is bool:
        return "true" if value else "false"
    if type(value) is str:
        return quote(value)
    if type(value) is list:
        return "[" + ",".join(serialize(x) for x in value) + "]"
    if type(value) is dict:
        keys = sorted(value, key=lambda k: tuple(map(ord, k)))
        return "{" + ",".join(quote(k) + ":" + serialize(value[k])
                              for k in keys) + "}"
    raise ValueError("value outside RVR JSON domain")


def canonical(value):
    return serialize(value).encode("utf-8")


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=True, indent=2, allow_nan=False)
            + "\n").encode("ascii")


def edit_bytes(raw, old, new, edited):
    # Keep every other input byte when the original token occurs once.
    # Otherwise use the exact canonical spelling of the edited JSON value.
    token = quote(old).encode("utf-8")
    if raw.count(token) == 1:
        candidate = raw.replace(token, quote(new).encode("utf-8"), 1)
        if parse(candidate) == edited:
            return candidate
    return canonical(edited)


def call(command, cwd):
    return subprocess.run(command, cwd=str(cwd), stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=False)


def checked(command, cwd, message):
    result = call(command, cwd)
    need(result.returncode == 0, message)
    return result.stdout


def git_clean(git, clone, expected):
    top = checked([git, "rev-parse", "--show-toplevel"], clone,
                  "cannot determine clone root").decode("utf-8").rstrip("\r\n")
    need(Path(top).resolve() == clone, "clone argument must be the repository root")
    head = checked([git, "rev-parse", "HEAD"], clone,
                   "cannot determine HEAD").decode("ascii").strip()
    need(head == expected, "HEAD does not match expected commit")
    status = checked([git, "status", "--porcelain=v1", "--untracked-files=all",
                      "--ignore-submodules=none"], clone, "git status failed")
    need(not status, "clone tree is not clean")


def version(command, cwd):
    result = call(command, cwd)
    need(result.returncode == 0, "version command failed")
    return (result.stdout or result.stderr).decode("utf-8").strip()


def relative_arg(target, cwd):
    # On a different Windows drive a relative path is unavailable. The
    # command may then use an absolute argument, never stored as metadata.
    try:
        return os.path.relpath(target, cwd)
    except ValueError:
        return str(target)


def capture(result):
    # Raw bytes are represented losslessly, including empty streams and
    # any final LF. Do not recode or redact diagnostics from the process.
    return {
        "exitCode": result.returncode,
        "stdoutBase64": base64.b64encode(result.stdout).decode("ascii"),
        "stderrBase64": base64.b64encode(result.stderr).decode("ascii"),
        "stdoutSha256": digest(result.stdout),
        "stderrSha256": digest(result.stderr),
    }


def plan(derivation, manifest_raw, alpha_raw):
    rows = parse(derivation)
    need(type(rows) is list and len(rows) == 8, "eight derivation rows required")
    base = parse(manifest_raw)
    alpha = parse(alpha_raw)
    old_pin = alpha["receipt"]["verificationProfileDigest"]
    base_digest = digest(canonical(base))
    need(is_hex(old_pin, 64), "invalid alpha profile digest")
    packages, cases = [], []
    for section, key, left, right in EDITS:
        field = section + "." + key
        old = left + right
        need(base[section][key] == old, "unexpected original pointer: " + field)
        for scalar in SCALARS:
            name = "U+%04X" % scalar
            new = left + chr(scalar) + right
            edited = deepcopy(base)
            edited[section][key] = new
            raw = edit_bytes(manifest_raw, old, new, edited)
            canon = canonical(parse(raw))
            pin = digest(canon)
            package_id = "p%02d" % (len(packages) + 1)
            packages.append((package_id, raw, len(canon), pin))
            for run in ("A", "B"):
                row = rows[len(cases)]
                identity = {"field": field, "scalar": name, "run": run,
                            "manifestDigest": pin}
                need(type(row) is dict and all(row.get(k) == v
                     for k, v in identity.items()),
                     "derivation case or manifest digest mismatch: " +
                     field + " " + name + " " + run + " computed " + pin)
                inp = alpha_raw
                receipt_pin = old_pin
                if run == "B":
                    updated = deepcopy(alpha)
                    updated["receipt"]["verificationProfileDigest"] = pin
                    inp = edit_bytes(alpha_raw, old_pin, pin, updated)
                    receipt_pin = pin
                case_id = "c%02d" % (len(cases) + 1)
                cases.append((case_id, package_id, identity, inp, receipt_pin))
    return base_digest, packages, cases


def manifest_sums(output):
    files = sorted((p for p in output.rglob("*") if p.is_file()),
                   key=lambda p: p.relative_to(output).as_posix())
    body = "".join(digest(p.read_bytes()) + "  " + p.relative_to(output).as_posix()
                   + "\n" for p in files)
    (output / "SHA256SUMS").write_bytes(body.encode("utf-8"))


def execute(args):
    clone = args.clone.resolve(strict=True)
    output = args.output.absolute()
    need(not os.path.lexists(output), "output directory already exists")
    output = output.resolve()
    need(is_hex(args.commit, 40), "expected commit must be 40 lowercase hex digits")
    git = shutil.which("git")
    bun = shutil.which("bun")
    need(git is not None, "git not found on PATH")
    need(bun is not None, "bun not found on PATH")
    python = sys.executable
    git_clean(git, clone, args.commit)
    folder = clone / FOLDER
    source = folder / "package"
    derivation = args.derivation.read_bytes()
    base_digest, packages, cases = plan(
        derivation, (source / "verification-profile.json").read_bytes(),
        (folder / "examples/alpha.json").read_bytes())
    versions = {"python": version([python, "--version"], clone),
                "bun": version([bun, "--version"], clone)}
    # Reserve the directory only after all inputs and digests pass.
    output.mkdir(parents=True, exist_ok=False)
    base_args = ["-I", "-B", "-S", FOLDER.as_posix() + "/check.py", "--legacy"]
    base = capture(call([python, *base_args], clone))
    (output / "packages").mkdir()
    (output / "inputs").mkdir()
    package_info = []
    for pid, raw, length, pin in packages:
        path = output / "packages" / pid
        shutil.copytree(source, path)
        manifest = path / "verification-profile.json"
        manifest.write_bytes(raw)
        actual = canonical(parse(manifest.read_bytes()))
        need(len(actual) == length and digest(actual) == pin, "copied manifest mismatch")
        package_info.append({
            "package": "packages/" + pid,
            "manifestDigest": pin,
            "canonicalBytes": length,
        })
    reports = []
    for cid, pid, identity, inp, receipt_pin in cases:
        package = output / "packages" / pid
        path = output / "inputs" / (cid + ".json")
        path.write_bytes(inp)
        tail = ["--verify", relative_arg(path, folder), "--package",
                relative_arg(package, folder)]
        py = capture(call([python, "-I", "-B", "-S", "adapter.py", *tail], folder))
        ts = capture(call([bun, "adapter.ts", *tail], folder))
        reports.append({
            "case": cid,
            **identity,
            "package": "packages/" + pid,
            "input": "inputs/" + cid + ".json",
            "inputSha256": digest(inp),
            "receiptProfileDigest": receipt_pin,
            "adapters": {"python": py, "bun": ts},
        })
    observed = {
        "commit": args.commit,
        "derivationSha256": digest(derivation),
        "originalManifestDigest": base_digest,
        "versions": versions,
        "base": base,
        "packages": package_info,
        "cases": reports,
    }
    (output / "observed.json").write_bytes(json_bytes(observed))
    manifest_sums(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clone", type=Path)
    parser.add_argument("commit", metavar="COMMIT")
    parser.add_argument("derivation", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        execute(args)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Error: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
