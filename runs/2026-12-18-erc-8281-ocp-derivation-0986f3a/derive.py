"""ERC-8281 independent normative derivation from a pinned input projection."""
import hashlib
import json
from pathlib import Path
import re
import sys

COMMIT = "0986f3adf0f888f07df8d5be05e8a44c5bc38558"
SPEC = "4bbc331b7fed0ddbf1e5673bdd858ceb525c39982d44acc2d00809c860fd933b"
INPUTS = "3020dfd44cec641518ed82aabcab2a491a4fc853678d0e1187d9ba1e9a09cfb8"
MASK = (1 << 64) - 1
# Keccak-f[1600]. Index x + 5*y, with x increasing across each row.
RHO = (0, 1, 62, 28, 27,
       36, 44, 6, 55, 20,
       3, 10, 43, 25, 39,
       41, 45, 15, 21, 8,
       18, 2, 61, 56, 14)


def rotate(word, n):
    return ((word << n) | (word >> (64 - n))) & MASK


def permute(a):
    lfsr = 1
    for _ in range(24):
        # Theta
        parity = [a[x] ^ a[x+5] ^ a[x+10] ^ a[x+15] ^ a[x+20]
                  for x in range(5)]
        delta = [parity[x-1] ^ rotate(parity[(x+1) % 5], 1)
                 for x in range(5)]
        # Rho and pi
        b = [0] * 25
        for y in range(5):
            for x in range(5):
                i = x + 5*y
                b[y + 5*((2*x + 3*y) % 5)] = rotate(a[i] ^ delta[x], RHO[i])
        # Chi
        for offset in range(0, 25, 5):
            row = b[offset:offset+5]
            for x in range(5):
                a[offset+x] = row[x] ^ (~row[(x+1) % 5] & row[(x+2) % 5])
        # Iota. Advance the round constant generator seven times per round.
        for j in range(7):
            if lfsr & 1:
                a[0] ^= 1 << ((1 << j) - 1)
            lfsr = ((lfsr << 1) ^ (0x71 if lfsr & 128 else 0)) & 255


def keccak256(message):
    rate = 136
    buf = bytearray(message)
    buf.append(1)
    buf.extend(bytes(-len(buf) % rate))
    buf[-1] |= 128
    a = [0] * 25
    for start in range(0, len(buf), rate):
        for i in range(17):
            pos = start + i*8
            a[i] ^= int.from_bytes(buf[pos:pos+8], "little")
        permute(a)
    return b"".join(w.to_bytes(8, "little") for w in a[:4])


def hx(b):
    return "0x" + b.hex()


EVENT = "Recorded(bytes32,address)"
CALL = "record(bytes32)"


def constants(event, call):
    return {"topic0": hx(keccak256(event.encode("ascii"))),
            "interface_id": hx(keccak256(call.encode("ascii"))[:4])}


def known_answers(lines):
    empty = keccak256(b"").hex()
    if empty != "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470":
        raise ValueError("Keccak empty input")
    answers = constants(EVENT, CALL)
    for n, key, literal in (
        (62, "topic0", "0xdca60c2087041cbb12d9a57628c6cad28ecbd0437e47c7ab6c3aa6e162bf4497"),
        (66, "interface_id", "0xb5c645bd")
    ):
        if answers[key] != literal or ("`" + literal + "`") not in lines[n-1]:
            raise ValueError("Keccak constant at L" + str(n))
    return dict(answers, keccak256_empty="0x" + empty)


def checksum(address):
    # ERC-55 as required at L110 and L117.
    lower = address[2:].lower()
    mask = keccak256(lower.encode("ascii")).hex()
    return "0x" + "".join(c.upper() if int(m, 16) >= 8 else c
                          for c, m in zip(lower, mask))


def raw(s):
    if not re.fullmatch(r"0x(?:[a-fA-F0-9]{2})*", s):
        raise ValueError("invalid fixture bytes")
    return bytes.fromhex(s[2:])


def word(s):
    b = raw(s)
    if len(b) != 32:
        raise ValueError("invalid fixture word")
    return b


class Rejection(Exception):
    pass


def require(ok, code, reason, *lines):
    if not ok:
        raise Rejection(code, reason, lines)


def schema(e):
    fields = ("version", "digest", "hash_function", "chain_id", "contract",
              "tx_hash", "block_number", "receipt_log_position", "committer")
    require(all(k in e for k in fields), "missing_field",
            "A required envelope field is absent.", 90)
    require(e["version"] == "erc8281/1", "version",
            repr(e["version"]) + " does not match erc8281/1 exactly.", 129)
    for key, n in (("digest", 108), ("chain_id", 109), ("contract", 110),
                   ("tx_hash", 111), ("block_number", 112),
                   ("receipt_log_position", 113), ("committer", 117),
                   ("block_hash", 127)):
        if key not in e:
            continue
        s = e[key]
        if key in ("chain_id", "block_number", "receipt_log_position"):
            require(isinstance(s, str) and re.fullmatch(r"0|[1-9][0-9]*", s),
                    key + "_format", f"{key} {s!r} is not canonical decimal.", n)
        elif key in ("contract", "committer"):
            require(isinstance(s, str) and re.fullmatch(r"0x[0-9a-fA-F]{40}", s),
                    key + "_format", f"Invalid {key} address.", n)
            canonical = checksum(s)
            require(s == canonical, key + "_checksum",
                    f"{key} {s} fails ERC-55. Canonical form is {canonical}.", n)
        else:
            require(isinstance(s, str) and re.fullmatch(r"0x[0-9a-f]{64}", s),
                    key + "_format",
                    f"{key} {s!r} requires 0x and 64 lowercase hex digits.", n)


