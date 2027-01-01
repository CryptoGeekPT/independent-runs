"""Reproduce the recorded bytes and check the combined case statuses."""
import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent
EXPECTED = ROOT / "expected"
INPUT_HASHES = {
    "CLAIMS.md": "ee2d46dd979399a08e16d6723e9d2260f8258c7329c4a1fcaa22327ddc34ff7b",
    "cases.json": "682d4da31bf096cb7a031df7e338d834e059b2d7eb50c41abccfa83d298eeacb",
}
NOTES_HASH = "60f51b88be9310411f878e2545c835c4e8aec44f214761eb254514215c213cc0"
OUTPUT_HASH = "f94ec22242eb88f5e85efd776b0840b4d9b31ba1e1ed6e4ab0fd6700f2d8044d"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_inputs(folder):
    # Check the bytes that will be used. Do not reopen either input.
    files = {}
    failed = []
    for name, digest in INPUT_HASHES.items():
        try:
            raw = (folder / name).read_bytes()
        except OSError:
            failed.append(name + " could not be read")
            continue
        if hashlib.sha256(raw).hexdigest() != digest:
            failed.append(name + " SHA-256 mismatch")
        files[name] = raw
    if failed:
        print(", ".join(failed), file=sys.stderr)
        raise SystemExit(2)
    return files


# Keccak-f[1600], lane x + 5*y. Each lane is a little-endian 64-bit word.
MASK = (1 << 64) - 1
ROTATIONS = (
     0,  1, 62, 28, 27,
    36, 44,  6, 55, 20,
     3, 10, 43, 25, 39,
    41, 45, 15, 21,  8,
    18,  2, 61, 56, 14,
)
CONSTANTS = (
    0x0000000000000001, 0x0000000000008082, 0x800000000000808a,
    0x8000000080008000, 0x000000000000808b, 0x0000000080000001,
    0x8000000080008081, 0x8000000000008009, 0x000000000000008a,
    0x0000000000000088, 0x0000000080008009, 0x000000008000000a,
    0x000000008000808b, 0x800000000000008b, 0x8000000000008089,
    0x8000000000008003, 0x8000000000008002, 0x8000000000000080,
    0x000000000000800a, 0x800000008000000a, 0x8000000080008081,
    0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
)


def rotate(value, n):
    return ((value << n) | (value >> (64 - n))) & MASK


def permute(a):
    for constant in CONSTANTS:
        # Theta
        c = [a[x] ^ a[x+5] ^ a[x+10] ^ a[x+15] ^ a[x+20] for x in range(5)]
        d = [c[(x-1) % 5] ^ rotate(c[(x+1) % 5], 1) for x in range(5)]
        # Rho and Pi
        b = [0] * 25
        for i in range(25):
            y, x = divmod(i, 5)
            b[y + 5*((2*x + 3*y) % 5)] = rotate(a[i] ^ d[x], ROTATIONS[i])
        # Chi and Iota
        for start in range(0, 25, 5):
            row = b[start:start+5]
            for x in range(5):
                a[start+x] = row[x] ^ ((~row[(x+1) % 5]) & row[(x+2) % 5])
        a[0] ^= constant


