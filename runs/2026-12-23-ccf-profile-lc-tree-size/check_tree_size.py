#!/usr/bin/env python3
"""Two checks on what a Merkle proof fixes about tree size.

Standard library only.

Usage:
    python3 -I check_tree_size.py <consistency proof json> <report.txt>

Part A needs no input. It uses the Merkle tree shape of
draft-ietf-scitt-receipts-ccf-profile-08 (for n > 1, split at the largest
power of two smaller than n) and the left-or-right flags of its inclusion
proofs, and counts how many (tree size, leaf index) pairs share their flags
with a different index in a tree of another size.

Part B reads one RFC 9162 consistency proof (first, second, first_root,
second_root, consistency_proof) and finds every newer size, and every older
size, for which the same proof and roots verify (RFC 9162, Section 2.1.4.2).

The report is written by this script with LF line endings.
"""
import hashlib
import json
import sys
from functools import lru_cache

OUT = []
FAILS = 0

SIZES_A = 64          # pairs are taken from trees of sizes 1..SIZES_A
OTHER_A = 255         # other trees searched: sizes 1..OTHER_A
SCAN_B = 1 << 20      # newer sizes tried in Part B: first+1 .. SCAN_B


def say(line=""):
    OUT.append(line)


def check(name, ok, detail=""):
    global FAILS
    if not ok:
        FAILS += 1
    say(("PASS " if ok else "FAIL ") + name + ((" : " + detail) if detail else ""))


def sha256(b):
    return hashlib.sha256(b).digest()


# ------------------------------------------------------------------ Part A

def split(n):
    k = 1
    while k * 2 < n:
        k *= 2
    return k


@lru_cache(maxsize=None)
def flags(n, i):
    """Sibling side at each step, leaf to root: L = sibling on the left."""
    if n == 1:
        return ""
    k = split(n)
    return flags(k, i) + "R" if i < k else flags(n - k, i - k) + "L"


def mth(leaves):
    if len(leaves) == 1:
        return leaves[0]
    k = split(len(leaves))
    return sha256(mth(leaves[:k]) + mth(leaves[k:]))


def path(i, leaves):
    if len(leaves) == 1:
        return []
    k = split(len(leaves))
    if i < k:
        return path(i, leaves[:k]) + [(False, mth(leaves[k:]))]
    return path(i - k, leaves[k:]) + [(True, mth(leaves[:k]))]


def fold(h, p):
    for left, sib in p:
        h = sha256(sib + h) if left else sha256(h + sib)
    return h


def part_a():
    say("Part A. Inclusion: left-or-right flags and tree size")
    say("  tree shape: for n > 1, split at the largest power of two smaller than n")
    ok = True
    for n in range(1, SIZES_A + 1):
        leaves = [sha256(b"leaf %d" % j) for j in range(n)]
        root = mth(leaves)
        for i in range(n):
            p = path(i, leaves)
            if fold(leaves[i], p) != root or "".join("L" if l else "R" for l, _ in p) != flags(n, i):
                ok = False
    check("self-test: for every pair in sizes 1..%d the path folds to the root and its flags are the ones counted" % SIZES_A, ok)
    check("example: index 1 of size 2 and index 2 of size 3 have the same flags", flags(2, 1) == flags(3, 2) == "L")

    by = {}
    for n in range(1, OTHER_A + 1):
        for i in range(n):
            by.setdefault(flags(n, i), []).append((n, i))
    pairs = [(n, i) for n in range(1, SIZES_A + 1) for i in range(n)]
    other_index = sum(1 for n, i in pairs if any(n2 != n and i2 != i for n2, i2 in by[flags(n, i)]))
    any_index = sum(1 for n, i in pairs if any(n2 != n for n2, _ in by[flags(n, i)]))
    say("  pairs (tree size, leaf index) in trees of sizes 1..%d: %d" % (SIZES_A, len(pairs)))
    say("  pairs whose flags also fit a different index in another tree of size up to %d: %d" % (OTHER_A, other_index))
    say("  pairs whose flags also fit some index in another tree of size up to %d: %d" % (OTHER_A, any_index))
    check("pair count is 64 * 65 / 2", len(pairs) == SIZES_A * (SIZES_A + 1) // 2)
    return len(pairs), other_index


# ------------------------------------------------------------------ Part B

def node(a, b):
    return sha256(b"\x01" + a + b)


def verify_consistency(first, second, first_root, second_root, proof):
    """RFC 9162, Section 2.1.4.2."""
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
            fr = node(c, fr)
            sr = node(c, sr)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            sr = node(sr, c)
        fn >>= 1
        sn >>= 1
    return sn == 0 and fr == first_root and sr == second_root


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


def part_b(path_json):
    raw = open(path_json, "rb").read()
    d = json.loads(raw)
    first, second = d["first"], d["second"]
    r1, r2 = bytes.fromhex(d["first_root"]), bytes.fromhex(d["second_root"])
    proof = [bytes.fromhex(x) for x in d["consistency_proof"]]
    say("Part B. Consistency: which sizes one proof fixes")
    say("  input %s %d bytes sha256 %s" % (path_json.replace("\\", "/").split("/")[-1], len(raw), hashlib.sha256(raw).hexdigest()))
    say("  first %d, second %d, %d hashes in the proof" % (first, second, len(proof)))
    say("  first_root  %s" % d["first_root"])
    say("  second_root %s" % d["second_root"])
    check("the proof verifies for the claimed pair (%d, %d)" % (first, second),
          verify_consistency(first, second, r1, r2, proof))
    flip = lambda b: bytes([b[0] ^ 1]) + b[1:]
    check("one bit changed in a proof hash, in the first root or in the second root is rejected",
          not verify_consistency(first, second, r1, r2, proof[:3] + [flip(proof[3])] + proof[4:])
          and not verify_consistency(first, second, flip(r1), r2, proof)
          and not verify_consistency(first, second, r1, flip(r2), proof))

    newer = [s for s in range(first + 1, SCAN_B + 1) if verify_consistency(first, s, r1, r2, proof)]
    older = [f for f in range(1, second) if verify_consistency(f, second, r1, r2, proof)]
    rn = runs(newer)
    say("  newer sizes tried with the older size fixed: %d to %d" % (first + 1, SCAN_B))
    say("  newer sizes for which the same proof and roots verify: %d, in %s"
        % (len(newer), ", ".join("%d to %d" % r for r in rn)))
    say("  older sizes tried with the newer size fixed: 1 to %d" % (second - 1))
    say("  older sizes for which the same proof and roots verify: %s" % ", ".join(str(x) for x in older))
    check("the claimed newer size is among the accepted ones", second in newer)
    check("the only accepted older size is the claimed one", older == [first])
    return rn, len(newer), older


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    say("Tree size and Merkle proofs: two checks")
    say("")
    part_a()
    say("")
    part_b(sys.argv[1])
    say("")
    say("Summary: %d checks failed." % FAILS)
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
