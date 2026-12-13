#!/usr/bin/env python3
"""Independent reader for the sebbi.pro anchor vectors v1.1.

Standard library only. Written from RFC 9162 (Merkle trees, inclusion and
consistency), RFC 8032 (Ed25519) and the OpenTimestamps proof format, not
from the checker shipped with the vectors. Usage:

    python3 -I read_anchor.py <anchor-vectors-v1.1.json> <output.txt> \
        [<raw header hex> <block hash> [<node tip height> [<block mediantime>]]]

The header, hash, tip and mediantime come from the operator's own node
(getblockheader <hash> false, getblockhash, getblockcount, getblockheader).

The output file is written by this script with LF line endings.
"""
import base64
import datetime as dt
import hashlib
import json
import os
import sys

OUT = []


def say(line=""):
    OUT.append(line)


RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    say(("PASS " if ok else "FAIL ") + name + ((" : " + detail) if detail else ""))


def sha256(b):
    return hashlib.sha256(b).digest()


# ---------------------------------------------------------------- RFC 9162

def leaf_hash(b):
    return sha256(b"\x00" + b)


def node_hash(l, r):
    return sha256(b"\x01" + l + r)


def largest_pow2_below(n):
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def mth(leaves):
    """MTH over already-hashed leaves (RFC 9162 2.1.1)."""
    if len(leaves) == 1:
        return leaves[0]
    k = largest_pow2_below(len(leaves))
    return node_hash(mth(leaves[:k]), mth(leaves[k:]))


def gen_path(m, leaves):
    """PATH(m, D[n]) (RFC 9162 2.1.3.1), over hashed leaves."""
    n = len(leaves)
    if n == 1:
        return []
    k = largest_pow2_below(n)
    if m < k:
        return gen_path(m, leaves[:k]) + [mth(leaves[k:])]
    return gen_path(m - k, leaves[k:]) + [mth(leaves[:k])]


def gen_subproof(m, leaves, b):
    """SUBPROOF(m, D[n], b) (RFC 9162 2.1.4.1)."""
    n = len(leaves)
    if m == n:
        return [] if b else [mth(leaves)]
    k = largest_pow2_below(n)
    if m <= k:
        return gen_subproof(m, leaves[:k], b) + [mth(leaves[k:])]
    return gen_subproof(m - k, leaves[k:], False) + [mth(leaves[:k])]


def verify_inclusion(index, size, lh, path, root):
    """RFC 9162 2.1.3.2."""
    if index >= size:
        return False
    fn, sn, r = index, size - 1, lh
    for p in path:
        if sn == 0:
            return False
        if fn % 2 == 1 or fn == sn:
            r = node_hash(p, r)
            if fn % 2 == 0:
                while fn % 2 == 0 and fn != 0:
                    fn >>= 1
                    sn >>= 1
        else:
            r = node_hash(r, p)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r == root


def verify_consistency(first, second, path, first_root, second_root):
    """RFC 9162 2.1.4.2."""
    if first > second:
        return False
    if first == second:
        return len(path) == 0 and first_root == second_root
    if first & (first - 1) == 0:
        path = [first_root] + list(path)
    if not path:
        return False
    fn, sn = first - 1, second - 1
    while fn % 2 == 1:
        fn >>= 1
        sn >>= 1
    fr = sr = path[0]
    for c in path[1:]:
        if sn == 0:
            return False
        if fn % 2 == 1 or fn == sn:
            fr = node_hash(c, fr)
            sr = node_hash(c, sr)
            if fn % 2 == 0:
                while fn % 2 == 0 and fn != 0:
                    fn >>= 1
                    sn >>= 1
        else:
            sr = node_hash(sr, c)
        fn >>= 1
        sn >>= 1
    return sn == 0 and fr == first_root and sr == second_root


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


def ed25519_public_from_seed(seed):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return p_encode(p_mul(a, G))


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


# ---------------------------------------------------------------- the run

