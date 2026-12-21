#!/usr/bin/env python3
"""Independent reader for the "as of T" exercise on one sebbi.pro entry.

Standard library only. Written from the COSE receipts MMR profile
(draft-ietf-scitt-receipts-mmr-profile, main 4bfcd01), RFC 9052 (COSE_Sign1),
RFC 9162 (inclusion proofs), RFC 8032 (Ed25519), the OpenTimestamps proof
format, the Bitcoin block header format and the audit hash rule stated in
the service's anchored receipt. It does not use any code published by the
service or by other readers.

Usage:
    python3 -I read_as_of_t.py <case.json> <data dir> <report.txt> <answers.json>

<data dir> holds the files fetched from the service (receipt.bin,
scitt-keys.json, anchored-receipt.json, ots-<ts>.bin, walk-<n>.json, the
service's answers) and node-headers.txt, written from the operator's own
Bitcoin node:
    <height> <block hash> <raw 80-byte header hex>

Both outputs are written by this script with LF line endings.
"""
import base64
import datetime as dt
import hashlib
import json
import os
import sys

OUT = []
RESULTS = []


def say(line=""):
    OUT.append(line)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    say(("PASS " if ok else "FAIL ") + name + ((" : " + detail) if detail else ""))


def sha256(b):
    return hashlib.sha256(b).digest()


# ---------------------------------------------------------------- RFC 8032

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = (-121665 * pow(121666, P - 2, P)) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)


def p_add(a, b):
    X1, Y1, Z1, T1 = a
    X2, Y2, Z2, T2 = b
    A = (Y1 - X1) * (Y2 - X2) % P
    B = (Y1 + X1) * (Y2 + X2) % P
    C = T1 * 2 * D * T2 % P
    Dd = Z1 * 2 * Z2 % P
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
    X1, Y1, Z1, _ = a
    X2, Y2, Z2, _ = b
    return (X1 * Z2 - X2 * Z1) % P == 0 and (Y1 * Z2 - Y2 * Z1) % P == 0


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


def p_encode(pt):
    X, Y, Z, _ = pt
    zi = pow(Z, P - 2, P)
    x, y = X * zi % P, Y * zi % P
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


GY = 4 * pow(5, P - 2, P) % P
G = (recover_x(GY, 0), GY, 1, recover_x(GY, 0) * GY % P)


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


# ---------------------------------------------------------- OpenTimestamps

MAGIC = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
TAG_BITCOIN = bytes.fromhex("0588960d73d71901")
TAG_PENDING = bytes.fromhex("83dfe30d2ef90c8e")
UNARY = {
    0x08: ("sha256", lambda m: hashlib.sha256(m).digest()),
    0x02: ("sha1", lambda m: hashlib.sha1(m).digest()),
    0x03: ("ripemd160", lambda m: hashlib.new("ripemd160", m).digest()),
    0xf2: ("reverse", lambda m: m[::-1]),
    0xf3: ("hexlify", lambda m: m.hex().encode()),
}


class Reader:
    def __init__(self, b):
        self.b, self.i = b, 0

    def byte(self):
        if self.i >= len(self.b):
            raise ValueError("unexpected end of proof")
        self.i += 1
        return self.b[self.i - 1]

    def take(self, n):
        v = self.b[self.i:self.i + n]
        if len(v) != n:
            raise ValueError("unexpected end of proof")
        self.i += n
        return v

    def varuint(self):
        v = shift = 0
        while True:
            c = self.byte()
            v |= (c & 0x7f) << shift
            shift += 7
            if not c & 0x80:
                return v

    def varbytes(self):
        return self.take(self.varuint())


