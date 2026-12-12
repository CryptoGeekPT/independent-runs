# Receipt Gate evidence pack: independent verification

Release: 2026-12-10. Verification date: 2026-12-11.
Source: https://github.com/verticecriativo/receipt-gate-evidence, release `2026-12-10`, tag commit `571a90fd78a25c20f084e9a89c780a1f7b346d5f`, asset `receipt-gate-evidence-pack-2026-12-10.zip`. Publisher: Vertice Criativo (Receipt Gate).

This record is a separate independent evidence verification. It is not a
security certification.

## Fixed inputs

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `receipt-gate-evidence-pack-2026-12-10.zip` | 13461662 | `8937c1bd6f296e30d5811f7c1852e101c65d24cd289fd438fbc1b26274b7e142` |
| `ots-verify-node.log` | 107110 | `02a3be3b085e5937b5261810a226c185476c1de1191165be1349e69810190068` |

The archive was downloaded from that release asset. Its size and SHA-256
match the pin above and the release SHA256SUMS. The node log is included verbatim; its
bytes match the supplied pin. Neither file is an independent identity channel.

The ZIP contains `bundle.json` (57405250 bytes), SHA-256
`5a9e3d0a1f8d18fb918e579a8a28cfd9512e85d488bfc90f4bcb762ef44f8e1d`,
matching the README inside the archive. Its format is
`receipt-gate.evidence-pack.v0`. The export is dated 2026-12-11T08:30:13.275Z;
the declared scope ends 2026-12-10T15:41:59.999Z. The chain also contains
later records, including confirmations. The scoped content end is sequence
30231, not the last sequence of the exported chain (30476).

## Method and exposure

The expected aggregate counts, fingerprint, tail sequences, and reported
node results were supplied before this implementation. This is independent
code and recomputation, not a blind review. The schema and field meanings
were read from the pinned pack, including its README and merkle metadata.
No producer verifier, browser page, or producer code was imported or run.
No network access or node RPC is needed by the included script.

The script uses Python standard library and `cryptography` for Ed25519.
Tested with Python 3.13.5 and cryptography 46.0.4. No dependency was installed
for this run. Both inputs are checked by size and SHA-256 before parsing.
JSON parsing rejects duplicate object members, floating point numbers and
non-JSON numeric constants. The canonical serializer implements the RFC
8785 subset needed by the records: safe integers, strings, booleans,
objects, arrays and null. Object keys are sorted by UTF-16 code units;
strings are not Unicode-normalized. Invalid surrogate strings are rejected.
This is not a general RFC 8785 floating-point canonicalizer. Array and null
values are present in the pack and are included in the supported subset.

Reproduce from the directory of this record, supplying the original ZIP:

```sh
python3 -I reproduce.py /path/to/receipt-gate-evidence-pack-2026-12-10.zip ots-verify-node.log > reproduced.txt
cmp output.txt reproduced.txt
python3 -I -O reproduce.py /path/to/receipt-gate-evidence-pack-2026-12-10.zip ots-verify-node.log > reproduced-optimized.txt
cmp output.txt reproduced-optimized.txt
```

Both modes completed with exit 0 and byte-identical output. One byte was
changed separately in each of the two inputs: both modes rejected both
modified inputs with exit 2 and empty stdout. These are input pin tests,
not mutations of every internal verification operation. Separate synthetic
primitive controls exercised UTF-16 key ordering, duplicate JSON members,
float rejection, a three-leaf RFC 9162 tree with all three proof paths,
wrong sibling order, short and long paths, and an Ed25519 changed message.
These controls were run separately, not part of the recorded pack output.

## Results

| Check | Recomputed result |
| --- | --- |
| Raw Ed25519 public key fingerprint | Matches the bundle and internal README |
| Record signatures over JCS(record) | 30476/30476 |
| Chain sequence and previousRecordDigest | 1 through 30476, 30475 non-genesis links and null genesis |
| Projected batch heads | 926/926 |
| All signed batch heads in the chain, headDigest and RFC 9162 root | 1081/1081 |
| Batch head chain | 1080 non-genesis links and null first previousHeadDigest, 1081 checks |
| Inclusion proofs | 25148/25148, exact set equality with scope.sequences |
| Anchor head canonical bytes, OTS detached digest, next record link | 1107/1107 each |
| Node log success entries | 1107 unique heads, 393 distinct reported Bitcoin heights |
| Signed anchor-confirmed records, log height and published OTS hash | 1098/1098 |

### Key and signed record chain

The raw public key is the decoded 32 bytes of `gate.publicKeyHex`, not its
hexadecimal text or a PEM encoding. SHA-256 gives:

`sha256:76973bc0c74a34c57d02cc70abb095d63ba0d9ae70b96499359f5d799c4a6fab`

