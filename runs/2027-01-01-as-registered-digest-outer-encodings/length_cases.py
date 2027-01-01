"""Outer-encoding cases for the as-registered digest of one COSE_Sign1 statement.
#
usage: python3 -I length_cases.py case.json inputs vectors.json report.txt
#
Python standard library only. Reads one public test statement, builds twelve
outer encodings of the same signed content, and computes three digests for
each: of the bytes as they stand, with the unprotected header replaced by
the single byte a0, and of the shortest outer form. Nothing is fetched and
no service is contacted.
"""
import base64
import hashlib
import json
import sys
#
OUT = []
RESULTS = []
#
def say(line=""):
    OUT.append(line)
#
def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    say(("PASS " if ok else "FAIL ") + name + ((" : " + detail) if detail else ""))
#
def sha256hex(b):
    return hashlib.sha256(b).hexdigest()
#
# ---------------------------------------------------------------- RFC 8032
P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = (-121665 * pow(121666, P - 2, P)) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)
#
def p_add(a, b):
    X1, Y1, Z1, T1 = a
    X2, Y2, Z2, T2 = b
    A = (Y1 - X1) * (Y2 - X2) % P
    B = (Y1 + X1) * (Y2 + X2) % P
    C = T1 * 2 * D * T2 % P
    Dd = Z1 * 2 * Z2 % P
    E, F, G, H = B - A, Dd - C, Dd + C, B + A
    return (E * F % P, G * H % P, F * G % P, E * H % P)
#
def p_mul(s, pt):
    q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            q = p_add(q, pt)
        pt = p_add(pt, pt)
        s >>= 1
    return q
#
def p_equal(a, b):
    X1, Y1, Z1, _ = a
    X2, Y2, Z2, _ = b
    return (X1 * Z2 - X2 * Z1) % P == 0 and (Y1 * Z2 - Y2 * Z1) % P == 0
#
def recover_x(y, sign):
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P != 0:
        x = x * SQRT_M1 % P
    if (x * x - x2) % P != 0:
        return None
    if (x & 1) != sign:
        x = P - x
    return x
#
def p_decode(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, x * y % P)
#
GY = 4 * pow(5, P - 2, P) % P
G = (recover_x(GY, 0), GY, 1, recover_x(GY, 0) * GY % P)
#
def ed25519_verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64:
        return False
    A = p_decode(pub)
    R = p_decode(sig[:32])
    if A is None or R is None:
        return False
    s = int.from_bytes(sig[32:], "little")
    if s >= L:
        return False
    k = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % L
    return p_equal(p_mul(s, G), p_add(R, p_mul(k, A)))
#
# ------------------------------------------------------------------- CBOR
def head(b, i):
    """One CBOR head: (major type, argument, index after the head)."""
    ib = b[i]
    mt, ai = ib >> 5, ib & 31
    i += 1
    if ai < 24:
        return mt, ai, i
    if ai in (24, 25, 26, 27):
        n = 1 << (ai - 24)
        if i + n > len(b):
            raise ValueError("short head")
        return mt, int.from_bytes(b[i:i + n], "big"), i + n
    raise ValueError("indefinite or reserved length at %d" % (i - 1))
#
def cbor(b, i=0):
    """Minimal CBOR decoder: definite lengths only, which is all COSE uses."""
    mt, v, i = head(b, i)
    if mt == 0:
        return v, i
    if mt == 1:
        return -1 - v, i
    if mt in (2, 3):
        s = b[i:i + v]
        if len(s) != v:
            raise ValueError("short string")
        return (s if mt == 2 else s.decode("utf-8")), i + v
    if mt == 4:
        a = []
        for _ in range(v):
            x, i = cbor(b, i)
            a.append(x)
        return a, i
    if mt == 5:
        m = {}
        for _ in range(v):
            k, i = cbor(b, i)
            x, i = cbor(b, i)
            if k in m:
                raise ValueError("duplicate map key")
            m[k] = x
        return m, i
    if mt == 6:
        x, i = cbor(b, i)
        return ("tag", v, x), i
    if v == 22:
        return None, i
    if v in (20, 21):
        return v == 21, i
    raise ValueError("unsupported simple value %d" % v)
#
def cbor_all(b):
    v, i = cbor(b)
    if i != len(b):
        raise ValueError("trailing bytes after CBOR item")
    return v
