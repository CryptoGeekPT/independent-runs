"""Independent reading of anchor-proofs.json from the joint test set
(draft-dobson-ai-decision-receipt / draft-yetis-scitt-figure-receipts).

Standard library only. Written separately from the set's verify_anchor.py,
which was read for the file format and not executed.

For each of the three entries it:
  1. recomputes the RFC 6962 Merkle root from the leaf, index, tree size
     and audit path, under two leaf rules (32 raw bytes; 64 ASCII hex
     characters), and compares with the stated batch root;
  2. parses the OpenTimestamps proof in full (every branch), checks that
     it starts from the batch root, and follows each branch to its
     attestation;
  3. for each Bitcoin attestation, reports the height, the transaction id
     the proof passes through, and the Merkle root it ends in.

With a block header from the reader's own node (80 bytes, hex) it also
checks the header's proof of work, derives the block hash from the header,
and compares the header's Merkle root with the one the proof ends in.

Usage:
  python3 -I read_anchor.py anchor-proofs.json
  python3 -I read_anchor.py anchor-proofs.json <header_hex> <block_hash>

  <block_hash>  output of: getblockhash 977578          (own node)
  <header_hex>  output of: getblockheader <block_hash> false
"""
import base64
import hashlib
import json
import sys

SET_BLOCK_HASH = "00000000000000000002161fef6cdc6ef8690f97cce0dd033df0235bd06f3c75"
SET_MERKLE_ROOT = "c0543bb2d9e507ffefa5c9ad28dc5d329829d3d3310918cc0150e681e5a66360"
SET_HEIGHT = 977578

RESULTS = []


def check(ok, name, detail=""):
    RESULTS.append(bool(ok))
    print("%s  %s%s" % ("OK  " if ok else "FAIL", name, ("  " + detail) if detail else ""))


def sha256(b):
    return hashlib.sha256(b).digest()


# ------------------------------------------------ RFC 6962 inclusion
def split_point(n):
    """Largest power of two strictly less than n (RFC 6962, 2.1)."""
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def root_from_path(index, size, leaf_hash, path):
    """Root implied by an audit path, by the recursive definition of PATH."""
    if size == 1:
        if path:
            raise ValueError("audit path too long")
        return leaf_hash
    if not path:
        raise ValueError("audit path too short")
    k = split_point(size)
    sibling = path[-1]
    if index < k:
        return sha256(b"\x01" + root_from_path(index, k, leaf_hash, path[:-1]) + sibling)
    return sha256(b"\x01" + sibling + root_from_path(index - k, size - k, leaf_hash, path[:-1]))


def inclusion(leaf_input, index, size, path_hex, root_hex):
    try:
        r = root_from_path(index, size, sha256(b"\x00" + leaf_input),
                           [bytes.fromhex(p) for p in path_hex])
    except ValueError:
        return False
    return r.hex() == root_hex


# ------------------------------------------------ OpenTimestamps
MAGIC = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
ATT_BITCOIN = bytes.fromhex("0588960d73d71901")
ATT_PENDING = bytes.fromhex("83dfe30d2ef90c8e")


class Reader:
    def __init__(self, b):
        self.b, self.i = b, 0

    def byte(self):
        v = self.b[self.i]
        self.i += 1
        return v

    def take(self, n):
        if self.i + n > len(self.b):
            raise ValueError("truncated")
        v = self.b[self.i:self.i + n]
        self.i += n
        return v

    def varuint(self):
        v, shift = 0, 0
        while True:
            c = self.byte()
            v |= (c & 0x7F) << shift
            if not c & 0x80:
                return v
            shift += 7

    def varbytes(self):
        return self.take(self.varuint())


def apply_op(tag, r, msg):
    """Returns (name, argument, result)."""
    if tag == 0x08:
        return "sha256", b"", sha256(msg)
    if tag == 0x02:
        return "sha1", b"", hashlib.sha1(msg).digest()
    if tag == 0x03:
        return "ripemd160", b"", hashlib.new("ripemd160", msg).digest()
    if tag == 0xF0:
        a = r.varbytes()
        return "append", a, msg + a
    if tag == 0xF1:
        a = r.varbytes()
        return "prepend", a, a + msg
    if tag == 0xF2:
        return "reverse", b"", msg[::-1]
    if tag == 0xF3:
        return "hexlify", b"", msg.hex().encode("ascii")
    raise ValueError("unsupported op 0x%02x" % tag)


def parse_timestamp(r, msg, trace, leaves):
    """Follow every branch; append (kind, value, message, trace) per attestation."""
    tag = r.byte()
    while tag == 0xFF:
        parse_branch(r, r.byte(), msg, trace, leaves)
        tag = r.byte()
    parse_branch(r, tag, msg, trace, leaves)


def parse_branch(r, tag, msg, trace, leaves):
    if tag == 0x00:
        kind = r.take(8)
        payload = Reader(r.varbytes())
        if kind == ATT_BITCOIN:
            leaves.append(("bitcoin", payload.varuint(), msg, trace))
        elif kind == ATT_PENDING:
            leaves.append(("pending", payload.varbytes().decode("ascii"), msg, trace))
        else:
            leaves.append(("unknown", kind.hex(), msg, trace))
        return
    name, arg, out = apply_op(tag, r, msg)
    parse_timestamp(r, out, trace + [(name, arg, out)], leaves)


def parse_ots(raw):
    r = Reader(raw)
    if r.take(len(MAGIC)) != MAGIC:
        raise ValueError("not an OpenTimestamps proof")
    version = r.varuint()
    if r.byte() != 0x08:
        raise ValueError("file hash op is not sha256")
    digest = r.take(32)
    leaves = []
    parse_timestamp(r, digest, [], leaves)
    if r.i != len(raw):
        raise ValueError("trailing bytes after the proof")
    return version, digest, leaves


