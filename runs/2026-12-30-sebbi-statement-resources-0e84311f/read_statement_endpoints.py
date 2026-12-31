"""Independent reader for the statement resources of one sebbi.pro entry.
Standard library only. Written from RFC 9052 (COSE_Sign1, Sig_structure),
RFC 9943 (Section 6.3: the unprotected header is an empty map before
inclusion; Section 7: a Transparent Statement carries Receipts under label
394 in the unprotected header), the COSE receipts MMR profile
(draft-ietf-scitt-receipts-mmr-profile, Leaf Values with empty ts-leaf-data,
inclusion proofs, hash_pospair64), RFC 8032 (Ed25519) and RFC 8949 (CBOR).
The Ed25519 and MMR functions are those of the reader of the run of
21 December 2026 on the same entry; its CBOR reader is rewritten here to
also give byte spans. It does not use any code published by the service.
Question: does GET /entries/{id}/statement return the Signed Statement as
registered (the bytes whose SHA-256 is the entry-digest the Receipt commits
to), and is GET /entries/{id}/transparent that same encoding with the
Receipt added under label 394 and no other byte changed?
Usage:
    python3 -I read_statement_endpoints.py <case.json> <inputs dir> <report.txt>
The report is written by this script with LF line endings.
"""
import base64
import hashlib
import json
import os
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
def sha256(b):
    return hashlib.sha256(b).digest()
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
def enc_bstr(x):
    n = len(x)
    if n < 24:
        return bytes([0x40 | n]) + x
    if n < 256:
        return b"\x58" + bytes([n]) + x
    return b"\x59" + n.to_bytes(2, "big") + x
#
def cose_spans(b):
    """Byte spans of a tagged COSE_Sign1: the tag head, the array head and the four items."""
    mt, tag, i = head(b, 0)
    if mt != 6 or tag != 18:
        raise ValueError("not CBOR tag 18")
    tag_head = b[0:i]
    mt, n, j = head(b, i)
    if mt != 4 or n != 4:
        raise ValueError("tag 18 does not hold an array of four items")
    array_head = b[i:j]
    items = []
    for _ in range(4):
        _, k = cbor(b, j)
        items.append((j, k))
        j = k
    if j != len(b):
        raise ValueError("trailing bytes after the COSE_Sign1")
    return tag_head, array_head, items
#
def map_entry_spans(b, s, e):
    """Byte spans (key, value) of the entries of the CBOR map b[s:e]."""
    mt, n, i = head(b, s)
    if mt != 5:
        raise ValueError("not a map")
    out = []
    for _ in range(n):
        k, ke = cbor(b, i)
        _, ve = cbor(b, ke)
        out.append((k, ke, ve))
        i = ve
    if i != e:
        raise ValueError("map length does not match")
    return out
#
# ------------------------------------------------------------------- MMR
def all_ones(x):
    return x != 0 and (x & (x + 1)) == 0
#
def index_height(i):
    pos = i + 1
    while not all_ones(pos):
        pos = pos - (1 << (pos.bit_length() - 1)) + 1
    return pos.bit_length() - 1
#
def hash_pospair64(pos, a, b):
    return sha256(pos.to_bytes(8, "big") + a + b)
#
def included_root(i, nodehash, proof):
    root, g = nodehash, index_height(i)
    for s in proof:
        if index_height(i + 1) > g:
            i += 1
            root = hash_pospair64(i + 1, s, root)
        else:
            i += 2 << g
            root = hash_pospair64(i + 1, root, s)
        g += 1
    return root, i
#
def leaf_value(i, ts_leaf_data, entry_digest):
    return sha256(b"\x00" + (i + 1).to_bytes(8, "big") + sha256(ts_leaf_data) + entry_digest)
#
def sig_structure(protected, payload):
    return b"\x84" + b"\x6aSignature1" + enc_bstr(protected) + b"\x40" + enc_bstr(payload)
