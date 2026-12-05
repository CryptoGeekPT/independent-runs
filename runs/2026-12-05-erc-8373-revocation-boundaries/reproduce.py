#!/usr/bin/env python3
"""Count effective revocation/activation boundary order in temporal vectors."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

BASELINE = "b9ec1192453f5d18b9ad9b45b4e04824dac17de4"
INPUTS = (
    ("ERCS/erc-8373.md", 47555,
     "5df1ab58cc4cf8244258dc57640215573e9ab39840846a6c77224818c6a4c0de",
     "0b765af04a7192bf2458dc23c5fcb15c06ac8859"),
    ("assets/erc-8373/pq-key-binding-v0.cutoff-vectors.json", 5128,
     "a2d849ef496eca87ae04090fae8668585d4cafdc6cacc565684c08d81ab75172",
     "1e169806582245efff31cc5d99a8a3c405beadc0"),
    ("assets/erc-8373/pq-key-binding-v0.rotation-vectors.json", 4472,
     "32c0ff64b31da1a372ebb43ab748c5c457b0f220e341474a5ead5f959991b310",
     "bfe8864515d8b0dbf5631b78ea8ef7577365320a"),
    ("assets/erc-8373/pq-key-binding-v0.revocation-vectors.json", 4108,
     "54cacb2dcf64ea08008a74bcb473f73e20df0f57d0abff847e203cb90ee83e2e",
     "9e33c0d52727c75ac56ff7b71fad5bc83660561a"),
    ("assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json", 31321,
     "a09c65f22775c5bbd8cc06ae34bc5bb2dc07e8e3be3f6c1f6a5ef5f81f0d7275",
     "9b9ada6e5f596e3de0ac8ae73f2017794ce0a4d1"),
    ("assets/erc-8373/pq-key-binding-v1.rotation-vectors.json", 5686,
     "7221aaa34c4b294f45e02d454ca9d0215cdc64c88a3fa6b92ed23ae21154305c",
     "37d15f9dc519ecb07b333264480a9e0d3f3e06c6"),
    ("assets/erc-8373/pq-key-binding-v1.revocation-vectors.json", 5282,
     "93ba4aa23aa30d46ced33832625eb7069ec34112497e275fa5fdfcc9a9f490f7",
     "1bbf648b7f4deddca94d24c1868f9e1d5c8577bf"),
)
RELATIONS = ("R>B", "R=B", "R<B")


def line(text=""):
    sys.stdout.buffer.write((text + "\n").encode("ascii"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value):
    require(type(value) is int, "non-integer boundary")
    return value


def blob_id(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                        + b"\0" + raw).hexdigest()


def read_inputs(root):
    docs = []
    for path, size, digest, blob in INPUTS:
        raw = (root / path).read_bytes()
        actual = (len(raw), hashlib.sha256(raw).hexdigest(), blob_id(raw))
        require(actual == (size, digest, blob), "input mismatch: " + path)
        line(f"{path}: {actual[0]} bytes")
        line(f"  SHA-256 {actual[1]}")
        line(f"  Git blob {actual[2]} MATCH")
        docs.append(raw)
    return docs


def count_vectors(doc, version, kind):
    profile = "cutoff-enforcement" if kind == "cutoff" else kind
    require(doc["profile"] == f"pq_key_binding.{version}/{profile}",
            "unexpected profile")
    counts = dict.fromkeys(RELATIONS, 0)
    cases = doc["cases"]
    with_revocation = unavailable = explicit_records = 0
    for index, case in enumerate(cases, 1):
        bindings = case.get("bindings", doc["bindings"])
        records = case.get("revocations", doc.get("revocations", []))
        require(isinstance(records, list), "invalid revocation records")
        if bindings is None:
            require(not records, "revocation with unavailable chain")
            unavailable += 1
            continue
        require(isinstance(bindings, list), "invalid bindings")
        anchors = [[] for _ in bindings]
        for i, binding in enumerate(bindings):
            if binding.get("revoked_at") is not None:
                anchors[i].append(integer(binding["revoked_at"]))
        for record in records:
            target = record["revokes_content_address"]
            matches = [i for i, binding in enumerate(bindings)
                       if binding.get("content_address") == target]
            require(isinstance(target, str) and len(matches) == 1,
                    "revocation target missing or ambiguous")
            anchors[matches[0]].append(integer(record["revocation_anchor_time"]))
            explicit_records += 1
        if any(anchors):
            with_revocation += 1
        for i, (binding, times) in enumerate(zip(bindings, anchors), 1):
            if not times:
                continue
            anchor = integer(binding["binding_anchor_time"])
            activation = binding.get("activated_at")
            B = anchor if activation is None else max(anchor, integer(activation))
            R = min(times)
            relation = "R>B" if R > B else "R=B" if R == B else "R<B"
            counts[relation] += 1
            name = json.dumps(binding["name"], ensure_ascii=True)
            line(f"case {index:02d} binding {i} {name}: "
                 f"anchor={anchor} activated_at={activation} "
                 f"revocation_anchors={sorted(times)} B={B} R={R} {relation}")
    line(f"Cases inspected: {len(cases)}")
    line(f"Cases with revocation: {with_revocation}")
    line(f"Cases with unavailable chain: {unavailable}")
    line(f"Additional explicit revocation records: {explicit_records}")
    line(f"Revoked binding/case occurrences: {sum(counts.values())}")
    line(" ".join(f"{key}: {value}" for key, value in counts.items()))
    return len(cases), with_revocation, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="local ethereum/ERCs checkout")
    args = parser.parse_args()
    try:
        line(f"ERC-8373 baseline: {BASELINE}")
        erc, *vectors = read_inputs(args.checkout)
        lines = erc.decode("utf-8").splitlines()
        line("Resolution references: ERCS/erc-8373.md")
        for n, phrase in ((149, "B = max(anchor time, activated_at)"),
                          (153, "exactly one state"), (155, "t < B"),
                          (157, "t \u2265 R"), (159, "mutually exclusive by construction")):
            require(phrase in lines[n-1], f"unexpected ERC line {n}")
            line(f"  L{n}: " + phrase.encode("ascii", "backslashreplace").decode("ascii"))
        summary = []
        for (path, _, _, _), raw in zip(INPUTS[1:], vectors):
            version, kind = Path(path).name.split(".", 1)
            version = version.removeprefix("pq-key-binding-")
            kind = kind.removesuffix("-vectors.json")
            line()
            line(f"{version} {kind} vectors")
            cases, revoked, counts = count_vectors(json.loads(raw), version, kind)
            summary.append((f"{version} {kind}", cases, revoked, counts))
        line()
        line("Combined six vector files (not deduplicated)")
        line(f"{'File':<16} {'Cases':>5} {'With rev.':>9} {'R>B':>4} {'R=B':>4} {'R<B':>4}")
        for name, cases, revoked, counts in summary:
            line(f"{name:<16} {cases:5d} {revoked:9d} "
                 + " ".join(f"{counts[k]:4d}" for k in RELATIONS))
        line(f"{'Total':<16} {sum(row[1] for row in summary):5d} "
             f"{sum(row[2] for row in summary):9d} "
             + " ".join(f"{sum(row[3][k] for row in summary):4d}"
                        for k in RELATIONS))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        line("ERROR: " + str(exc).encode("ascii", "backslashreplace").decode("ascii"))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