The key fingerprint was obtained from the gate operator over a separate private channel and matches the fingerprint in the pack.
The comparison was performed by the review operator. It also matches the
SHA-256 of the public key used to verify all 30476 record signatures.

Every chain envelope's Ed25519 signature was verified over the canonical
record bytes. Algorithm, key identifier and gate identifier were checked.
Sequences are contiguous in their supplied order, starting at 1. The first
previousRecordDigest is null; each later value is SHA-256 of the previous
canonical record. The final record digest is
`sha256:ac80407829d22ee743aac2c38e14ec758fbcd5e6eec9b905957c5d166e50d438`.
The signature and chain results are relative to the supplied public key.

### Batch heads and inclusion proofs

The chain contains 1081 signed batch-head records. For each, the script
checks the batch identifier, RFC9162 profile, contiguous sequence interval,
size, position, headDigest = SHA-256(JCS(head)), and previousHeadDigest.
It recalculates the RFC 9162 tree root from the corresponding signed record
bytes using SHA-256(0x00 || JCS(record)) for leaves and
SHA-256(0x01 || left || right) for nodes. The recursive split is the largest
power of two strictly smaller than the tree size. The 926 projected heads
are exact canonical copies of their chain envelopes and their signatures
are checked separately. All 1081 roots match, including the 155 outside the
projection. The first previousHeadDigest is null; there are 1080 subsequent
links, not 1081 inter-head edges.

Each proof uses index = sequence - firstSeq and the signed tree size.
The recursive RFC 9162 path reconstruction consumes every path node once,
rejects short or long paths, and compares the reconstructed root to the
recomputed signed root. Proof identifiers are exactly the 25148 distinct
scope.sequences, and each refers to a projected head. This proves inclusion
for the supplied scope, not that the scope captures every relevant event.

### Anchors and Bitcoin evidence

All 1107 canonical head files are byte-identical to JCS(record N). Each
corresponding detached OpenTimestamps file has the expected file header,
version and SHA-256 operation tag, with embedded file digest equal to
SHA-256(head-N.json). Each next chain record links to that digest. The
script checks the detached file digest, NOT the timestamp operation graph,
attestation path, block header, Bitcoin consensus or chain membership.

Bitcoin execution provenance: operator execution against the operator's own
Bitcoin full node. The supplied log records 1107 success entries, one for
each head, with reported block heights 976918 through 979583 (393 distinct).
The log is pinned by SHA-256 and reproduced as a parsing and cross-check
result, not a fresh Bitcoin verification. The log is not itself a signed
attestation from Bitcoin; its provenance is the reported operator execution.
To reproduce the Bitcoin verification itself requires an independently
validated Bitcoin full node and a suitable OpenTimestamps verifier. The
included script does not invoke one.

The script checks all 1107 signed anchor submission records, their head
sequence and digest. Submission proof hashes may refer to a pre-upgrade
proof and are not compared to the upgraded published bytes. All 1098 signed
anchor-confirmed records have the matching head digest, the block height
reported in the supplied node log, and otsProofDigest equal to SHA-256 of
the published .ots file. Confirmation records follow their submission.

Nine heads have no anchor-confirmed record in the bundle:

| Sequence | Bitcoin height reported in node log |
| ---: | ---: |
| 30263 | 979575 |
| 30277 | 979579 |
| 30299 | 979579 |
| 30306 | 979579 |
| 30335 | 979579 |
| 30360 | 979579 |
| 30374 | 979579 |
| 30419 | 979579 |
| 30430 | 979583 |

All nine have a success entry in the supplied node log. The distinction
between a signed bundle confirmation and a reported node result is retained.
The output records each anchor's head and proof hashes, reported height,
reported date, and confirmation record sequence or null. It also records
every batch head's recomputed root and covered sequence interval.

## Limits

The 41 scoped session attestations and the three policy versions were not
recomputed; their enclosing record signatures were checked where present in
the chain. Nested user signatures, policy decisions, coverage claims,
summary counts and session-attestation contents were not independently
validated. Tool inputs and conversation plaintext are sealed; no claim is
made about their contents or the preimages of their commitments.

The pack demonstrates internal consistency and inclusion for the supplied
records under the supplied key. It does not show that every real action was
captured, that no prefix or alternative history exists, that the declared
scope is complete, or that signed statements are factually true. A Bitcoin
timestamp, when independently verified, provides evidence of existence of
the committed bytes, not truth of their content or ownership of the key.

A successful internal fingerprint comparison alone does not authenticate the
key owner. The separate-channel comparison is documented above, on the
basis of the review operator's reported direct comparison.
This confirms the operator recognises the key; it is not a third-party attestation.
The script does not check the private channel or claim to reproduce that
comparison. Its output field external_fingerprint_confirmation is
NOT_CHECKED_BY_SCRIPT; the manual result is recorded in this README.