#
def verify_receipt(raw, kid, pub, entry, label):
    """Checks one MMR receipt against an entry-digest; returns (mmr index, leaf, peak index) or None."""
    rc = cbor_all(raw)
    ok = isinstance(rc, tuple) and rc[1] == 18 and len(rc[2]) == 4
    check(label + ": CBOR tag 18 with four elements", ok)
    if not ok:
        return None
    prot_b, unprot, payload, sig = rc[2]
    prot = cbor_all(prot_b)
    check(label + ": alg -8, kid of the published key, vds 395 = 3, payload detached",
          prot.get(1) == -8 and prot.get(4) == kid and prot.get(395) == 3 and payload is None)
    proofs = unprot.get(396, {}).get(-1, [])
    check(label + ": one inclusion proof", len(proofs) == 1)
    if len(proofs) != 1:
        return None
    pr = cbor_all(proofs[0])
    idx, path = pr[0], pr[1]
    ts = pr[2] if len(pr) > 2 else b""
    say("  %s: %d bytes, mmr index %d, path of %d hashes, ts-leaf-data %d bytes"
        % (label, len(raw), idx, len(path), len(ts)))
    check(label + ": index is a leaf (height 0)", index_height(idx) == 0)
    leaf = leaf_value(idx, ts, entry)
    peak, peak_i = included_root(idx, leaf, path)
    say("  %s: peak at mmr index %d (height %d, %d leaves) = %s"
        % (label, peak_i, index_height(peak_i), 1 << index_height(peak_i), peak.hex()))
    check(label + ": Ed25519 signature over Sig_structure with the computed peak",
          ed25519_verify(pub, sig_structure(prot_b, peak), sig))
    flip = lambda b, j: b[:j] + bytes([b[j] ^ 1]) + b[j + 1:]
    check(label + ": one bit changed in the entry-digest, a path hash, the protected header or the signature fails",
          not ed25519_verify(pub, sig_structure(prot_b, included_root(idx, leaf_value(idx, ts, flip(entry, 0)), path)[0]), sig)
          and (not path or not ed25519_verify(pub, sig_structure(prot_b, included_root(idx, leaf, [flip(path[0], 0)] + path[1:])[0]), sig))
          and not ed25519_verify(pub, sig_structure(flip(prot_b, len(prot_b) - 1), peak), sig)
          and not ed25519_verify(pub, sig_structure(prot_b, peak), flip(sig, 5)))
    return idx, leaf, peak_i
#
# ------------------------------------------------------------------- HTTP
def http_response(path):
    """Status line and content-type of the last response in a curl -D header file."""
    text = open(path, "rb").read().decode("iso-8859-1")
    blocks = [blk for blk in text.replace("\r\n", "\n").split("\n\n") if blk.strip()]
    if not blocks:
        return "", ""
    lines = blocks[-1].split("\n")
    ctype = ""
    for ln in lines[1:]:
        if ln.lower().startswith("content-type:"):
            ctype = ln.split(":", 1)[1].strip()
    return lines[0].strip(), ctype
#
def file_line(path):
    b = open(path, "rb").read()
    return "%s %d bytes sha256 %s" % (os.path.basename(path), len(b), hashlib.sha256(b).hexdigest())