def ots_timestamp(rd, msg, out, ops, txs=(), pend=0):
    """Parse one timestamp node, following the library's fork rule:
    0xff marks every branch but the last. A sha256 applied to a message
    longer than 64 bytes followed by a second sha256 is a transaction id;
    those are collected per path (pend: 0 none, 1 after first hash)."""
    def item(tag):
        if tag == 0x00:
            atag = rd.take(8)
            payload = rd.varbytes()
            if atag == TAG_BITCOIN:
                out.append(("bitcoin", Reader(payload).varuint(), msg, ops, txs))
            elif atag == TAG_PENDING:
                out.append(("pending", Reader(payload).varbytes().decode("ascii", "replace"), msg, ops, txs))
            else:
                out.append(("unknown:" + atag.hex(), None, msg, ops, txs))
            return
        if tag in (0xf0, 0xf1):
            arg = rd.varbytes()
            new = msg + arg if tag == 0xf0 else arg + msg
            ots_timestamp(rd, new, out, ops + 1, txs, 0)
            return
        if tag in UNARY:
            new = UNARY[tag][1](msg)
            ntx, npend = txs, 0
            if tag == 0x08 and len(msg) > 64:
                npend = 1
            elif tag == 0x08 and pend == 1:
                ntx = txs + (new[::-1].hex(),)
            ots_timestamp(rd, new, out, ops + 1, ntx, npend)
            return
        raise ValueError("unknown OTS op 0x%02x" % tag)

    tag = rd.byte()
    while tag == 0xff:
        item(rd.byte())
        tag = rd.byte()
    item(tag)


def ots_read(blob):
    rd = Reader(blob)
    if rd.take(len(MAGIC)) != MAGIC:
        raise ValueError("bad magic")
    if rd.varuint() != 1:
        raise ValueError("unknown version")
    if rd.byte() != 0x08:
        raise ValueError("file hash is not sha256")
    digest = rd.take(32)
    out = []
    ots_timestamp(rd, digest, out, 0)
    if rd.i != len(blob):
        raise ValueError("trailing bytes after proof: %d" % (len(blob) - rd.i))
    return digest, out


# ------------------------------------------------------------------- CBOR

def cbor(b, i=0):
    """Minimal CBOR decoder: definite lengths only, which is all COSE uses."""
    ib = b[i]
    mt, ai = ib >> 5, ib & 31
    i += 1
    if ai < 24:
        v = ai
    elif ai in (24, 25, 26, 27):
        n = 1 << (ai - 24)
        v = int.from_bytes(b[i:i + n], "big")
        i += n
    else:
        raise ValueError("indefinite or reserved length at %d" % (i - 1))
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


def cbor_all(b):
    v, i = cbor(b)
    if i != len(b):
        raise ValueError("trailing bytes after CBOR item")
    return v


def enc_bstr(x):
    n = len(x)
    if n < 24:
        return bytes([0x40 | n]) + x
    if n < 256:
        return b"\x58" + bytes([n]) + x
    return b"\x59" + n.to_bytes(2, "big") + x


# ------------------------------------------------------------------- MMR

def all_ones(x):
    return x != 0 and (x & (x + 1)) == 0


def index_height(i):
    pos = i + 1
    while not all_ones(pos):
        pos = pos - (1 << (pos.bit_length() - 1)) + 1
    return pos.bit_length() - 1


def hash_pospair64(pos, a, b):
    return sha256(pos.to_bytes(8, "big") + a + b)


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


def leaf_value(i, ts_leaf_data, entry_digest):
    return sha256(b"\x00" + (i + 1).to_bytes(8, "big") + sha256(ts_leaf_data) + entry_digest)


def sig_structure(protected, payload):
    return b"\x84" + b"\x6aSignature1" + enc_bstr(protected) + b"\x40" + enc_bstr(payload)


# --------------------------------------------------------------- bitcoin

def header_fields(raw):
    bits = int.from_bytes(raw[72:76], "little")
    target = (bits & 0xffffff) << (8 * ((bits >> 24) - 3))
    return {
        "hash": sha256(sha256(raw))[::-1].hex(),
        "merkle_root": raw[36:68][::-1].hex(),
        "time": int.from_bytes(raw[68:72], "little"),
        "target": target,
    }


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp())


