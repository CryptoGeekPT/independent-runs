"""Reproduce the recorded readings and the three record calculations."""
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
EXPECTED = HERE / "expected"
NOTES_HASH = "b8204ea25d042fbd218e7bcf90b5da95c762681bd3deecc663bf462440db8032"
PREDICTIONS_HASH = "b0cb6ff7598e5e1b1ecd80cf96f98bfad3de45b4ab89f66ecf2daf82d90df6dd"
PINS = {
    "CLAIMS-WORK.md": "b496ef3ff619cb8596ceebe7bc82aaf0106a2e3b2883ffe7b29dae8ce747e414",
    "CLAIMS.md": "ee2d46dd979399a08e16d6723e9d2260f8258c7329c4a1fcaa22327ddc34ff7b",
    "cases.json": "ee23cea96bfc02d66d78482cd7b4c667e01b08deab2c7291c7a1407c16825fd7",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).digest()


def hx(data):
    return "0x" + data.hex()


def read_inputs(directory):
    verified = {}
    for name, pin in PINS.items():
        try:
            raw = (directory / name).read_bytes()
        except OSError:
            print("Cannot read", name, file=sys.stderr)
            raise SystemExit(2)
        if sha(raw).hex() != pin:
            print("SHA-256 mismatch for", name, file=sys.stderr)
            raise SystemExit(2)
        verified[name] = raw
    return verified


def commitments(inputs):
    order = inputs["base_order_file"].encode("utf-8")
    check = inputs["base_check_file"].encode("utf-8")
    purpose = hx(sha(order))
    named = hx(sha(check))
    require(purpose == inputs["base_fields"]["purpose"], "Wrong purpose")
    require(named == json.loads(order)["work_check"]["python_sha256"],
            "Wrong check hash")
    print("Matched purpose", purpose, file=sys.stderr)
    print("Matched check", named, file=sys.stderr)


# Keccak-f[1600]. Lane index x + 5*y, with 64-bit little-endian lanes.
MASK = (1 << 64) - 1


