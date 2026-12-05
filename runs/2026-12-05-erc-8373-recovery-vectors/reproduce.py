#!/usr/bin/env python3
"""Reproduce three observations on ERC-8373 JSON assets."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

BASELINE = "b9ec1192453f5d18b9ad9b45b4e04824dac17de4"
ASSETS = (
    ("recovery-commitment-vectors.json",
     "40f973f392bb662d0ded3de7fb03085df298dd56"),
    ("pq-key-binding-v1.canonicalization.json",
     "440e23451ce7fcb03192c811c918d99356cd50c1"),
    ("pq-key-binding-v1.canonicalization-vectors.json",
     "b1b8c1c86e255f721beb3d0989379055ed583534"),
)
KEY_DIGITS = 3904
VERDICT = "reject:unsupported_shape"


def blob_id(data):
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def atom(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True)


def line(text=""):
    # Use LF even when stdout is redirected on Windows.
    sys.stdout.buffer.write((text + "\n").encode("ascii"))


def check_leaf(label, leaf):
    algorithm = leaf.get("algorithm")
    key = leaf.get("pq_pubkey")
    digits = len(key) if isinstance(key, str) else None
    if algorithm != "ML-DSA-65" or digits is None:
        result = "NOT_CHECKED"
    elif digits == KEY_DIGITS:
        result = "LENGTH_MATCH"
    else:
        result = "LENGTH_MISMATCH"
    line(f"{label} algorithm={atom(algorithm)} "
         f"pq_pubkey_digits={atom(digits)} {result}")
    return result


def run(root):
    line(f"ERC-8373 baseline: {BASELINE}")
    documents = []
    same = True
    for name, expected in ASSETS:
        raw = (root / "assets" / "erc-8373" / name).read_bytes()
        actual = blob_id(raw)
        status = "MATCH" if actual == expected else "WARNING: NON_BASELINE"
        same = same and actual == expected
        line(f"{name}: {actual} {status}")
        if actual != expected:
            line(f"  expected: {expected}")
        documents.append(json.loads(raw))
    line("Input blobs: " + ("BASELINE" if same else "NON_BASELINE"))

    recovery, canon, vectors = documents
    line()
    line("1. Recovery leaf key lengths (ML-DSA-65: 3904 hex digits)")
    fleet = recovery["fleet"]["leaves"]
    fleet_bad = 0
    for leaf in fleet:
        status = check_leaf(f"fleet agent_id={atom(leaf['agent_id'])}", leaf)
        fleet_bad += status == "LENGTH_MISMATCH"
    line(f"Fleet length mismatches: {fleet_bad}/{len(fleet)}")

    cases = recovery["cases"]
    affected = []
    decoded = bad = skipped = 0
    for case in cases:
        label = "case " + atom(case["case_id"])
        proof = case["proof"]
        if proof is None:
            line(f"{label} SKIPPED: no proof")
            skipped += 1
            continue
        try:
            raw = bytes.fromhex(proof["leaf"])
        except (ValueError, TypeError):
            line(f"{label} SKIPPED: invalid hex")
            skipped += 1
            continue
        try:
            leaf = json.loads(raw)
        except (UnicodeDecodeError, json.JSONDecodeError):
            line(f"{label} SKIPPED: not JSON")
            skipped += 1
            continue
        if not isinstance(leaf, dict):
            line(f"{label} SKIPPED: not a JSON object")
            skipped += 1
            continue
        decoded += 1
        status = check_leaf(label, leaf)
        if status != "LENGTH_MISMATCH":
            continue
        bad += 1
        evidence = case["expected_evidence"]
        reason = case["expected_reason"]
        if evidence == "verified" or (
            evidence == "refuted" and reason == "committed_fields"
        ):
            affected.append((case["case_id"], evidence, reason))
    line(f"Case leaf objects decoded: {decoded}/{len(cases)}")
    line(f"Case length mismatches: {bad}/{decoded}")
    line(f"Cases without a decoded leaf object: {skipped}")
    line("Published expectations affected by the leaf length rule:")
    for case_id, evidence, reason in affected:
        line(f"  {atom(case_id)} expected_evidence={atom(evidence)} "
             f"expected_reason={atom(reason)}")
    line(f"Affected expectations: {len(affected)}")

    line()
    line("2. Canonicalization verdicts")
    present = VERDICT in canon["verdicts"]
    count = sum(case["expect"] == VERDICT for case in vectors["cases"])
    line(f"{VERDICT} in verdicts: {'yes' if present else 'no'}")
    line(f"Vectors expecting {VERDICT}: {count}")
    line(f"{VERDICT} named in admission: "
         + ("yes" if VERDICT in canon["admission"] else "no"))

    line()
    line("3. Recovery case indices")
    by_id = {case["case_id"]: case for case in cases}
    for case_id in ("rc_02", "rc_01"):
        case = by_id.get(case_id)
        if case is None or case["proof"] is None:
            line(f"{case_id}: unavailable")
            continue
        line(f"{case_id}: leaf_index={atom(case['proof']['leaf_index'])} "
             f"leaf_count={atom(case['record']['leaf_count'])}")
        line(f"  note={atom(case['note'])}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="ethereum/ERCs checkout")
    args = parser.parse_args()
    try:
        run(args.checkout)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        line("ERROR: unreadable input or unsupported asset structure")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
