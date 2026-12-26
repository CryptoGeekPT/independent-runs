#!/usr/bin/env python3
"""Reads the signed chain heads that sebbi.pro attaches to a consistency proof.

Standard library only.

Usage:
    python3 -I read_chain_head.py <inputs folder> <report.txt>

Inputs (as fetched, not edited):
    proof-76188-91229.json   /x/consistency/proof?first=76188&second=91229
    root.json                /x/consistency/root
    scitt-keys.json          /.well-known/scitt-keys  (a CBOR COSE key set)
    consistency-proof-76188-91229-of-21-dec.json   the same proof as served on 21 December

What it does, following https://sebbi.pro/x/chainhead/spec (format sebbi-chain-head/1):
    1. checks its own building blocks (Ed25519, CBOR deterministic form, RFC 9162);
    2. reads the key set and recomputes the RFC 9679 thumbprint;
    3. for each signed head, verifies the COSE_Sign1 signature over the detached payload
       and takes the size and the root from the signed payload, not from the JSON beside it;
    4. runs the RFC 9162 section 2.1.4.2 consistency check with those sizes and roots;
    5. measures which newer sizes the proof alone would accept, and what the signature adds.

The report is written by this script with LF line endings.
"""
import base64
import hashlib
import json
import os
import sys
import time

OUT = []
FAILS = 0
SCAN_TO = 1 << 20


def say(line=""):
    OUT.append(line)


def check(name, ok, detail=""):
    global FAILS
    if not ok:
        FAILS += 1
    say(("PASS " if ok else "FAIL ") + name + ((" : " + str(detail)) if detail else ""))


def sha256(b):
    return hashlib.sha256(b).digest()


# ---------------------------------------------------------------- Ed25519 (RFC 8032, 5.1.7)

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)


def p_add(a, b):
    A = (a[1] - a[0]) * (b[1] - b[0]) % P
    B = (a[1] + a[0]) * (b[1] + b[0]) % P
    C = 2 * a[3] * b[3] * D % P
    Dd = 2 * a[2] * b[2] % P
    E, F, G, H = B - A, Dd - C, Dd + C, B + A
    return (E * F % P, G * H % P, F * G % P, E * H % P)


def p_mul(s, pt):
    q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            q = p_add(q, pt)
        pt = p_add(pt, pt)
        s >>= 1
    return q