#
def item_end(b, i):
    """Index after one data item. Accepts definite and indefinite lengths."""
    ib = b[i]
    mt, ai = ib >> 5, ib & 31
    if ai == 31:
        i += 1
        if mt in (2, 3, 4):
            while b[i] != 0xff:
                i = item_end(b, i)
            return i + 1
        if mt == 5:
            while b[i] != 0xff:
                i = item_end(b, i)
                i = item_end(b, i)
            return i + 1
        raise ValueError("unexpected break or reserved head at %d" % (i - 1))
    mt, v, j = head(b, i)
    if mt in (0, 1, 7):
        return j
    if mt in (2, 3):
        if j + v > len(b):
            raise ValueError("short string")
        return j + v
    if mt == 4:
        for _ in range(v):
            j = item_end(b, j)
        return j
    if mt == 5:
        for _ in range(2 * v):
            j = item_end(b, j)
        return j
    return item_end(b, j)
#
def enc_bstr(x):
    """Byte string with the shortest head."""
    n = len(x)
    if n < 24:
        return bytes([0x40 | n]) + x
    if n < 256:
        return b"\x58" + bytes([n]) + x
    if n < 65536:
        return b"\x59" + n.to_bytes(2, "big") + x
    raise ValueError("byte string too long for this run")
#
def bstr_content(b, s, e):
    mt, v, j = head(b, s)
    if mt != 2 or j + v != e:
        raise ValueError("item at %d is not one definite-length byte string" % s)
    return b[j:e]
#
def parse_outer(b):
    """Spans of the outer COSE_Sign1 structure, without re-encoding anything.
    Accepts tag 18 as d2 or d8 12, or no tag; an array head of any width, or
    an indefinite-length array; any well-formed map as the unprotected header."""
    i = 0
    tag = b""
    if b[0] == 0xd2:
        tag = b[0:1]
        i = 1
    elif b[0] == 0xd8 and b[1] == 0x12:
        tag = b[0:2]
        i = 2
    a0 = i
    indefinite = b[i] == 0x9f
    if indefinite:
        j = i + 1
    else:
        mt, v, j = head(b, i)
        if mt != 4 or v != 4:
            raise ValueError("not an array of four items")
    array_head = b[a0:j]
    spans = []
    for _ in range(4):
        e = item_end(b, j)
        spans.append((j, e))
        j = e
    if indefinite:
        if b[j] != 0xff:
            raise ValueError("indefinite-length array of more than four items")
        j += 1
    if j != len(b):
        raise ValueError("trailing bytes")
    us, ue = spans[1]
    if b[us] >> 5 != 5:
        raise ValueError("unprotected header is not a map")
    return {
        "tag": tag,
        "array_head": array_head,
        "indefinite_array": indefinite,
        "spans": spans,
        "protected": bstr_content(b, *spans[0]),
        "unprotected": b[us:ue],
        "payload": bstr_content(b, *spans[2]),
        "signature": bstr_content(b, *spans[3]),
    }
#
def sig_structure(protected, payload):
    return b"\x84" + b"\x6aSignature1" + enc_bstr(protected) + b"\x40" + enc_bstr(payload)
#
def digest_header_a0(b, o):
    """Replace the span of the unprotected header with a0; keep every other byte."""
    us, ue = o["spans"][1]
    return sha256hex(b[:us] + b"\xa0" + b[ue:])
#
def digest_shortest(o):
    """Tag 18 as d2, array head 84, each byte string with its shortest head,
    unprotected header a0."""
    return sha256hex(b"\xd2\x84" + enc_bstr(o["protected"]) + b"\xa0"
                     + enc_bstr(o["payload"]) + enc_bstr(o["signature"]))
#
def outer_is_shortest(b, o):
    """True when only the unprotected header differs from the shortest outer form."""
    us, ue = o["spans"][1]
    want = b"\xd2\x84" + enc_bstr(o["protected"])
    tail = enc_bstr(o["payload"]) + enc_bstr(o["signature"])
    return b[:us] == want and b[ue:] == tail