#
# ------------------------------------------------------------------- run
def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    case = json.load(open(sys.argv[1], encoding="utf-8"))
    d = sys.argv[2]
    p = lambda name: os.path.join(d, name)
    entry = bytes.fromhex(case["entry_id"])
    res = case["resources"]
    say("Statement resources of one sebbi.pro entry: independent reader")
    say("entry_id " + case["entry_id"])
    say("")
    say("Inputs")
    say("  " + file_line(sys.argv[1]))
    for n in [case["fetched"], case["keys"]["body"], case["keys"]["headers"], case["prior"]]:
        say("  " + file_line(p(n)))
    for r in ("receipt", "statement", "transparent"):
        say("  " + file_line(p(res[r]["body"])))
        say("  " + file_line(p(res[r]["headers"])))
    say("  fetched (UTC): " + open(p(case["fetched"]), encoding="ascii").read().strip())
    say("")
    #
    say("1. HTTP responses")
    for r in ("receipt", "statement", "transparent"):
        st, ct = http_response(p(res[r]["headers"]))
        say("  GET %s: %s, content-type %s" % (res[r]["path"], st, ct or "(none)"))
        parts = st.split()
        check("%s: status 200" % res[r]["path"], len(parts) >= 2 and parts[1] == "200")
    st, ct = http_response(p(case["keys"]["headers"]))
    say("  GET %s: %s, content-type %s" % (case["keys"]["path"], st, ct or "(none)"))
    say("")
    #
    say("2. Service key (COSE_KeySet), against the key of 21 December")
    prior = json.load(open(p(case["prior"]), encoding="utf-8"))
    kid = pub = None
    try:
        keyset = cbor_all(open(p(case["keys"]["body"]), "rb").read())
        check("key set is an array of one map", isinstance(keyset, list) and len(keyset) == 1)
        k = keyset[0]
        check("key is OKP Ed25519 (kty 1, crv 6, alg -8)", k.get(1) == 1 and k.get(-1) == 6 and k.get(3) == -8)
        kid, pub = k.get(2), k.get(-2)
        say("  kid " + kid.hex())
        say("  x   " + pub.hex())
        check("same public key as in the anchored receipt of 20 December",
              pub.hex() == prior["receipt"]["service_key"]["public_key_hex"])
    except Exception as e:
        check("key set readable", False, repr(e))
    say("")
    #
    say("3. GET %s" % res["statement"]["path"])
    st_b = open(p(res["statement"]["body"]), "rb").read()
    prior_st = base64.b64decode(prior["statement_cose_base64"])
    st_spans = None
    try:
        th, ah, items = cose_spans(st_b)
        st_spans = (th, ah, items)
        check("COSE_Sign1: tag 18, array of four items, nothing after it", True,
              "%d bytes, tag head %s, array head %s" % (len(st_b), th.hex(), ah.hex()))
        us, ue = items[1]
        check("unprotected header is the empty map, encoded as the single byte a0 (RFC 9943, 6.3)",
              st_b[us:ue] == b"\xa0", st_b[us:ue].hex())
    except Exception as e:
        check("COSE_Sign1: tag 18, array of four items, nothing after it", False, repr(e))
    check("SHA-256 of the bytes equals the entry_id in the path", sha256(st_b) == entry, sha256(st_b).hex())
    check("same bytes as the statement in the anchored receipt of 20 December", st_b == prior_st,
          "%d and %d bytes" % (len(st_b), len(prior_st)))
    say("")
    #
    say("4. GET %s (the Receipt), checked against the entry_id" % res["receipt"]["path"])
    rc_b = open(p(res["receipt"]["body"]), "rb").read()
    got = None
    if kid is not None:
        try:
            got = verify_receipt(rc_b, kid, pub, entry, "receipt")
        except Exception as e:
            check("receipt readable", False, repr(e))
    if got:
        check("same mmr index and leaf as on 21 December",
              got[0] == prior["receipt"]["mmr_index"] and got[1].hex() == prior["receipt"]["leaf_hex"],
              "index %d, leaf %s" % (got[0], got[1].hex()))
    say("")
    #
    say("5. GET %s" % res["transparent"]["path"])
    tr_b = open(p(res["transparent"]["body"]), "rb").read()
    try:
        tth, tah, titems = cose_spans(tr_b)
        check("COSE_Sign1: tag 18, array of four items, nothing after it", True,
              "%d bytes, tag head %s, array head %s" % (len(tr_b), tth.hex(), tah.hex()))
        if st_spans:
            th, ah, items = st_spans
            same = [st_b[items[n][0]:items[n][1]] == tr_b[titems[n][0]:titems[n][1]] for n in (0, 2, 3)]
            check("protected header, payload and signature: same bytes as the statement", all(same),
                  "protected %s, payload %s, signature %s" % tuple("same" if x else "different" for x in same))
        us, ue = titems[1]
        entries = map_entry_spans(tr_b, us, ue)
        say("  unprotected header: %d bytes, keys %s" % (ue - us, [k for k, _, _ in entries]))
        check("unprotected header has label 394 (receipts)", any(k == 394 for k, _, _ in entries))
        others = [k for k, _, _ in entries if k != 394]
        say("  other labels in the unprotected header: %s" % (others or "none"))
        receipts = []
        for k, vs, ve in entries:
            if k != 394:
                continue
            mt, n, i = head(tr_b, vs)
            check("label 394 holds a non-empty array", mt == 4 and n > 0, "%d item(s)" % (n if mt == 4 else -1))
            for _ in range(n if mt == 4 else 0):
                imt, _, _ = head(tr_b, i)
                v, j = cbor(tr_b, i)
                if imt == 2:
                    receipts.append(("byte string holding a COSE_Sign1", v))
                else:
                    receipts.append(("COSE_Sign1 item, not wrapped", tr_b[i:j]))
                i = j
        spliced = tr_b[:us] + b"\xa0" + tr_b[ue:]
        check("with the unprotected header replaced by a0 and every other byte kept, the bytes equal the statement",
              spliced == st_b, "%d bytes" % len(spliced))
        check("so its as-registered digest (SHA-256 of that encoding) equals the entry_id", sha256(spliced) == entry,
              sha256(spliced).hex())
        for n, (form, rb) in enumerate(receipts):
            say("  receipt %d under label 394: %s, %d bytes, %s the receipt from GET %s"
                % (n + 1, form, len(rb), "same bytes as" if rb == rc_b else "not the same bytes as",
                   res["receipt"]["path"]))
            if kid is not None:
                verify_receipt(rb, kid, pub, entry, "receipt %d under label 394" % (n + 1))
        #
        say("")
        say("6. Controls on the comparison itself")
        flip = lambda b, j: b[:j] + bytes([b[j] ^ 1]) + b[j + 1:]
        bad = flip(tr_b, titems[0][1] - 1)
        bs = cose_spans(bad)[2][1]
        check("one bit changed in the protected header of the Transparent Statement: the comparison fails",
              bad[:bs[0]] + b"\xa0" + bad[bs[1]:] != st_b)
        if tth == b"\xd2":
            long_tag = b"\xd8\x12" + tr_b[1:]
            ls = cose_spans(long_tag)[2][1]
            check("tag 18 rewritten in the two-byte form d8 12: the comparison fails",
                  long_tag[:ls[0]] + b"\xa0" + long_tag[ls[1]:] != st_b)
    except Exception as e:
        check("Transparent Statement readable", False, repr(e))
    say("")
    #
    good = sum(1 for _, ok in RESULTS if ok)
    say("Summary: %d of %d checks pass" % (good, len(RESULTS)))
    for n, ok in RESULTS:
        if not ok:
            say("  failed: " + n)
    say("")
    say("Not checked: the Issuer's signature on the statement (no Issuer key is used here);")
    say("the bytes the Issuer submitted (only the service holds them); inclusion of the")
    say("peak in a later checkpoint or a Bitcoin anchor (see the run of 21 December).")
    text = "\n".join(OUT) + "\n"
    with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    sys.stdout.write(text)
    return 0 if good == len(RESULTS) else 1
#
if __name__ == "__main__":
    sys.exit(main())