def p_equal(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % P == 0 and (a[1] * b[2] - b[1] * a[2]) % P == 0


def p_decode(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    if x2 == 0:
        return None if sign else (0, y, 1, 0)
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P:
        x = x * SQRT_M1 % P
    if (x * x - x2) % P:
        return None
    if (x & 1) != sign:
        x = P - x
    return (x, y, 1, x * y % P)


_BY = 4 * pow(5, P - 2, P) % P
BASE = p_decode(_BY.to_bytes(32, "little"))
IDENT = (0, 1, 1, 0)


def ed25519_verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64:
        return False
    A, R = p_decode(pub), p_decode(sig[:32])
    s = int.from_bytes(sig[32:], "little")
    if A is None or R is None or s >= L:
        return False
    k = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % L
    return p_equal(p_mul(s, BASE), p_add(R, p_mul(k, A)))


def small_order(b):
    pt = p_decode(b)
    return pt is None or p_equal(p_mul(8, pt), IDENT)


# ---------------------------------------------------------------- CBOR (RFC 8949), the subset used here

class Tag:
    def __init__(self, number, value):
        self.number, self.value = number, value


class Bad(Exception):
    pass


def _head(b, i):
    """Returns (major, additional info, argument, next index, minimal?)."""
    if i >= len(b):
        raise Bad("truncated")
    major, info = b[i] >> 5, b[i] & 31
    i += 1
    if info < 24:
        return major, info, info, i, True
    if info > 27:
        raise Bad("indefinite length or reserved additional information")
    n = 1 << (info - 24)
    if i + n > len(b):
        raise Bad("truncated")
    arg = int.from_bytes(b[i:i + n], "big")
    floor = (24, 256, 65536, 4294967296)[info - 24]
    return major, info, arg, i + n, arg >= floor


def cbor_decode(b, i=0, notes=None):
    """Decodes one item. notes collects every departure from deterministic form (RFC 8949, 4.2.1)."""
    notes = [] if notes is None else notes
    major, info, arg, i, minimal = _head(b, i)
    if major == 7:
        if info in (20, 21, 22):
            return (False, True, None)[info - 20], i
        raise Bad("simple value or float not used by this format")
    if not minimal:
        notes.append("argument not in its shortest form (major type %d)" % major)
    if major == 0:
        return arg, i
    if major == 1:
        return -1 - arg, i
    if major in (2, 3):
        if i + arg > len(b):
            raise Bad("truncated string")
        raw = bytes(b[i:i + arg])
        return (raw if major == 2 else raw.decode("utf-8")), i + arg
    if major == 4:
        out = []
        for _ in range(arg):
            v, i = cbor_decode(b, i, notes)
            out.append(v)
        return out, i
    if major == 5:
        out, keys = {}, []
        for _ in range(arg):
            k0 = i
            k, i = cbor_decode(b, i, notes)
            keys.append(bytes(b[k0:i]))
            v, i = cbor_decode(b, i, notes)
            if isinstance(k, (list, dict)) or k in out:
                raise Bad("map key repeated or not a simple key")
            out[k] = v
        if keys != sorted(keys):
            notes.append("map keys not in bytewise order of their encodings")
        return out, i
    v, i = cbor_decode(b, i, notes)
    return Tag(arg, v), i


def cbor_one(b):
    """Decodes exactly one item. Returns (value, list of departures from deterministic form)."""
    notes = []
    v, i = cbor_decode(b, 0, notes)
    if i != len(b):
        raise Bad("bytes after the item")
    return v, notes


def enc_head(major, n):
    if n < 24:
        return bytes([major << 5 | n])
    for info, size in ((24, 1), (25, 2), (26, 4), (27, 8)):
        if n < 1 << (8 * size):
            return bytes([major << 5 | info]) + n.to_bytes(size, "big")
    raise ValueError("too large")


def cbor_encode(v):
    """Deterministic encoding (RFC 8949, 4.2.1) of the value kinds used here."""
    if v is None:
        return b"\xf6"
    if isinstance(v, bool):
        return b"\xf5" if v else b"\xf4"
    if isinstance(v, int):
        return enc_head(0, v) if v >= 0 else enc_head(1, -1 - v)
    if isinstance(v, bytes):
        return enc_head(2, len(v)) + v
    if isinstance(v, str):
        e = v.encode("utf-8")
        return enc_head(3, len(e)) + e
    if isinstance(v, list):
        return enc_head(4, len(v)) + b"".join(cbor_encode(x) for x in v)
    if isinstance(v, dict):
        items = sorted((cbor_encode(k), cbor_encode(x)) for k, x in v.items())
        return enc_head(5, len(items)) + b"".join(k + x for k, x in items)
    if isinstance(v, Tag):
        return enc_head(6, v.number) + cbor_encode(v.value)
    raise ValueError("kind not used here")


def deterministic(b):
    try:
        v, notes = cbor_one(b)
    except Bad:
        return False
    return not notes and cbor_encode(v) == b


# ---------------------------------------------------------------- RFC 9162

def node(a, b):
    return sha256(b"\x01" + a + b)


def verify_consistency(first, second, first_root, second_root, proof):
    """RFC 9162, section 2.1.4.2."""
    if first == second:
        return first_root == second_root and not proof
    if not 0 < first < second:
        return False
    p = list(proof)
    if first & (first - 1) == 0:
        p = [first_root] + p
    if not p:
        return False
    fn, sn = first - 1, second - 1
    while fn & 1:
        fn >>= 1
        sn >>= 1
    fr = sr = p[0]
    for c in p[1:]:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            fr, sr = node(c, fr), node(c, sr)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            sr = node(sr, c)
        fn >>= 1
        sn >>= 1
    return sn == 0 and fr == first_root and sr == second_root


def mth(leaves):
    if len(leaves) == 1:
        return leaves[0]
    k = 1
    while k * 2 < len(leaves):
        k *= 2
    return node(mth(leaves[:k]), mth(leaves[k:]))


def make_proof(m, leaves, whole=True):
    """RFC 9162, section 2.1.4.1, SUBPROOF. Used only by the self-test."""
    n = len(leaves)
    if m == n:
        return [] if whole else [mth(leaves)]
    k = 1
    while k * 2 < n:
        k *= 2
    if m <= k:
        return make_proof(m, leaves[:k], whole) + [mth(leaves[k:])]
    return make_proof(m - k, leaves[k:], False) + [mth(leaves[:k])]


def runs(xs):
    out, start, prev = [], None, None
    for x in xs:
        if start is None:
            start = prev = x
        elif x == prev + 1:
            prev = x
        else:
            out.append((start, prev))
            start = prev = x
    if start is not None:
        out.append((start, prev))
    return out


# ---------------------------------------------------------------- self-tests

def self_tests():
    say("Part 1. The reader's own building blocks")
    pk = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
    sg = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
                       "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    check("Ed25519: RFC 8032 test vector 1 accepted, altered message and altered signature refused",
          ed25519_verify(pk, b"", sg) and not ed25519_verify(pk, b"x", sg) and not ed25519_verify(pk, b"", sg[:-1] + b"\x0a"))
    # deterministic form, per CBOR type: the short form passes, a valid longer form is flagged
    cases = [
        ("unsigned integer", "0a", "180a"),
        ("unsigned integer, two bytes", "1903e8", "1a000003e8"),
        ("negative integer", "27", "3807"),
        ("byte string", "4201ff", "580201ff"),
        ("text string", "63616263", "7803616263"),
        ("array", "820102", "98020102"),
        ("map", "a10102", "b8010102"),
        ("map key order", "a2010203" + "04", "a2030401" + "02"),
        ("tag", "d28100", "d900128100"),
        ("tag, content in long form", "d28100", "d2811800"),
        ("nested byte string length", "8143010203", "815803010203"),
    ]
    ok, flagged = True, True
    for name, short, long_ in cases:
        ok &= deterministic(bytes.fromhex(short))
        flagged &= not deterministic(bytes.fromhex(long_))
        try:
            a, _ = cbor_one(bytes.fromhex(short))
            b, _ = cbor_one(bytes.fromhex(long_))
            same = cbor_encode(a) == cbor_encode(b) if name != "map key order" else True
        except Bad:
            same = False
        flagged &= same
    check("CBOR: %d short forms pass as deterministic (integers, strings, array, map, tag)" % len(cases), ok)
    check("CBOR: the %d matching longer or reordered forms decode to the same value and are flagged" % len(cases), flagged)
    check("CBOR: indefinite length, trailing bytes and a repeated map key are refused",
          not deterministic(bytes.fromhex("9f0102ff")) and not deterministic(bytes.fromhex("0a0a")) and not deterministic(bytes.fromhex("a201020103")))
    leaves = [sha256(b"\x00" + b"leaf %d" % i) for i in range(40)]
    good = bad = True
    for n in range(1, 41):
        for m in range(1, n + 1):
            pr = make_proof(m, leaves[:n])
            r1, r2 = mth(leaves[:m]), mth(leaves[:n])
            good &= verify_consistency(m, n, r1, r2, pr)
            if m < n:
                bad &= not verify_consistency(m, n, r1, sha256(r2), pr)
    check("RFC 9162: every pair of sizes up to 40 verifies on a tree built here, and a changed root is refused", good and bad)
    say("")


# ---------------------------------------------------------------- the signed heads

def read_head(label, h, keys):
    """Verifies one signed head. Returns (size, root bytes, iat) from the signed payload, or None."""
    say("  %s" % label)
    cose = base64.b64decode(h["head_cose_base64"], validate=True)
    payload = base64.b64decode(h["payload_cbor_base64"], validate=True)
    try:
        env, env_notes = cbor_one(cose)
        pl, pl_notes = cbor_one(payload)
    except Bad as ex:
        check("  %s decodes as CBOR" % label, False, ex)
        return None
    shape = isinstance(env, Tag) and env.number == 18 and isinstance(env.value, list) and len(env.value) == 4 \
        and isinstance(env.value[0], bytes) and isinstance(env.value[1], dict) and env.value[2] is None and isinstance(env.value[3], bytes)
    check("  COSE_Sign1 with tag 18, four elements, detached payload (nil)", shape)
    if not shape:
        return None
    protected_raw, unprotected, _, sig = env.value
    prot, prot_notes = cbor_one(protected_raw)
    check("  envelope, protected header and payload are each in deterministic form",
          deterministic(cose) and deterministic(protected_raw) and deterministic(payload),
          "; ".join(env_notes + prot_notes + pl_notes))
    cwt = prot.get(15) if isinstance(prot, dict) else None
    check("  protected header: alg EdDSA (-8), content type application/sebbi-chain-head+cbor, kid, CWT claims iss, sub chain-head, iat",
          isinstance(prot, dict) and sorted(prot) == [1, 3, 4, 15] and prot[1] == -8 and prot[3] == "application/sebbi-chain-head+cbor"
          and isinstance(prot[4], bytes) and isinstance(cwt, dict) and sorted(cwt) == [1, 2, 6] and cwt[2] == "chain-head" and type(cwt[6]) is int,
          "" if isinstance(prot, dict) else "not a map")
    check("  unprotected header is empty", unprotected == {})
    kid = prot.get(4)
    pub = keys.get(kid)
    check("  kid names a key in the key set", pub is not None, kid.hex() if isinstance(kid, bytes) else kid)
    fields = isinstance(pl, dict) and sorted(pl) == ["format", "iat", "log", "root", "size"] and pl["format"] == "sebbi-chain-head/1" \
        and type(pl["size"]) is int and isinstance(pl["root"], bytes) and len(pl["root"]) == 32 and type(pl["iat"]) is int and isinstance(pl["log"], str)
    check("  payload is the map {format, log, size, root, iat} with an integer size and a 32-byte root", fields)
    if pub is None or not fields:
        return None
    tbs = cbor_encode(["Signature1", protected_raw, b"", payload])
    good = ed25519_verify(pub, tbs, sig)
    check("  Ed25519 signature verifies over Sig_structure [Signature1, protected, h'', payload]", good)
    check("  R is not of small order", not small_order(sig[:32]))
    say("    signed payload: size %d | root %s | iat %d (%s) | log %s"
        % (pl["size"], pl["root"].hex(), pl["iat"], time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(pl["iat"])), pl["log"]))
    check("  JSON beside the head agrees with the signed payload (tree_size, root, iat, format, log)",
          h.get("tree_size") == pl["size"] and h.get("root") == pl["root"].hex() and h.get("format") == pl["format"] and h.get("log") == pl["log"]
          and h.get("iat") == time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(pl["iat"])))
    check("  iat in the CWT claims equals iat in the payload, and iss is the log's own site", cwt[6] == pl["iat"] and pl["log"].startswith(str(cwt[1])))
    check("  public_key_hex beside the head is the key the kid names", h.get("service_key", {}).get("public_key_hex") == pub.hex())
    dg = h.get("digest")
    what = [n for n, v in (("the payload", payload), ("the COSE envelope", cose), ("the Sig_structure", tbs), ("the protected header", protected_raw))
            if hashlib.sha256(v).hexdigest() == dg]
    say("    the 'digest' field is the SHA-256 of: %s" % (", ".join(what) if what else "none of payload, envelope, Sig_structure or protected header"))
    # controls: the signature must not carry over to another size or root
    alt_size = dict(pl, size=pl["size"] + 1)
    alt_root = dict(pl, root=bytes([pl["root"][0] ^ 1]) + pl["root"][1:])
    ctrl = all(not ed25519_verify(pub, cbor_encode(["Signature1", protected_raw, b"", cbor_encode(x)]), sig) for x in (alt_size, alt_root))
    check("  control: the same signature fails for size + 1 and for a root with one bit changed", good and ctrl)
    return (pl["size"], pl["root"], pl["iat"], pub, protected_raw, sig, pl) if good else None


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    folder, report = sys.argv[1], sys.argv[2]

    def load(name):
        raw = open(os.path.join(folder, name), "rb").read()
        say("  %s %d bytes sha256 %s" % (name, len(raw), hashlib.sha256(raw).hexdigest()))
        return raw

    say("Signed chain heads on a consistency proof: sizes 76188 and 91229")
    say("")
    self_tests()

    say("Part 2. Inputs and key set")
    proof_raw, root_raw = load("proof-76188-91229.json"), load("root.json")
    keys_raw, old_raw = load("scitt-keys.json"), load("consistency-proof-76188-91229-of-21-dec.json")
    d, rj, old = json.loads(proof_raw), json.loads(root_raw), json.loads(old_raw)
    ks, ks_notes = cbor_one(keys_raw)
    check("key set is a deterministic CBOR array of COSE keys", isinstance(ks, list) and all(isinstance(k, dict) for k in ks) and deterministic(keys_raw), "; ".join(ks_notes))
    keys = {}
    for k in ks:
        okp = k.get(1) == 1 and k.get(-1) == 6 and isinstance(k.get(-2), bytes) and len(k[-2]) == 32
        thumb = sha256(cbor_encode({1: 1, -1: 6, -2: k[-2]})) if okp else None
        say("  key: kty %s | alg %s | crv %s | kid %s" % (k.get(1), k.get(3), k.get(-1), k.get(2).hex() if isinstance(k.get(2), bytes) else k.get(2)))
        say("       x %s" % (k[-2].hex() if okp else "?"))
        check("key is OKP Ed25519 and its kid is the RFC 9679 thumbprint (SHA-256 of the deterministic {1, -1, -2} map)", okp and thumb == k.get(2))
        check("key is not of small order", okp and not small_order(k[-2]))
        if okp:
            keys[k.get(2)] = k[-2]
    say("")

    say("Part 3. The three signed heads")
    first = read_head("first_signed_head of the proof", d["first_signed_head"], keys)
    second = read_head("second_signed_head of the proof", d["second_signed_head"], keys)
    tip = read_head("signed_head of /x/consistency/root", rj["signed_head"], keys)
    say("")
    if not (first and second and tip):
        say("Summary: stopped, a head could not be read. %d checks failed." % FAILS)
        open(report, "w", encoding="utf-8", newline="\n").write("\n".join(OUT) + "\n")
        print("\n".join(OUT))
        return 1

    say("Part 4. Consistency with the sizes and roots taken from the signed payloads")
    proof = [bytes.fromhex(x) for x in d["consistency_proof"]]
    check("the signed sizes are the ones asked for (76188 and 91229)", first[0] == 76188 and second[0] == 91229)
    check("RFC 9162 section 2.1.4.2 verifies for (%d, %d) with the signed roots and the %d proof hashes" % (first[0], second[0], len(proof)),
          verify_consistency(first[0], second[0], first[1], second[1], proof))
    check("the proof hashes and both roots are the ones served on 21 December",
          d["consistency_proof"] == old["consistency_proof"] and first[1].hex() == old["first_root"] and second[1].hex() == old["second_root"])
    check("the older root is the one anchored in Bitcoin block 979731 (run of 21 December)",
          first[1].hex() == "401b9d6f50a73a9af1e9aee15e63c4a7674b757b6e550678d0c80836eef857b4")
    say("  iat of the three heads (first, second, tip): %d, %d, %d" % (first[2], second[2], tip[2]))
    say("  size of the log at /x/consistency/root: %d" % tip[0])
    say("")

    say("Part 5. What the proof fixes alone, and what the signature adds")
    newer = [s for s in range(first[0] + 1, SCAN_TO + 1) if verify_consistency(first[0], s, first[1], second[1], proof)]
    older = [f for f in range(1, second[0]) if verify_consistency(f, second[0], first[1], second[1], proof)]
    rn = runs(newer)
    say("  proof and roots alone, older size fixed: %d newer sizes verify, %s (tried %d to %d)"
        % (len(newer), ", ".join("%d to %d" % r for r in rn), first[0] + 1, SCAN_TO))
    say("  proof and roots alone, newer size fixed: older sizes that verify: %s" % ", ".join(str(x) for x in older))
    check("as on 23 December: 16384 newer sizes, 81921 to 98304, and one older size", rn == [(81921, 98304)] and older == [76188])
    pub, protected_raw, sig, pl = second[3], second[4], second[5], second[6]
    others = [s for s in newer if s != second[0]]
    step = max(1, len(others) // 400)
    sample = sorted(set(others[::step] + [others[0], others[-1], second[0] - 1, second[0] + 1]))
    carried = [s for s in sample if ed25519_verify(pub, cbor_encode(["Signature1", protected_raw, b"", cbor_encode(dict(pl, size=s))]), sig)]
    check("the second head's signature fails for every other size tried in that range (%d sizes, both ends and both neighbours included)" % len(sample),
          carried == [], carried)
    check("the signed newer size, %d, is one of the sizes the proof accepts" % second[0], second[0] in newer)
    say("  with the size taken from the signed payload, one newer size is left: %d" % second[0])
    say("")
    say("Summary: %d checks failed." % FAILS)
    with open(report, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