#
def build_cases(P, Y, S):
    """Twelve outer encodings of the same protected header, payload and signature."""
    hp, hy, hs = enc_bstr(P), enc_bstr(Y), enc_bstr(S)
    lp = b"\x59" + len(P).to_bytes(2, "big") + P
    ly = b"\x58" + bytes([len(Y)]) + Y
    ls = b"\x59" + len(S).to_bytes(2, "big") + S
    one = bytes.fromhex("a1044464656d6f")
    return [
        ("c01", "none: the statement as published", b"\xd2\x84" + hp + b"\xa0" + hy + hs),
        ("c02", "unprotected header with one entry, a1 04 44 64 65 6d 6f", b"\xd2\x84" + hp + one + hy + hs),
        ("c03", "unprotected header as an empty map with a one-byte length, b8 00", b"\xd2\x84" + hp + b"\xb8\x00" + hy + hs),
        ("c04", "unprotected header as an empty indefinite-length map, bf ff", b"\xd2\x84" + hp + b"\xbf\xff" + hy + hs),
        ("c05", "payload head %s instead of %s" % (ly[:2].hex(" "), hy[:1].hex()), b"\xd2\x84" + hp + b"\xa0" + ly + hs),
        ("c06", "array head 98 04 instead of 84", b"\xd2\x98\x04" + hp + b"\xa0" + hy + hs),
        ("c07", "protected header head %s instead of %s" % (lp[:3].hex(" "), hp[:2].hex(" ")), b"\xd2\x84" + lp + b"\xa0" + hy + hs),
        ("c08", "signature head %s instead of %s" % (ls[:3].hex(" "), hs[:2].hex(" ")), b"\xd2\x84" + hp + b"\xa0" + hy + ls),
        ("c09", "tag 18 as d8 12 instead of d2", b"\xd8\x12\x84" + hp + b"\xa0" + hy + hs),
        ("c10", "no tag", b"\x84" + hp + b"\xa0" + hy + hs),
        ("c11", "indefinite-length array, 9f ... ff instead of 84", b"\xd2\x9f" + hp + b"\xa0" + hy + hs + b"\xff"),
        ("c12", "c02 and c05 together", b"\xd2\x84" + hp + one + ly + hs),
    ]