def T(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


HEADER_HEX = NODE_HASH = None
NODE_TIP = NODE_MTP = None


def main():
    global HEADER_HEX, NODE_HASH, NODE_TIP, NODE_MTP
    src, dst = sys.argv[1], sys.argv[2]
    if len(sys.argv) >= 5:
        HEADER_HEX, NODE_HASH = sys.argv[3].strip(), sys.argv[4].strip()
    if len(sys.argv) >= 6:
        NODE_TIP = int(sys.argv[5])
    if len(sys.argv) >= 7:
        NODE_MTP = int(sys.argv[6])
    raw = open(src, "rb").read()
    v = json.loads(raw)
    say("Independent reading of sebbi.pro anchor vectors v1.1")
    say("input: %s, %d bytes, sha256 %s" % (os.path.basename(src), len(raw), hashlib.sha256(raw).hexdigest()))
    say("")

    conv = v["conventions"]
    pub = bytes.fromhex(conv["test_log_public_key_hex"])
    seed = bytes.fromhex(conv["test_log_private_seed_hex"])
    say("== Test key")
    check("public key derives from the published seed (RFC 8032 5.1.5)", ed25519_public_from_seed(seed) == pub)
    say("")

    cps = v["checkpoints"]
    A = [leaf_hash(e.encode("utf-8")) for e in v["entries"]["branch_A"]]
    B = [leaf_hash(e.encode("utf-8")) for e in v["entries"]["branch_B"]]
    want_root = {"cpA3": mth(A[:3]), "cpA4": mth(A), "cpB4": mth(B), "cpLate": mth(A)}

    say("== Checkpoints")
    for k, c in cps.items():
        sb = base64.b64decode(c["signed_bytes_b64"])
        sig = base64.b64decode(c["signature_b64"])
        check(k + " Ed25519 signature over signed bytes", ed25519_verify(pub, sb, sig))
        canon = json.dumps(c["checkpoint"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        check(k + " signed bytes are the sorted-key no-whitespace JSON of the checkpoint", sb == canon)
        check(k + " checkpoint_digest is SHA-256 of signed bytes", sha256(sb).hex() == c["checkpoint_digest"])
        check(k + " root_hash recomputed from the entries", bytes.fromhex(c["checkpoint"]["root_hash"]) == want_root[k])
    say("")

    say("== Proofs regenerated from the entries (RFC 9162 2.1.3.1 and 2.1.4.1)")
    cases = {c["id"]: c for c in v["cases"]}
    c1 = [bytes.fromhex(h) for h in cases["AV-1"]["inputs"]["consistency_proof"]]
    check("AV-1 consistency proof 3->4 equals SUBPROOF over branch A", c1 == gen_subproof(3, A, True))
    pa = [bytes.fromhex(h) for h in cases["AV-2"]["inputs"]["consistency_proofs_from_cpA3"]["cpA4"]]
    pb = [bytes.fromhex(h) for h in cases["AV-2"]["inputs"]["consistency_proofs_from_cpA3"]["cpB4"]]
    check("AV-2 consistency proof cpA3->cpA4 equals SUBPROOF over branch A", pa == gen_subproof(3, A, True))
    check("AV-2 consistency proof cpA3->cpB4 equals SUBPROOF over branch B", pb == gen_subproof(3, B, True))
    ia = [bytes.fromhex(h) for h in cases["AV-2"]["inputs"]["inclusion_of_entry_3"]["cpA4"]]
    ib = [bytes.fromhex(h) for h in cases["AV-2"]["inputs"]["inclusion_of_entry_3"]["cpB4"]]
    check("AV-2 inclusion path of entry 3 in cpA4 equals PATH over branch A", ia == gen_path(3, A))
    check("AV-2 inclusion path of entry 3 in cpB4 equals PATH over branch B", ib == gen_path(3, B))
    check("entry 3 of branch A verifies in cpA4", verify_inclusion(3, 4, A[3], ia, want_root["cpA4"]))
    check("entry 3 of branch B verifies in cpB4", verify_inclusion(3, 4, B[3], ib, want_root["cpB4"]))
    check("entry 3 of branch B does not verify in cpA4", not verify_inclusion(3, 4, B[3], ib, want_root["cpA4"]))
    say("")

    say("== Anchor batch (RFC 6962 audit paths)")
    batch = v["anchor_batch"]
    broot = bytes.fromhex(batch["batch_root"])
    anchored_leaf = {}
    for k, c in cps.items():
        p = c["anchor"]["proof_by_value"]
        leaf = p["leaf"]
        check(k + " leaf is 'sebbi-notary/1|' + checkpoint_digest", leaf == "sebbi-notary/1|" + c["checkpoint_digest"])
        lh = leaf_hash(leaf.encode("utf-8"))
        anchored_leaf[k] = (p["leaf_index"], lh)
        path = [bytes.fromhex(h) for h in p["audit_path"]]
        check(k + " audit path to batch root (index %d of %d)" % (p["leaf_index"], batch["tree_size"]),
              verify_inclusion(p["leaf_index"], batch["tree_size"], lh, path, broot))
        check(k + " batch_root field equals the batch root", p["batch_root"] == batch["batch_root"])
        check(k + " proof_bytes_b64 is the batch OTS proof, byte for byte", c["anchor"]["proof_bytes_b64"] == batch["ots_proof_b64"])
    by_index = {i: lh for i, lh in anchored_leaf.values()}
    if all(i in by_index for i in range(4)):
        n01 = node_hash(by_index[0], by_index[1])
        n23 = node_hash(by_index[2], by_index[3])
        check("audit paths agree with each other (leaves 0-3 rebuild the shared nodes)",
              cps["cpA3"]["anchor"]["proof_by_value"]["audit_path"][1] == n23.hex()
              and cps["cpB4"]["anchor"]["proof_by_value"]["audit_path"][1] == n01.hex()
              and cps["cpA3"]["anchor"]["proof_by_value"]["audit_path"][0] == by_index[1].hex()
              and cps["cpB4"]["anchor"]["proof_by_value"]["audit_path"][0] == by_index[3].hex())
    say("note: batch leaves 4 and 5 are not in the file; only the subtree hash for them is.")
    say("")

    say("== OpenTimestamps proof of the batch root")
    blob = base64.b64decode(batch["ots_proof_b64"])
    say("proof: %d bytes, sha256 %s" % (len(blob), hashlib.sha256(blob).hexdigest()))
    digest, atts = ots_read(blob)
    check("proof stamps the batch root", digest == broot)
    btc = [a for a in atts if a[0] == "bitcoin"]
    pend = [a for a in atts if a[0] == "pending"]
    other = [a for a in atts if a[0] not in ("bitcoin", "pending")]
    say("attestations: %d bitcoin, %d pending, %d other" % (len(btc), len(pend), len(other)))
    for kind, val, msg, ops, txs in atts:
        if kind == "bitcoin":
            say("  bitcoin height %d after %d ops, merkle root (display order) %s" % (val, ops, msg[::-1].hex()))
            for t in txs:
                say("    through transaction %s" % t)
        else:
            say("  %s %s after %d ops" % (kind, val, ops))
    heights = sorted({a[1] for a in btc})
    roots = sorted({a[2][::-1].hex() for a in btc})
    check("every Bitcoin attestation is at height %d" % batch["bitcoin"]["height"], heights == [batch["bitcoin"]["height"]])
    check("every Bitcoin attestation replays to the same 32-byte merkle root", len(roots) == 1 and all(len(a[2]) == 32 for a in btc))
    check("that root equals merkle_root_the_ots_proof_replays_to", roots == [batch["bitcoin"]["merkle_root_the_ots_proof_replays_to"]])
    check("proof has no attestation of an unknown kind", not other)
    say("")

    say("== Block header from the operator's own node")
    bt_json = T(batch["bitcoin"]["block_time_utc"])
    node_time = None
    if HEADER_HEX:
        hdr = bytes.fromhex(HEADER_HEX)
        check("header is 80 bytes", len(hdr) == 80)
        bhash = hashlib.sha256(hashlib.sha256(hdr).digest()).digest()[::-1].hex()
        say("  header hashes to   %s" % bhash)
        check("header hash equals the hash the node gave for height %d" % batch["bitcoin"]["height"], bhash == NODE_HASH)
        check("header hash equals block_hash in the file", bhash == batch["bitcoin"]["block_hash"])
        bits = int.from_bytes(hdr[72:76], "little")
        target = (bits & 0xffffff) << (8 * ((bits >> 24) - 3))
        check("header hash meets the target in its own bits field (0x%08x)" % bits, int(bhash, 16) <= target)
        mroot = hdr[36:68][::-1].hex()
        say("  header merkle root %s" % mroot)
        check("header merkle root equals the root every Bitcoin attestation replays to", [mroot] == roots)
        node_time = int.from_bytes(hdr[68:72], "little")
        say("  header time        %d = %s" % (node_time, dt.datetime.fromtimestamp(node_time, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
        check("header time equals block_time_utc in the file", node_time == int(bt_json.timestamp()))
        if NODE_TIP is not None:
            say("  node tip %d, so %d confirmations" % (NODE_TIP, NODE_TIP - batch["bitcoin"]["height"] + 1))
        if NODE_MTP is not None:
            say("  node mediantime    %d = %s (header time minus %d s)" % (NODE_MTP, dt.datetime.fromtimestamp(NODE_MTP, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), node_time - NODE_MTP))
    else:
        say("NOT COMPARED: no header supplied. The file states:")
        say("  block 980018 hash        %s" % batch["bitcoin"]["block_hash"])
        say("  block 980018 merkle root %s (display order)" % batch["bitcoin"]["merkle_root_the_ots_proof_replays_to"])
        say("  block 980018 time        %s" % batch["bitcoin"]["block_time_utc"])
    say("  The proof fixes the height and the merkle root, not a time. AV-3, AV-4 and AV-7")
    say("  use the block time, which is a second fact from outside the file.")
    bt = bt_json
    say("")

    say("== Cases, decided from the rules stated in the file")
    anchor_time = {k: T(c["anchor"]["anchor_time_utc"]) for k, c in cps.items()}
    check("every anchor_time_utc equals the block time", all(t == bt for t in anchor_time.values()))
    got = {}
    sig_ok = {k: ed25519_verify(pub, base64.b64decode(c["signed_bytes_b64"]), base64.b64decode(c["signature_b64"])) for k, c in cps.items()}
    root = {k: bytes.fromhex(c["checkpoint"]["root_hash"]) for k, c in cps.items()}
    size = {k: c["checkpoint"]["tree_size"] for k, c in cps.items()}
    anchored = bool(btc) and roots == [batch["bitcoin"]["merkle_root_the_ots_proof_replays_to"]]

    i1 = cases["AV-1"]["inputs"]
    got["AV-1"] = "CONSISTENT" if (sig_ok[i1["older"]] and sig_ok[i1["newer"]] and verify_consistency(
        size[i1["older"]], size[i1["newer"]], c1, root[i1["older"]], root[i1["newer"]])) else "INCONSISTENT"

    fork = (sig_ok["cpA4"] and sig_ok["cpB4"]
            and cps["cpA4"]["checkpoint"]["origin"] == cps["cpB4"]["checkpoint"]["origin"]
            and size["cpA4"] == size["cpB4"] and root["cpA4"] != root["cpB4"]
            and verify_consistency(3, 4, pa, root["cpA3"], root["cpA4"])
            and verify_consistency(3, 4, pb, root["cpA3"], root["cpB4"])
            and anchored)
    got["AV-2"] = "FORK_DETECTED" if fork else "NO_FORK"

    def timing(k):
        c = cps[k]["checkpoint"]
        d = int((anchor_time[k] - T(c["claimed_time"])).total_seconds())
        return ("ANCHORED_ON_TIME" if d <= c["max_anchor_delay_s"] else "LATE_ANCHOR"), d, c["max_anchor_delay_s"]

    got["AV-3"], d3, m3 = timing(cases["AV-3"]["inputs"]["checkpoint"])
    got["AV-4"], d4, m4 = timing(cases["AV-4"]["inputs"]["checkpoint"])

    def anchor_status(case):
        inp = case["inputs"]
        emb = inp.get("embedded_anchor_proof")
        if emb:
            k, field = emb.split(".", 1)
            ok = cps[k]["anchor"]["proof_bytes_b64"] == batch["ots_proof_b64"] and anchored
            return "ANCHORED" if ok else "ANCHOR_UNVERIFIABLE"
        uris = inp.get("external_anchor_proofs") or []
        dead = all(u.split("/")[2].endswith(".invalid") for u in uris)
        return "ANCHOR_UNVERIFIABLE" if dead else "NOT_DECIDED_WITHOUT_FETCH"

    got["AV-5"] = anchor_status(cases["AV-5"])
    got["AV-6"] = anchor_status(cases["AV-6"])

    i7 = cases["AV-7"]["inputs"]
    k7 = i7["checkpoint"]
    t1 = T(i7["evaluate_at"]["t1"].split(" ")[0])
    c7 = cps[k7]["checkpoint"]
    deadline = T(c7["claimed_time"]) + dt.timedelta(seconds=c7["max_anchor_delay_s"])
    got["AV-7"] = {
        "t1": "NOT_YET_ANCHORED" if anchor_time[k7] > t1 and t1 < deadline else "ANCHORED",
        "t2": "REJECTED",
    }
    say("AV-7 deadline for %s (claimed_time + max_anchor_delay_s): %s" % (k7, deadline.strftime("%Y-%m-%dT%H:%M:%SZ")))
    say("AV-7 t2 is a stated hypothetical (no anchor presented after the deadline); the verdict follows")
    say("     the rule in the case text, it is not derived from the proof.")

    for cid in ["AV-1", "AV-2", "AV-3", "AV-4", "AV-5", "AV-6", "AV-7"]:
        exp = cases[cid]["expected"]
        if isinstance(exp, dict):
            exp_n = {k: s.split(" ")[0] for k, s in exp.items()}
            ok = got[cid] == exp_n
        else:
            ok = got[cid] == exp
        check("%s %s" % (cid, cases[cid]["title"]), ok, "got %s, expected %s" % (got[cid], exp))
    say("")
    say("== Arithmetic")
    say("AV-4 delay: %d s against max %d s (%s)" % (d4, m4, "within" if d4 <= m4 else "over"))
    say("AV-3 delay: %d s = %d d %d s against max %d s (%s)" % (d3, d3 // 86400, d3 % 86400, m3, "within" if d3 <= m3 else "over"))
    if NODE_MTP is not None:
        c4 = T(cps[cases["AV-4"]["inputs"]["checkpoint"]]["checkpoint"]["claimed_time"])
        say("AV-4 delay measured to the block's mediantime instead: %d s" % (NODE_MTP - int(c4.timestamp())))
    say("")
    passed = sum(1 for _, ok in RESULTS if ok)
    say("RESULT: %d of %d checks pass" % (passed, len(RESULTS)))
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