def file_line(path):
    b = open(path, "rb").read()
    return "%s %d bytes sha256 %s" % (os.path.basename(path), len(b), hashlib.sha256(b).hexdigest())


def rfc9162_inclusion(index, size, leaf_hash, path):
    """RFC 9162 2.1.3.2: the root the path leads to, or None."""
    if index >= size:
        return None
    fn, sn, r = index, size - 1, leaf_hash
    for p in path:
        if sn == 0:
            return None
        if fn & 1 or fn == sn:
            r = sha256(b"\x01" + p + r)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            r = sha256(b"\x01" + r + p)
        fn >>= 1
        sn >>= 1
    return r if sn == 0 else None


# ------------------------------------------------------------------- run

def verify_receipt(raw, kid, pub, entry, label):
    """Checks one MMR receipt; returns (mmr index, leaf, peak index) or None."""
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
    check(label + ": one bit changed in the entry_id, a path hash, the protected header or the signature fails",
          not ed25519_verify(pub, sig_structure(prot_b, included_root(idx, leaf_value(idx, ts, flip(entry, 0)), path)[0]), sig)
          and not ed25519_verify(pub, sig_structure(prot_b, included_root(idx, leaf, [flip(path[0], 0)] + path[1:])[0]), sig)
          and not ed25519_verify(pub, sig_structure(flip(prot_b, len(prot_b) - 1), peak), sig)
          and not ed25519_verify(pub, sig_structure(prot_b, peak), flip(sig, 5)))
    return idx, leaf, peak_i


