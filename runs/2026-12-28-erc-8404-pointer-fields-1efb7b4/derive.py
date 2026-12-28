#!/usr/bin/env python3
"""ERC-8404 pointer cases. Offline derivation for the pinned input ZIP only."""

import argparse
import base64
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import zipfile


ROOT = "ERC-8404-PR22-1EFB7B4-INPUTS-v1"
ZIP_PIN = "2bfcfba722cdb1c592c6d67a0c71614b1c65be709b79693b53a066ff11d1ca98"
BOOT_PIN = "148afeb484d3866c1caae82e574182c1b748dd461dfaeb1d8095ecf4905690c1"
INSTALLED = "5851d0dc41a18c5d6c570f79b5f95bdcfc7632883d65378a38fbac81a529fea1"
EDITS = (
    ("canonicalResultContract", "reasonCodeProjection", "/reason", "Code"),
    ("evidenceSetContract", "schemaPointer", "#/$defs/evidence", "Set"),
)
TERMINATORS = (0x0A, 0x0D, 0x2028, 0x2029)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def read_inputs(path):
    raw = path.read_bytes()
    check(len(raw) == 43258 and digest(raw) == ZIP_PIN, "input ZIP mismatch")
    with zipfile.ZipFile(BytesIO(raw)) as z:
        prefix = ROOT + "/"
        sums = prefix + "SHA256SUMS"
        files = {}
        for line in z.read(sums).decode("ascii").splitlines():
            pin, path = line.split("  ")
            data = z.read(prefix + path)
            check(path not in files and digest(data) == pin, "bad pin: " + path)
            files[path] = data
        check(len(files) == 12 and sorted(z.namelist()) ==
              sorted([sums] + [prefix + k for k in files]), "unexpected inventory")
    return files


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, "duplicate decoded name")
        result[key] = value
    return result


def forbidden(token):
    raise ValueError("invalid numeric token: " + token)


def parse(raw, dependency=False):
    # ERC L89-L93. The trusted schema has integer minItems keywords.
    check(not raw.startswith(b"\xef\xbb\xbf"), "initial BOM")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                     parse_int=int if dependency else forbidden,
                     parse_float=forbidden, parse_constant=forbidden)

    def scalars(v):
        if type(v) is str:
            check(all(not 0xD800 <= ord(c) <= 0xDFFF for c in v), "lone surrogate")
        elif type(v) is list:
            for x in v:
                scalars(x)
        elif type(v) is dict:
            for k, x in v.items():
                scalars(k)
                scalars(x)
    scalars(obj)
    return obj


# ERC L95-L121. No JSON encoder or regular expression engine in this codec.
ESCAPE = {34: '\\"', 92: '\\\\', 8: '\\b', 9: '\\t', 10: '\\n', 12: '\\f', 13: '\\r'}


def quote(value):
    out = ['"']
    for char in value:
        n = ord(char)
        check(not 0xD800 <= n <= 0xDFFF, "lone surrogate")
        if n in ESCAPE:
            out.append(ESCAPE[n])
        elif n < 32:
            out.append("\\u%04x" % n)
        else:
            out.append(char)
    out.append('"')
    return "".join(out)


def serialize(value):
    if value is None:
        return "null"
    if type(value) is bool:
        return "true" if value else "false"
    if type(value) is str:
        return quote(value)
    if type(value) is list:
        return "[" + ",".join(serialize(x) for x in value) + "]"
    if type(value) is dict and all(type(k) is str for k in value):
        keys = sorted(value, key=lambda k: tuple(map(ord, k)))
        return "{" + ",".join(quote(k) + ":" + serialize(value[k]) for k in keys) + "}"
    raise ValueError("outside RVR domain")


def canonical(value):
    return serialize(value).encode("utf-8")


def is_digest(s):
    return type(s) is str and len(s) == 64 and all(c in "0123456789abcdef" for c in s)


def matches(pattern, value, excluded):
    # Exact reductions of the five bootstrap patterns. ECMA-262 ed. 11,
    # 11.3 and 21.2.2.1, .6, .8. No multiline or dotAll flag.
    if pattern == "^/.*$":
        return value.startswith("/") and all(ord(c) not in excluded for c in value[1:])
    if pattern == "^#(?:/.*)?$":
        return value == "#" or (value.startswith("#/") and
                                all(ord(c) not in excluded for c in value[2:]))
    if pattern == "^[0-9a-f]{64}$":
        return is_digest(value)
    if pattern == "^[A-Za-z0-9][A-Za-z0-9._-]*$":
        alnum = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
        return bool(value) and value[0] in alnum and all(c in alnum + "._-" for c in value)
    if pattern == r"^[^/\\:][^\\:]*$":
        return bool(value) and value[0] != "/" and "\\" not in value and ":" not in value
    raise ValueError("unexpected bootstrap pattern")