def recompute(name, data):
    if name == "sha2-256":
        return hashlib.sha256(data).digest()
    if name == "keccak-256":
        return keccak256(data)
    if name == "blake2b-256":
        return hashlib.blake2b(data, digest_size=32).digest()
    raise Rejection("hash_function", f"{name!r} is outside the closed registry.",
                    (82, 74, 148))


def extract(e, f, topic0, keyed, trace):
    chain = int(f["eth_chainId"], 16)
    require(chain == int(e["chain_id"]), "chain",
            f"Endpoint chain {chain} differs from chain {e['chain_id']}.", 135, 109)
    r = f["receipt"]
    # Model the fixture as a one-entry lookup for the requested transaction.
    # The alternative treats it as an unconditional endpoint response.
    if r is not None and keyed and word(r["transactionHash"]) != word(e["tx_hash"]):
        trace["fixture_transaction"] = r["transactionHash"]
        r = None
    require(r is not None, "no_receipt",
            f"No receipt for {e['tx_hash']} under the transaction-keyed lookup.",
            135, 160)
    require("status" in r, "missing_status", "Receipt has no status.", 135)
    require(int(r["status"], 16) == 1, "status",
            f"Receipt status is {r['status']}. Success requires 1.", 135)
    p = int(e["receipt_log_position"])
    logs = r["logs"]
    trace["receipt_log_position"] = p
    require(p < len(logs), "position",
            f"Position {p} is outside a receipt with {len(logs)} log(s).",
            136, 113, 115)
    log = logs[p]
    require(raw(log["address"]) == raw(e["contract"]), "emitter",
            f"Emitter {log['address']} differs from contract {e['contract']}.",
            137, 70)
    t = log["topics"]
    require(len(t) == 3, "topic_count",
            f"Selected log has {len(t)} topics. Exactly three are required.", 138)
    require(word(t[0]) == topic0, "topic0",
            f"Topic 0 {t[0]} differs from {hx(topic0)}.", 138, 62)
    digest, committer = word(t[1]), word(t[2])[-20:]
    trace.update(on_chain_digest=hx(digest), on_chain_committer=hx(committer))
    if "block_hash" in e:
        require(word(e["block_hash"]) == word(r["blockHash"]), "block_hash",
                f"Receipt blockHash {r['blockHash']} differs from {e['block_hash']}.",
                142, 127)
    return digest, committer, r


def evaluate(v, topic0, keyed=True):
    e = v["envelope"]
    trace = {}
    try:
        schema(e)
        name = e["hash_function"]
        prime = recompute(name, raw(v["observation_hex"]))
        trace.update(hash_function=name, H_prime=hx(prime))
        digest = word(e["digest"])
        require(prime == digest, "recomputed_digest",
                f"{name} gives {hx(prime)}, different from digest {e['digest']}.",
                149, 148, 84)
        logged, who, r = extract(e, v["fixtures"], topic0, keyed, trace)
        require(logged == digest, "logged_digest",
                f"Topic 1 at position {trace['receipt_log_position']} is {hx(logged)}, "
                f"different from digest {e['digest']}.", 150, 139, 136, 115)
        require(who == raw(e["committer"]), "committer",
                f"Logged address {hx(who)} differs from {e['committer']}.", 151, 140)
        block = int(r["blockNumber"], 16)
        require(block == int(e["block_number"]), "block_number",
                f"Receipt block {block} differs from {e['block_number']}.", 152)
    except Rejection as failure:
        code, reason, lines = failure.args
        return dict(verdict="reject", code=code, reason=reason,
                    lines=[f"L{n}" for n in (*lines, 158)], trace=trace)
    return dict(verdict="accept", code="verified",
                reason="The observation digest, selected log, committer and block "
                       "satisfy all applicable checks.",
                lines=["L154", "L146-L152", "L135-L142", "L90", "L115", "L138", "L160"],
                trace=trace)


def derive(v, answers):
    if "signatures" in v:
        sig = v["signatures"]
        event, call = sig["topic0_signature"], sig["interface_id_signature"]
        values = constants(event, call)
        if (event, call) != (EVENT, CALL) or any(
                values[k] != answers[k] for k in values):
            raise ValueError("signature or constant mismatch")
        return dict(id=v["id"], kind="constants", verdict="match",
                    code="constants", reason="Both signatures yield the ERC literals.",
                    lines=["L62", "L66", "L58", "L64"], trace=values)
    topic = word(answers["topic0"])
    result = dict(id=v["id"], kind="envelope", **evaluate(v, topic))
    alternative = evaluate(v, topic, keyed=False)
    if alternative["verdict"] != result["verdict"]:
        result["unconditional_response"] = alternative
    return result


def main(md, projection):
    spec = Path(md).read_bytes()
    data = sys.stdin.buffer.read() if projection == "-" else Path(projection).read_bytes()
    if hashlib.sha256(spec).hexdigest() != SPEC or hashlib.sha256(data).hexdigest() != INPUTS:
        raise ValueError("input pin")
    answers = known_answers(spec.decode("utf-8").split("\n"))
    rows = json.loads(data)
    if len(rows) != 33 or len({v["id"] for v in rows}) != 33:
        raise ValueError("vector set")
    result = dict(commit=COMMIT, spec_sha256=SPEC, projection_sha256=INPUTS,
                  known_answers=answers, receipt_model="transaction-keyed",
                  vectors=[derive(v, answers) for v in rows])
    return (json.dumps(result, indent=2, ensure_ascii=True) + "\n").encode("ascii")


if __name__ == "__main__":
    try:
        payload = main(*sys.argv[1:])
    except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError):
        print("derive.py: input or self-test failure", file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write(payload)