def ots_anchor(label, proof, expect_digest, heads):
    """Parses an OTS proof; returns (block, header time) of the earliest verified attestation."""
    digest, out = ots_read(proof)
    check(label + ": stamped digest is the expected value", digest == expect_digest)
    best = None
    for kind, v, msg, ops, txs in out:
        if kind != "bitcoin":
            continue
        if v in heads:
            ok = msg[::-1].hex() == heads[v]["merkle_root"]
            check("%s: path of %d ops reaches the merkle root of block %d" % (label, ops, v), ok)
            if ok and (best is None or heads[v]["time"] < best[1]):
                best = (v, heads[v]["time"])
        else:
            say("  NOTE %s: attestation to block %d not checked (header not supplied)" % (label, v))
    pend = sorted({v for kind, v, *_ in out if kind == "pending"})
    if pend:
        say("  %s: pending calendars, not used: %s" % (label, ", ".join(pend)))
    return best


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        return 2
    case = json.load(open(sys.argv[1], encoding="utf-8"))
    d = sys.argv[2]
    p = lambda name: os.path.join(d, name)
    tol = case["tolerance_s"]
    entry = bytes.fromhex(case["entry_id"])

    say("As-of-T independent reader, one sebbi.pro entry")
    say("entry_id " + case["entry_id"])
    say("")
    say("Inputs")
    say("  " + file_line(sys.argv[1]))
    names = [case["receipt"], case["keys"], case["anchored_receipt"], case["node_headers"]]
    names += [a["ots"] for a in case["head_anchors"]] + case["service_answers"]
    walks = sorted({case["registration_block"]} | {a["head_block"] for a in case["head_anchors"]})
    names += ["walk-%d.json" % n for n in walks if os.path.exists(p("walk-%d.json" % n))]
    for n in names:
        say("  " + file_line(p(n)))
    say("")

    # 1. key
    say("1. Service key (COSE_KeySet)")
    keyset = cbor_all(open(p(case["keys"]), "rb").read())
    check("key set is an array of one map", isinstance(keyset, list) and len(keyset) == 1)
    k = keyset[0]
    check("key is OKP Ed25519 (kty 1, crv 6, alg -8)", k.get(1) == 1 and k.get(-1) == 6 and k.get(3) == -8)
    kid, pub = k.get(2), k.get(-2)
    say("  kid " + kid.hex())
    say("  x   " + pub.hex())
    say("")

    # 2. Bitcoin headers
    say("2. Bitcoin headers from the operator's own node")
    heads = {}
    for line in open(p(case["node_headers"]), encoding="ascii"):
        if not line.strip():
            continue
        h, bh, hx = line.split()
        rawh = bytes.fromhex(hx)
        f = header_fields(rawh)
        ok = len(rawh) == 80 and f["hash"] == bh and int(bh, 16) <= f["target"]
        check("block %s: 80 bytes, hash recomputed, proof of work" % h, ok)
        say("  %s time %d (%s) merkle root %s" % (h, f["time"], iso(f["time"]), f["merkle_root"]))
        if ok:
            heads[int(h)] = f
    say("")

    # 3. the statement and the two receipts
    say("3. Statement and receipts (MMR profile, Leaf Values)")
    ar = json.load(open(p(case["anchored_receipt"]), encoding="utf-8"))
    check("anchored receipt is for this entry", ar.get("entry_id") == case["entry_id"])
    say("  anchored receipt: format %s, issued %s" % (ar.get("format"), ar.get("issued")))
    st = base64.b64decode(ar["statement_cose_base64"])
    stv = cbor_all(st)
    check("statement: COSE_Sign1 (tag 18), empty unprotected header, SHA-256 equals the entry_id",
          isinstance(stv, tuple) and stv[1] == 18 and stv[2][1] == {} and sha256(st) == entry,
          "%d bytes" % len(st))
    now = verify_receipt(open(p(case["receipt"]), "rb").read(), kid, pub, entry, "receipt served on 21 Dec")
    then = verify_receipt(base64.b64decode(ar["receipt"]["cose_base64"]), kid, pub, entry, "receipt in the anchored receipt")
    if now and then:
        check("both receipts are for the same mmr index and leaf", now[0] == then[0] and now[1] == then[1])
        say("  leaf %s" % now[1].hex())
    say("")

    # 4. entry -> chain block -> anchored tree -> Bitcoin
    say("4. From the entry to Bitcoin (anchored receipt)")
    cb = ar["chain_block"]
    res = cb["result"]
    check("chain block %d names the entry, mmr index and leaf" % cb["block"],
          cb["block"] == case["registration_block"] and res.get("entry_id") == case["entry_id"]
          and now is not None and res.get("mmr_index") == now[0] and res.get("leaf_sha256") == now[1].hex())
    body = {k2: cb[k2] for k2 in ("prev_hash", "ts", "event", "result")}
    rec = hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
    check("audit hash recomputes (SHA-256 of the sorted-key JSON of prev_hash, ts, event, result)",
          rec == cb["audit_hash"], cb["audit_hash"])
    w = json.load(open(p("walk-%d.json" % cb["block"]), encoding="utf-8"))["block"]
    check("the walk endpoint gives the same audit hash, previous hash and time for block %d" % cb["block"],
          w["audit_hash"] == cb["audit_hash"] and w["prev_hash"] == cb["prev_hash"] and w["ts"] == cb["ts"])
    say("  walk endpoint payload for block %d: %s (%s); the anchored receipt carries it"
        % (cb["block"], w.get("payload"), w.get("withheld_reason")))
    reg_t = int(cb["ts"])
    say("  registration by the service clock: %s (shown, not used as a basis)" % iso(reg_t))
    fp = ar["forever_proof"]
    m = fp["merkle"]
    check("forever proof leaf is the block's audit hash", fp["leaf"] == cb["audit_hash"])
    root = rfc9162_inclusion(m["index"], m["tree_size"], sha256(b"\x00" + fp["leaf"].encode("ascii")),
                             [bytes.fromhex(x) for x in m["path"]])
    check("RFC 9162 inclusion: leaf 0x00 || audit hash as hex text, index %d, size %d, reaches the root"
          % (m["index"], m["tree_size"]), root is not None and root.hex() == m["root"], m["root"])
    say("  index and tree size are not covered by the root (as the file itself says)")
    entry_anchor = ots_anchor("anchored receipt OTS", base64.b64decode(fp["bitcoin"]["proof_ots_base64"]),
                              bytes.fromhex(m["root"]), heads)
    if entry_anchor:
        say("  entry anchored by Bitcoin block %d, header time %s" % (entry_anchor[0], iso(entry_anchor[1])))
    say("")

    # 5. chain head anchors fetched separately
    say("5. Chain head anchors fetched from the OTS endpoint")
    for a in case["head_anchors"]:
        j = json.load(open(p(a["ots"]), encoding="utf-8"))
        proof = base64.b64decode(j["ots_base64"])
        check("%s: proof bytes match the declared sha256 and size" % a["ots"],
              hashlib.sha256(proof).hexdigest() == j["proof_sha256"] and len(proof) == j["proof_bytes"])
        wf = p("walk-%d.json" % a["head_block"])
        if os.path.exists(wf):
            hw = json.load(open(wf, encoding="utf-8"))["block"]
            check("%s: tip is the audit hash of chain block %d" % (a["ots"], a["head_block"]),
                  hw["audit_hash"] == j["tip"] and hw["block_index"] == a["head_block"])
        b = ots_anchor(a["ots"], proof, bytes.fromhex(j["tip"]), heads)
        if b:
            say("  chain head %d anchored by Bitcoin block %d, header time %s" % (a["head_block"], b[0], iso(b[1])))
    say("  These anchor the chain head, not the entry; they do not decide any verdict.")
    say("")

    # 6. verdicts
    say("6. Verdicts by the rule (tolerance %d s)" % tol)
    say("  held_at_T if T - B >= %d; undecidable if |T - B| < %d; otherwise not_established, held by B." % (tol, tol))
    link_ok = all(ok for _, ok in RESULTS)
    answers = []
    for T in case["T"]:
        t = parse_iso(T)
        if not (entry_anchor and link_ok):
            v, dlt = "not_evaluable", None
            basis = "a check above failed"
        else:
            dlt = t - entry_anchor[1]
            if dlt >= tol:
                v = "held_at_T"
            elif dlt > -tol:
                v = "undecidable"
            else:
                v = "not_established"
            basis = "Bitcoin block %d header time %s; T - B = %+d s" % (entry_anchor[0], iso(entry_anchor[1]), dlt)
            if v == "not_established":
                basis += "; held by %s" % iso(entry_anchor[1])
        say("  %s  %s  (%s)" % (T, v, basis))
        answers.append({"T": T, "verdict": v, "t_minus_header_s": dlt,
                        "anchor_block": entry_anchor[0] if entry_anchor else None,
                        "registration_service_clock": iso(reg_t)})
    say("")

    say("7. Comparison with the service's answers")
    sv = {x["T"]: x["verdict"] for x in ar["answers"]}
    for a in answers:
        check("%s: same verdict as the anchored receipt (%s)" % (a["T"], sv.get(a["T"])), sv.get(a["T"]) == a["verdict"])
    for fn in case["service_answers"]:
        older = {x["T"]: x["verdict"] for x in json.load(open(p(fn), encoding="utf-8"))["answers"]}
        for a in answers:
            same = older.get(a["T"]) == a["verdict"]
            say("  %s %s: %s %s" % (fn, a["T"], older.get(a["T"]), "same" if same else "differs (registration-clock label, replaced in the anchored receipt)"))
    say("")
    n_fail = sum(1 for _, ok in RESULTS if not ok)
    say("Summary: %d checks, %d failed." % (len(RESULTS), n_fail))

    with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(OUT) + "\n")
    with open(sys.argv[4], "w", encoding="utf-8", newline="\n") as f:
        json.dump({"entry_id": case["entry_id"], "service": case["service"], "tolerance_s": tol,
                   "answers": answers}, f, indent=1)
        f.write("\n")
    print("\n".join(OUT))
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