#
def main():
    if len(sys.argv) != 5:
        print(__doc__)
        return 2
    case = json.load(open(sys.argv[1], "r", encoding="utf-8"))
    path = sys.argv[2] + "/" + case["input_file"]
    raw_file = open(path, "rb").read()
    say("Outer-encoding cases for the as-registered digest")
    say("source   : %s @ %s" % (case["source_repository"], case["source_commit"]))
    say("input    : %s, %d bytes, SHA-256 %s" % (case["input_file"], len(raw_file), sha256hex(raw_file)))
    say("")
    say("1. Input")
    check("input file has the pinned SHA-256", sha256hex(raw_file) == case["input_sha256"])
    doc = json.loads(raw_file.decode("utf-8"))
    label = case["statement"]
    entry = doc["statements"][label]
    A = base64.b64decode(entry["base64"])
    base = sha256hex(A)
    check("statement %s has the length and SHA-256 the file lists" % label,
          len(A) == entry["length"] and base == entry["sha256"], "%d bytes, %s" % (len(A), base))
    check("statement %s has the pinned SHA-256" % label, base == case["statement_sha256"])
    oA = parse_outer(A)
    check("statement %s is d2 84, four items, unprotected header a0" % label,
          oA["tag"] == b"\xd2" and oA["array_head"] == b"\x84" and oA["unprotected"] == b"\xa0")
    P, Y, S = oA["protected"], oA["payload"], oA["signature"]
    say("protected header %d bytes, payload %d bytes, signature %d bytes" % (len(P), len(Y), len(S)))
    tbs = sha256hex(sig_structure(P, Y))
    check("SHA-256 of the Sig_structure is the ToBeSigned digest the file lists",
          tbs == doc["tbs_digests"][label] and tbs == case["tbs_sha256"], tbs)
    ph = cbor_all(P)
    pub = ph[15][8][1][-2]
    check("protected header: alg EdDSA, cnf key OKP Ed25519",
          ph[1] == -8 and ph[15][8][1][1] == 1 and ph[15][8][1][-1] == 6 and len(pub) == 32)
    check("the signature of statement %s verifies with the cnf key" % label,
          ed25519_verify(pub, sig_structure(P, Y), S))
    say("")
    say("2. Cases")
    say("raw       = SHA-256 of the bytes as they stand")
    say("header_a0 = SHA-256 with the span of the unprotected header replaced by a0, every other byte kept")
    say("shortest  = SHA-256 of d2 84, shortest byte string heads, unprotected header a0")
    cases = build_cases(P, Y, S)
    check("case c01 is statement %s byte for byte" % label, cases[0][2] == A)
    rows = []
    for cid, change, b in cases:
        say("")
        say("%s  %s  (%d bytes)" % (cid, change, len(b)))
        o = parse_outer(b)
        same = o["protected"] == P and o["payload"] == Y and o["signature"] == S
        check("%s parses; protected header, payload and signature are those of %s" % (cid, label), same)
        ok_sig = sha256hex(sig_structure(o["protected"], o["payload"])) == tbs and \
            ed25519_verify(pub, sig_structure(o["protected"], o["payload"]), o["signature"])
        check("%s has the same ToBeSigned digest and the signature verifies" % cid, ok_sig)
        d_raw, d_a0, d_short = sha256hex(b), digest_header_a0(b, o), digest_shortest(o)
        shortest = outer_is_shortest(b, o)
        say("  raw       %s" % d_raw)
        say("  header_a0 %s" % d_a0)
        say("  shortest  %s" % d_short)
        check("%s shortest digest is the digest of statement %s" % (cid, label), d_short == base)
        if shortest:
            check("%s outer lengths are shortest: header_a0 gives the digest of statement %s" % (cid, label), d_a0 == base)
        else:
            check("%s outer form is not the shortest: header_a0 gives another digest" % cid, d_a0 != base)
        rows.append({"id": cid, "change": change, "length": len(b), "hex": b.hex(),
                     "outer_form_shortest_apart_from_unprotected_header": shortest,
                     "sha256_raw": d_raw, "sha256_header_a0": d_a0, "sha256_shortest": d_short})
    by = {r["id"]: r for r in rows}
    say("")
    say("3. Digests pinned before the run")
    for key in sorted(case["pinned"]):
        cid, field = key.split(".")
        check("%s %s is the pinned value" % (cid, field), by[cid][field] == case["pinned"][key], by[cid][field])
    check("c12 header_a0 equals c05 header_a0", by["c12"]["sha256_header_a0"] == by["c05"]["sha256_header_a0"])
    n_short = sum(1 for r in rows if r["outer_form_shortest_apart_from_unprotected_header"])
    check("header_a0 gives the digest of statement %s in %d of %d cases" % (label, case["expect_header_a0_equal"], len(rows)),
          n_short == case["expect_header_a0_equal"] and
          sum(1 for r in rows if r["sha256_header_a0"] == base) == case["expect_header_a0_equal"])
    say("")
    say("4. Controls")
    c05 = bytes.fromhex(by["c05"]["hex"])
    o5 = parse_outer(c05)
    s5 = o5["spans"][2][1] - 1
    bad = c05[:s5] + bytes([c05[s5] ^ 1]) + c05[s5 + 1:]
    ob = parse_outer(bad)
    check("one bit changed in the payload of c05: the signature no longer verifies",
          not ed25519_verify(pub, sig_structure(ob["protected"], ob["payload"]), ob["signature"]))
    try:
        parse_outer(c05[:-1])
        cut = False
    except (ValueError, IndexError):
        cut = True
    check("c05 without its last byte is refused by the reader", cut)
    vec = {
        "source": {"repository": case["source_repository"], "commit": case["source_commit"],
                   "file": case["input_path"], "file_sha256": case["input_sha256"], "statement": label},
        "digests": {
            "sha256_raw": "SHA-256 of the bytes as they stand",
            "sha256_header_a0": "SHA-256 with the span of the unprotected header replaced by the single byte a0 and every other byte kept",
            "sha256_shortest": "SHA-256 of d2 84, each of the three byte strings with its shortest head, unprotected header a0",
        },
        "statement_sha256": base,
        "tobesigned_sha256": tbs,
        "cases": rows,
    }
    with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(vec, indent=1) + "\n")
    passed = sum(1 for _, ok in RESULTS if ok)
    say("")
    say("Summary: %d of %d checks pass" % (passed, len(RESULTS)))
    with open(sys.argv[4], "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))
    return 0 if passed == len(RESULTS) else 1
#
if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, IndexError, KeyError) as exc:
        print("FAIL: " + str(exc))
        sys.exit(1)