def violations(root, instance, excluded):
    # The complete assertion and applicator subset used by this pinned schema.
    types = {"object": dict, "array": list, "string": str, "boolean": bool}
    known = {"$id", "$schema", "$defs", "title", "description", "$ref", "type",
             "required", "properties", "additionalProperties", "minItems",
             "items", "const", "enum", "pattern"}

    def visit(rule, value, path):
        check(set(rule) <= known, "unsupported keyword")
        if "$ref" in rule:
            ref = rule["$ref"]
            check(ref.startswith("#/$defs/") and len(rule) == 1, "unexpected reference")
            yield from visit(root["$defs"][ref[8:]], value, path)
            return
        if "type" in rule and type(value) is not types[rule["type"]]:
            yield path, "type"
            return
        if "const" in rule and value != rule["const"]:
            yield path, "const"
        if "enum" in rule and value not in rule["enum"]:
            yield path, "enum"
        if "pattern" in rule and not matches(rule["pattern"], value, excluded):
            yield path, "pattern"
        if "properties" in rule:
            props = rule["properties"]
            if not set(rule.get("required", [])) <= set(value):
                yield path, "required"
            if rule.get("additionalProperties") is False and set(value) - set(props):
                yield path, "additionalProperties"
            for k, child in props.items():
                if k in value:
                    yield from visit(child, value[k], path + (k,))
        if "items" in rule:
            if len(value) < rule.get("minItems", 0):
                yield path, "minItems"
            for i, member in enumerate(value):
                yield from visit(rule["items"], member, path + (i,))
    return list(visit(root, instance, ()))


def receipt_ok(r):
    hashes = {"claimDigest", "evidenceSetDigest", "verificationProfileDigest", "resultDigest"}
    return (set(r) == hashes | {"outcome", "reasonCode"} and
            all(is_digest(r[k]) for k in hashes) and type(r["reasonCode"]) is str and
            r["outcome"] in ("VERIFIED", "REFUTED", "UNVERIFIABLE"))


def step_three(files, manifest, candidate):
    # ERC L408. Only raw dependency integrity and payload availability.
    contracts = manifest["profileSchemaContract"]
    deps = [contracts["manifest"], contracts["constraints"],
            manifest["verificationSpecification"],
            *manifest["conformanceVectorSet"]["members"], *manifest["schemaContracts"]]
    for dep in deps:
        if not dep["requiredForRecomputation"]:
            continue
        key = "package/" + dep["path"]
        if key not in files:
            return "DEPENDENCY_UNAVAILABLE"
        if digest(files[key]) != dep["sha256"]:
            return "DEPENDENCY_DIGEST_MISMATCH"
    members = candidate["evidenceSet"]["members"]
    check(len(members) == 1 and members[0]["status"] == "PRESENT" and
          members[0]["id"] == "subject", "unexpected descriptor")
    encoded = candidate["payloadsBase64"].get("subject")
    if encoded is None or base64.b64encode(base64.b64decode(encoded, validate=True)) != encoded.encode("ascii"):
        return "PRESENT_PAYLOAD_UNAVAILABLE"
    return None


def first_stop(files, schema, manifest, alpha, receipt, excluded):
    if not receipt_ok(receipt):
        return "1", "GATE_REJECTED", "RECEIPT_SHAPE"
    if violations(schema, manifest, excluded):
        return "1", "GATE_REJECTED", "PROFILE_SCHEMA_INVALID"
    identity = digest(canonical(manifest))
    if identity != receipt["verificationProfileDigest"]:
        return "2", "GATE_REJECTED", "SELECTED_PROFILE_DIGEST_MISMATCH"
    if manifest["profileSchemaContract"]["manifest"]["sha256"] != BOOT_PIN:
        return "2", "GATE_REJECTED", "BOOTSTRAP_PIN_MISMATCH"
    failure = step_three(files, manifest, alpha["candidate"])
    if failure:
        return "3", "CANNOT_RECOMPUTE", failure
    if identity != INSTALLED:
        return "4", "CANNOT_RECOMPUTE", "PROFILE_UNSUPPORTED"
    raise ValueError("case beyond the derived procedure prefix")


def derive(files, excluded=TERMINATORS):
    trusted = files["trust/manifest.schema.json"]
    check(digest(trusted) == BOOT_PIN, "independent bootstrap mismatch")
    schema = parse(trusted, dependency=True)
    base = parse(files["package/verification-profile.json"])
    alpha = parse(files["examples/alpha.json"])
    diagnostics = parse(files["report-contract.json"])["diagnostics"]
    raw = canonical(base)
    check(len(raw) == 3659 and digest(raw) == INSTALLED ==
          alpha["receipt"]["verificationProfileDigest"], "anchor mismatch")
    check(not violations(schema, base, excluded), "base envelope failure")
    rows = []
    for section, key, left, right in EDITS:
        check(base[section][key] == left + right, "pointer baseline mismatch")
        for code in (0x2028, 0x0085):
            manifest = deepcopy(base)
            manifest[section][key] = left + chr(code) + right
            edited = canonical(manifest)
            before = ('"' + left + right + '"').encode("ascii")
            pos = raw.index(before) + 1 + len(left)
            insert = {0x2028: bytes.fromhex("e280a8"), 0x0085: bytes.fromhex("c285")}[code]
            check(raw.count(before) == 1 and edited == raw[:pos] + insert + raw[pos:],
                  "unexpected canonical difference")
            pin = digest(edited)
            for run in ("A", "B"):
                receipt = alpha["receipt"].copy()
                if run == "B":
                    receipt["verificationProfileDigest"] = pin
                step, disposition, reason = first_stop(files, schema, manifest, alpha,
                                                       receipt, excluded)
                check(reason in diagnostics[step][disposition], "unlisted diagnostic")
                # Every supported stop precedes the only invocation at ERC L421.
                check(step in ("1", "2", "3", "4"), "unexpected invocation boundary")
                rows.append(dict(field=section + "." + key, scalar="U+%04X" % code,
                                 run=run, manifestDigest=pin, step=step,
                                 disposition=disposition, reason=reason, evaluations="0"))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, default=Path(ROOT + ".zip"))
    args = parser.parse_args()
    try:
        rows = derive(read_inputs(args.archive))
        result = (json.dumps(rows, indent=2, ensure_ascii=True) + "\n").encode("ascii")
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