def rol(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK


def permutation(a):
    register = 1
    for _ in range(24):
        # Theta
        c = [a[x] ^ a[x+5] ^ a[x+10] ^ a[x+15] ^ a[x+20] for x in range(5)]
        for x in range(5):
            mix = c[(x-1) % 5] ^ rol(c[(x+1) % 5], 1)
            for i in range(x, 25, 5):
                a[i] ^= mix
        # Rho and Pi along the 24-lane cycle.
        x, y = 1, 0
        carry = a[1]
        for t in range(24):
            x, y = y, (2*x + 3*y) % 5
            i = x + 5*y
            shift = ((t+1)*(t+2)//2) % 64
            carry, a[i] = a[i], rol(carry, shift)
        # Chi
        for offset in range(0, 25, 5):
            row = a[offset:offset+5]
            for i in range(5):
                a[offset+i] = row[i] ^ (~row[(i+1) % 5] & row[(i+2) % 5])
        # Iota. Generate the seven round-constant bits in sequence.
        for j in range(7):
            if register & 1:
                a[0] ^= 1 << ((1 << j) - 1)
            register = ((register << 1) & 255) ^ (0x71 if register & 128 else 0)


def keccak256(data):
    rate = 136
    buf = bytearray(data)
    buf.append(1)
    buf.extend(bytes(-len(buf) % rate))
    buf[-1] |= 128
    state = [0] * 25
    for offset in range(0, len(buf), rate):
        for i in range(17):
            start = offset + 8*i
            state[i] ^= int.from_bytes(buf[start:start+8], "little")
        permutation(state)
    return b"".join(x.to_bytes(8, "little") for x in state[:4])


def approval_words(fields, verdict):
    words = [keccak256(b"CheckedPayments.v1.approve")]
    for key in ("chainId", "contract", "id", "payer", "to", "amount",
                "purpose", "reviewerKey", "expires"):
        value = fields[key]
        if key in ("chainId", "id", "amount", "expires"):
            n = int(value)
            width = 64 if key == "expires" else 256
            require(0 <= n < (1 << width), "Invalid integer " + key)
            word = n.to_bytes(32, "big")
        else:
            width = 20 if key in ("contract", "payer", "to") else 32
            require(value.startswith("0x"), "Invalid hex prefix")
            raw = bytes.fromhex(value[2:])
            require(len(raw) == width, "Invalid width " + key)
            word = raw.rjust(32, b"\x00")
        words.append(word)
    require(len(verdict) == 32, "Wrong verdict length")
    return words + [verdict]


def check_example(claims, fields):
    lines = [""] + claims.decode("ascii").splitlines()
    example = dict(fields)
    order = lines[90].strip().strip(chr(96)).encode("ascii")
    example["purpose"] = hx(sha(order))
    words = approval_words(example, sha(b"example verdict"))
    for number, word in enumerate(words, 97):
        require(word.hex() in lines[number], "Example word mismatch")
    blob = b"".join(words)
    require(len(blob) == 352 and hx(keccak256(blob)) in lines[111],
            "Example approval digest mismatch")


def record_values(text, inputs):
    record = json.loads(text)
    work = inputs["base_work_file"].encode("utf-8")
    require(record["work_sha256"] == hx(sha(work)), "Work bytes mismatch")
    data = json.dumps(record, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")
    verdict = sha(data)
    refusal = b"CheckedPayments.v1.refuse" + verdict
    abi = b"".join(approval_words(inputs["base_fields"], verdict))
    require(len(refusal) == 57 and len(abi) == 352, "Wrong message length")
    return dict(canonical_length=len(data), verdict=hx(verdict),
                refusal_message=hx(refusal), approvalDigest=hx(keccak256(abi)))


def unpack(kind, cell):
    """Transcribe one manual table cell without evaluating any scenario."""
    if kind == "review":
        ran, result, signed = cell.split()
        require(ran in ("true", "false"), "Invalid run flag")
        require(result in ("passed", "failed", "no_answer", "not_run", "none"),
                "Invalid result")
        require(signed in ("approval", "refusal", "nothing"), "Invalid signature label")
        return dict(check_run=ran == "true", result=result, signed=signed)
    if kind == "environment":
        return dict(observation=json.loads(cell))
    require(kind == "record", "Unknown kind")
    return dict(answer=json.loads(cell))


def regenerate(inputs, notes):
    cases = inputs["cases"]
    rows = [line.strip("|").split("|") for line in notes.splitlines()
            if re.match(r"^\| [WER][0-9]{2} \|", line)]
    require(len(rows) == len(cases) == len({c["id"] for c in cases}) == 74,
            "Wrong case count or duplicate id")
    output = []
    for case, row in zip(cases, rows):
        ident, cell, basis, reason, other, support = (v.strip() for v in row)
        require(ident == case["id"] and basis and reason, "Incomplete or misplaced row")
        kind = case["kind"]
        if "input_text" in case:
            require(kind == "record" and cell == "bytes", "Expected a byte calculation")
            fields = record_values(case["input_text"], inputs)
        else:
            fields = unpack(kind, cell)
        alt = None
        require((other == "-") == (support == "-"), "Incomplete alternative")
        if other != "-":
            alt = dict(**unpack(kind, other), basis=support)
        output.append(dict(id=ident, **fields, undecided=alt is not None,
                           alternative=alt, basis=basis))
    summary = notes.split("## Undecided cases by cause")[1].split("## Reproduction")[0]
    listed = re.findall(r"\b[WER][0-9]{2}\b", summary)
    flagged = [p["id"] for p in output if p["undecided"]]
    require(sorted(listed) == sorted(flagged) and len(flagged) == 41,
            "Undecided list mismatch")
    return (json.dumps(output, ensure_ascii=True, indent=2) + "\n").encode("ascii")


def check_status(rows):
    """Check consistency with the reported comparison, not a second run."""
    report = json.loads((EXPECTED / "second-derivation.json").read_bytes())
    indexed = {row["id"]: row for row in rows}
    first = {row["id"] for row in rows if row["undecided"]}
    require(report["cases_compared"] == len(indexed) == 74, "Wrong comparison size")
    record = report["record_calculations"]
    require(report["base_values"]["matched"] is True and record["matched"] is True,
            "Reported value comparison differs")
    require(record["ids"] == ["R08", "R09", "R10"] and
            record["fields"] == ["canonical_length", "verdict",
                                 "refusal_message", "approvalDigest"],
            "Wrong record comparison scope")
    primary = report["primary_results"]
    differences = primary["differences"]
    require([d["id"] for d in differences] == ["W16", "W42"] and
            primary["differed"] == len(differences) and
            primary["matched"] == len(rows) - len(differences),
            "Wrong primary comparison")
    for d in differences:
        original = indexed[d["id"]]
        require(original["undecided"] and d["undecided_in_both"] is True,
                "Difference must remain undecided")
        for key in ("check_run", "result", "signed"):
            require(original[key] == d["predictions"][key] and
                    original["alternative"][key] == d["second"][key],
                    "Wrong preferred result for " + d["id"])
    more = [d["id"] for d in report["undecided_only_in_second"]]
    fewer = [i for group in report["decided_only_in_second"] for i in group["ids"]]
    require(more == ["R06"] and "R06" not in first, "Wrong additional case")
    require(fewer == ["W02", "W03", "W04", "W05", "W06", "W07", "W13", "E10"]
            and set(fewer) <= first, "Wrong status differences")
    second = (first - set(fewer)) | set(more)
    disagreements = {d["id"] for d in differences}
    require(disagreements <= first & second, "Unexpected disagreement")
    unresolved = first | second | disagreements
    cases = [{"id": name, "status": "undecided" if name in unresolved else "decided"}
             for name in indexed]
    counts = dict(total=len(cases), decided=len(cases)-len(unresolved),
                  undecided=len(unresolved))
    require(counts == dict(total=74, decided=32, undecided=42), "Wrong counts")
    actual = json.loads((EXPECTED / "status.json").read_bytes())
    require(actual == dict(counts=counts, cases=cases), "status.json differs")
    print("Combined status matched. 32 decided, 42 undecided.", file=sys.stderr)


def main():
    args = sys.argv[1:]
    emit = "--emit" in args
    if emit:
        args.remove("--emit")
    require(len(args) <= 1, "Usage: calculate.py [INPUTS] [--emit]")
    raw = read_inputs(Path(args[0]) if args else HERE / "inputs")
    inputs = json.loads(raw["cases.json"])
    commitments(inputs)
    check_example(raw["CLAIMS.md"], inputs["base_fields"])
    notes = (EXPECTED / "NOTES.md").read_bytes()
    require(sha(notes).hex() == NOTES_HASH, "NOTES.md SHA-256 mismatch")
    result = regenerate(inputs, notes.decode("ascii"))
    require(sha(result).hex() == PREDICTIONS_HASH, "Regenerated SHA-256 mismatch")
    check_status(json.loads(result))
    if emit:
        sys.stdout.buffer.write(result)
    else:
        require(result == (EXPECTED / "predictions.json").read_bytes(),
                "predictions.json differs")
        print("Matched all 74 predictions byte for byte.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print("Verification failed", error, file=sys.stderr)
        sys.exit(1)