def txid_on_path(trace):
    """Transaction id the path passes through: the double SHA-256 that
    follows a prepend starting with a transaction version and an append
    (the rest of the transaction). Returned in display byte order."""
    for n in range(len(trace) - 3):
        a, b, c, d = trace[n:n + 4]
        if (a[0] == "prepend" and a[1][:4] in (b"\x01\x00\x00\x00", b"\x02\x00\x00\x00")
                and b[0] == "append" and c[0] == "sha256" and d[0] == "sha256"):
            tx = b[2]
            return d[2][::-1].hex(), tx
    return None, None


# ------------------------------------------------ block header
def header_facts(header_hex):
    h = bytes.fromhex(header_hex)
    if len(h) != 80:
        raise ValueError("a block header is 80 bytes, got %d" % len(h))
    block_hash = sha256(sha256(h))[::-1]
    bits = int.from_bytes(h[72:76], "little")
    exp, mant = bits >> 24, bits & 0x007FFFFF
    target = mant << (8 * (exp - 3))
    return block_hash.hex(), h[36:68][::-1].hex(), int.from_bytes(block_hash, "big") <= target


def main(argv):
    raw_file = open(argv[1], "rb").read()
    print("proofs file  %d bytes  sha256 %s" % (len(raw_file), hashlib.sha256(raw_file).hexdigest()))
    data = json.loads(raw_file)
    check(len(data) == 3, "three entries", ",".join(str(p["subject"]["block"]) for p in data))

    roots, proofs, ends = set(), set(), set()
    for p in data:
        blk, m = p["subject"]["block"], p["merkle"]
        roots.add(m["root"])
        raw_leaf = inclusion(bytes.fromhex(p["leaf"]), m["index"], m["tree_size"], m["path"], m["root"])
        hex_leaf = inclusion(p["leaf"].encode("ascii"), m["index"], m["tree_size"], m["path"], m["root"])
        check(m["index"] == blk - 1, "block %d: tree index is block number minus one" % blk, str(m["index"]))
        check(not raw_leaf, "block %d: inclusion with the leaf as 32 raw bytes does not reach the root" % blk)
        check(hex_leaf, "block %d: inclusion with the leaf as 64 ASCII hex characters reaches the root" % blk,
              "size %d, path %d" % (m["tree_size"], len(m["path"])))

        raw = base64.b64decode(p["bitcoin"]["proof_ots_base64"], validate=True)
        proofs.add(hashlib.sha256(raw).hexdigest())
        version, digest, leaves = parse_ots(raw)
        check(version == 1, "block %d: proof version 1, parsed to the last byte" % blk, "%d bytes" % len(raw))
        check(digest.hex() == m["root"], "block %d: proof starts from the batch root" % blk)
        btc = [l for l in leaves if l[0] == "bitcoin"]
        pend = [l for l in leaves if l[0] == "pending"]
        unk = [l for l in leaves if l[0] == "unknown"]
        check(len(btc) >= 1 and not unk, "block %d: attestations" % blk,
              "%d bitcoin, %d pending, %d unknown" % (len(btc), len(pend), len(unk)))
        for kind, height, msg, trace in btc:
            txid, tx = txid_on_path(trace)
            ends.add((height, msg[::-1].hex(), txid))
            check(height == p["bitcoin"]["height"] == SET_HEIGHT and len(msg) == 32,
                  "block %d: bitcoin attestation at the stated height" % blk, str(height))
            commit_in_tx = tx is not None and (b"\x6a\x20" in tx)
            check(txid is not None and commit_in_tx,
                  "block %d: path passes through a transaction with a 32-byte OP_RETURN" % blk,
                  "txid %s, %d ops" % (txid, len(trace)))
        if blk == data[0]["subject"]["block"]:
            for kind, uri, msg, trace in pend:
                print("      pending calendar (not used): %s" % uri)

    check(len(roots) == 1, "one batch root for the three entries", next(iter(roots)))
    check(len(proofs) == 1, "the three proofs are the same bytes", "sha256 " + next(iter(proofs)))
    implied = sorted(set(e[1] for e in ends))
    check(len(implied) == 1, "every bitcoin attestation ends in the same Merkle root", ",".join(implied))
    for height, root, txid in sorted(ends):
        print("      height %d  txid %s" % (height, txid))
    check(implied[0] == SET_MERKLE_ROOT, "that Merkle root equals the one stated in SET.md", SET_MERKLE_ROOT)

    if len(argv) == 4:
        header_hex, node_hash = argv[2].strip().lower(), argv[3].strip().lower()
        block_hash, merkle, pow_ok = header_facts(header_hex)
        print("header from own node: hash %s" % block_hash)
        check(pow_ok, "header: hash meets the target in its own bits field")
        check(block_hash == node_hash, "header: hashes to the block hash the node gave for height %d" % SET_HEIGHT)
        check(block_hash == SET_BLOCK_HASH, "header: block hash equals the one stated in SET.md")
        check(merkle == implied[0], "header: Merkle root equals the one the proof ends in", merkle)
    else:
        print("NOT COMPARED: no header from the reader's own node was given")

    print("not checked: that the node's chain is the valid chain (the node's job), the link")
    print("  between each EntryID and its chain block, the receipt signatures, the 977556 anchor")
    n_ok = sum(RESULTS)
    print("%d of %d checks pass" % (n_ok, len(RESULTS)))
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv))