def keccak(data):
    rate = 136
    buf = bytearray(data)
    buf.append(0x01)
    buf.extend(bytes(-len(buf) % rate))
    buf[-1] |= 0x80
    lanes = [0] * 25
    for start in range(0, len(buf), rate):
        for i in range(rate // 8):
            pos = start + 8*i
            lanes[i] ^= int.from_bytes(buf[pos:pos+8], "little")
        permute(lanes)
    return b"".join(v.to_bytes(8, "little") for v in lanes[:4])


def check_key(lines, supplied):
    try:
        from cryptography.exceptions import UnsupportedAlgorithm
        from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey
    except ImportError:
        print("ML-DSA-65 unavailable. reviewerKey was not recalculated."
              " Using the value in CLAIMS.md.", file=sys.stderr)
        return
    try:
        pk = MLDSA65PrivateKey.from_seed_bytes(bytes(range(32))).public_key()
        raw = pk.public_bytes_raw()
    except UnsupportedAlgorithm:
        print("ML-DSA-65 unsupported. reviewerKey was not recalculated."
              " Using the value in CLAIMS.md.", file=sys.stderr)
        return
    require(len(raw) == 1952 and hx(raw[:32]) in lines[92], "Public key mismatch")
    require(hx(sha(raw)) == supplied, "reviewerKey mismatch")
    print("ML-DSA-65 reviewerKey recalculated and matched.", file=sys.stderr)

def sha(data):
    return hashlib.sha256(data).digest()


def hx(data):
    return "0x" + data.hex()


def encode(fields):
    words = [keccak(b"CheckedPayments.v1.approve")]
    for name in ("chainId", "contract", "id", "payer", "to", "amount",
                 "purpose", "reviewerKey", "expires", "verdict"):
        value = fields[name]
        if name in ("purpose", "reviewerKey", "verdict", "payer", "to", "contract"):
            raw = bytes.fromhex(value.removeprefix("0x"))
            require(len(raw) == (20 if name in ("contract", "payer", "to") else 32), "Wrong width for field")
            words.append(raw.rjust(32, b"\x00"))
        else:
            width = 64 if name == "expires" else 256
            number = int(value, 16 if value.startswith("0x") else 10)
            require(0 <= number < 2 ** width, "Integer outside field range")
            words.append(number.to_bytes(32, "big"))
    return b"".join(words)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def record_bytes(value):
    return record_result(canonical(value))


def record_result(data):
    verdict = sha(data)
    msg = b"CheckedPayments.v1.refuse" + verdict
    require(len(msg) == 57, "Wrong refusal length")
    return dict(canonical_length=len(data), verdict=hx(verdict),
                refusal_message=hx(msg))


def examples(claims, inputs):
    lines = [""] + claims.splitlines()
    order = lines[90].strip().strip("`")
    require(order == inputs["base_order_file"], "Order text mismatch")
    check_key(lines, inputs["base_fields"]["reviewerKey"])
    f = inputs["base_fields"].copy()
    for name, value in (("purpose", sha(order.encode("utf-8"))),
                        ("verdict", sha(b"example verdict"))):
        require(hx(value) == f[name], "Worked field mismatch")
        f[name] = hx(value)
    data = encode(f)
    require(len(data) == 352, "Wrong ABI length")
    for i, line in enumerate(lines[97 : 108]):
        require(data[32*i:32*i+32].hex() == re.findall(r"`([0-9a-f]{64})`", line)[0], "ABI word mismatch")
    require(hx(keccak(data)) in lines[111], "Signed digest mismatch")
    print("Signed bytes matched.", file=sys.stderr)
    record = json.loads(lines[118])
    require([c["name"] for c in record["checks"]] == inputs["check_names"], "Check name mismatch")
    require(canonical(record) == lines[118].encode("utf-8"), "Canonical bytes mismatch")
    result = record_bytes(record)
    require(result["canonical_length"] == 1144, "Record length mismatch")
    require(result["verdict"] in lines[121] and result["refusal_message"] in lines[125], "Verdict or refusal mismatch")
    print("Record and refusal matched.", file=sys.stderr)


def annotate_record(ident, text, fits, alt):
    if fits == "no":
        return dict(fits=False, canonical_length=None, verdict=None, refusal_message=None)
    require(fits == "yes", "Invalid record flag")
    value = json.loads(text)
    variants = {
        "J05": r'{"s":"say \u0022no\u0022 to a\u005cb"}',
        "J08": r'{"s":"line1\u000aline2"}',
        "J09": r'{"s":"a\/b"}',
        "J10": r'{"a":true,"B":true}',
    }
    if ident in variants:
        data = variants[ident].encode("ascii")
        require(json.loads(data) == value and data != canonical(value), "Invalid alternative encoding")
        alt.update(fits=True, canonical_json=variants[ident], **record_result(data))
    return dict(fits=True, **record_bytes(value))


def table_rows(text):
    for line in text.splitlines():
        if re.match(r"^\| [A-Z][0-9]{2} \|", line):
            yield [v.strip() for v in line.strip("|").split("|")]


def transcribe(case, row):
    """Copy the manual judgments. Use case values only for byte calculations."""
    ident, *columns, reading = row
    require(ident == case["id"], "Case id mismatch")
    kind = case["kind"]
    alt = None if reading == "-" else dict(reading=reading)
    if kind == "digest":
        basis, reason = columns
        result = dict(approvalDigest=hx(keccak(encode(case["fields"]))))
    elif kind == "signature_hash":
        signature, basis, reason = columns
        require(signature.split("(")[0] == case["name"], "Signature name mismatch")
        raw = keccak(signature.encode("ascii"))
        result = dict(signature=signature)
        if case["type"] == "event":
            result["topic"] = hx(raw)
        else:
            result["selector"] = hx(raw[:4])
        if case["type"] == "error":
            result["assumption"] = "No arguments."
    elif kind == "record":
        fits, basis, reason = columns
        result = annotate_record(ident, case["input_text"], fits, alt)
    elif kind in ("hold", "release", "refund"):
        outcome, basis, reason = columns
        fields = ("result", "error", "event", "state_after", "money_to")
        values = [None if v == "-" else v for v in outcome.split()]
        require(len(values) == len(fields), "Malformed call row")
        result = dict(zip(fields, values))
        basis += ", Functions L15, Events L23-27"
    elif kind == "reviewer":
        decision, checks, label, basis, reason = columns
        message, length = {
            "A": ("approvalDigest", 32),
            "R": ("ASCII(CheckedPayments.v1.refuse) || verdict", 57),
        }[label]
        failed = [] if checks == "-" else checks.split(", ")
        result = dict(decision=decision, failed_checks=failed,
                      signed_message=message, message_length=length)
        basis += ", C14, L73-74, L118"
    else:
        require(kind == "invariant", "Unknown case kind")
        follows, basis, reason, check = columns
        require(follows in ("yes", "no"), "Invalid invariant flag")
        result = dict(follows=follows == "yes", external_check=check)
    require(reason and basis, "Missing rationale or basis")
    return dict(id=ident, **result, undecided=alt is not None, alternative=alt,
                basis=basis)


def check_status(results):
    comparison = json.loads((EXPECTED / "second-derivation.json").read_bytes())
    by_id = {p["id"]: p for p in results}
    primary = comparison["primary_results"]
    differences = primary["differences"]
    require(comparison["cases_compared"] == len(results) == 130,
            "Comparison count mismatch")
    require(primary["matched"] == 128 and primary["differed"] == 2,
            "Primary counts mismatch")
    require([d["id"] for d in differences] == ["V15", "I03"],
            "Unexpected differences")
    values = comparison["calculated_values"]
    require(values["matches"] == 41 and values["differences"] == 0,
            "Calculated value counts mismatch")
    for item in differences:
        for name, value in item["predictions"].items():
            require(by_id[item["id"]][name] == value, "Comparison field mismatch")
    require(differences[0]["second"] == {"decision": "refuse", "failed_checks": None},
            "Unexpected V15 comparison")
    require(differences[1]["second"]["follows"] is True and
            differences[1]["after_comparison"]["follows"] is False,
            "Unexpected I03 comparison")
    more = comparison["additional_undecided"]
    extra = {item["id"] for item in more}
    require(len(more) == 6 and extra == {"J07", "J11", "H07", "H08", "V11", "V13"},
            "Additional case set mismatch")
    for item in more:
        original = by_id[item["id"]]
        require(not original["undecided"], "Repeated undecided case")
        for name, value in item["preferred"].items():
            require(original[name] == value, "Preferred result mismatch")
    unresolved = {p["id"] for p in results if p["undecided"]}
    unresolved.update(extra)
    unresolved.update(d["id"] for d in differences)
    rows = [{"id": p["id"], "status": "undecided" if p["id"] in unresolved
             else "decided"} for p in results]
    counts = dict(total=len(rows), decided=len(rows)-len(unresolved),
                  undecided=len(unresolved))
    require(counts == dict(total=130, decided=79, undecided=51), "Status counts mismatch")
    stored = json.loads((EXPECTED / "status.json").read_bytes())
    require(stored == {"counts": counts, "cases": rows}, "status.json mismatch")


def main():
    args = sys.argv[1:]
    folder = Path(args.pop(0)) if args and not args[0].startswith("-") else ROOT / "inputs"
    files = read_inputs(folder)
    require(args in ([], ["--emit"]), "Usage: calculate.py [INPUTS] [--emit]")
    inputs = json.loads(files["cases.json"])
    examples(files["CLAIMS.md"].decode("ascii"), inputs)
    raw_notes = (EXPECTED / "NOTES.md").read_bytes()
    require(sha(raw_notes).hex() == NOTES_HASH, "NOTES.md SHA-256 mismatch")
    notes = raw_notes.decode("ascii")
    cases = inputs["cases"]
    rows = list(table_rows(notes))
    require(len(rows) == len(cases) == len({c["id"] for c in cases}) == 130,
            "Case count or unique id mismatch")
    results = [transcribe(c, r) for c, r in zip(cases, rows)]
    group = notes.split("## Undecided cases by cause")[1].split("## Reproduction")[0]
    listed = re.findall(r"\b[A-Z][0-9]{2}\b", group)
    flagged = [p["id"] for p in results if p["undecided"]]
    require(len(flagged) == 45 and sorted(listed) == sorted(flagged),
            "Undecided list mismatch")
    for p in results:
        require(set(p.get("failed_checks", [])) <= set(inputs["check_names"]),
                "Unknown check name")
    output = (json.dumps(results, indent=2, ensure_ascii=True) + "\n").encode("ascii")
    require(sha(output).hex() == OUTPUT_HASH, "Regenerated SHA-256 mismatch")
    require(output == (EXPECTED / "predictions.json").read_bytes(),
            "predictions.json byte mismatch")
    check_status(results)
    print("130 predictions matched byte for byte. Status: 79 decided, 51 undecided.",
          file=sys.stderr)
    if args:
        sys.stdout.buffer.write(output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print("Check failed:", error, file=sys.stderr)
        sys.exit(1)
