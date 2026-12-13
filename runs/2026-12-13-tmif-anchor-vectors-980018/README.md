# TMIF anchoring test cases (sebbi.pro anchor vectors v1.1), checked against an own node (13 December 2026)

## Target

Seven test cases for anchoring transparency log checkpoints to Bitcoin,
written for the draft-laurie-scitt-tmif-profile discussion (Sections
3.2, 4.2 and 7.1) and posted by Justin Dobson on the SCITT list on
13 December 2026:
https://mailarchive.ietf.org/arch/msg/scitt/XgsjKTZxzguJ-XUTIfK7tQ9olwk/

The three attachments of that message, as received by email:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `anchor-vectors-v1.1.json` | 32041 | `b3a512cf3a4a4d8b3fab53d44bd00a0818e04f0ef7a2508d41275ecabf8dbe54` |
| `check_anchor_vectors.py` | 7267 | `cbb27b0e64ba2d50fbc473998c97338f507c004554a6b196827c7792491fa80b` |
| `README.md` | 3254 | `9274d1ab10ce5a23d0d8110bef5cd9977cf03cfc0b26534ae7d237d01fd8e63d` |

The vectors are published by sebbi.pro, free to use with attribution.
They are not copied into this folder.

The set's README says the cases can be checked from the file alone plus
one public fact, the Merkle root of Bitcoin block 980018. This run takes
that block from the operator's own node.

## Method

`read_anchor.py` uses the Python standard library only. It was written
from RFC 9162 (Merkle trees, inclusion and consistency), RFC 8032
(Ed25519) and the OpenTimestamps proof format. The set's
`check_anchor_vectors.py` was read for the file layout and not executed.
It differs from that checker in these ways:

- Ed25519 is verified with a standard-library implementation of
  RFC 8032, and the published public key is derived again from the
  published seed;
- the consistency and inclusion proofs in the cases are not only
  verified: the same proofs are generated from the entries with PATH and
  SUBPROOF (RFC 9162 2.1.3.1 and 2.1.4.1) and compared byte for byte;
- the four batch audit paths are checked against each other, not only
  against the batch root;
- the OpenTimestamps proof is parsed to its last byte, every branch, and
  the transaction each Bitcoin path passes through is reported;
- the block header is the 80 raw bytes from the operator's own node. The
  reader derives the block hash from it, checks the hash against the
  target in the header's own bits field, and takes the Merkle root and
  the time from the header itself.

Each case is then decided from the rule stated in the file.

## Run

On the operator's own Bitcoin full node, the RPC calls

    getblockhash 980018
    getblockheader <that hash> false
    getblockcount
    getblockheader <that hash>

gave

    000000000000000000017ff5ba10892a515ad971189f16f80729fcf7be6f0633
    00200a20b596c1a5012c0f53099f4323778c1577623c6f875dcc010000000000000000004f7eacfb5d21dbb61289f5529e1d735a423c5d5ae31f8f0b077769b250427f12cbf01e6b091702176a3e3b4c
    980029

and, from the last call, `mediantime` 1797187670.

Then:

    python3 -I read_anchor.py anchor-vectors-v1.1.json output.txt <header> <block hash> 980029 1797187670

`output.txt` is written by the reader with LF line endings. Without the
node values the reader runs the checks that need only the file and
prints `NOT COMPARED` for the header.

## Result

61 of 61 checks pass.

- The four checkpoints carry valid Ed25519 signatures under the
  published test key, over sorted-key, no-whitespace JSON. Their roots
  recompute from the entries.
- The consistency proofs (size 3 to 4, both branches) and the inclusion
  paths of entry 3 equal, byte for byte, the ones generated from the
  entries. Entry 3 of branch B (150 EUR) does not verify in the branch A
  checkpoint (120 EUR).
- The four leaves reach batch root
  `1c3d85b53a8f579a6222811a2c479d6152fc120f1f3f65d636a3a82a3a24b84e`
  (tree size 6). Leaves 4 and 5 are not in the file.
- The OpenTimestamps proof (2600 bytes, SHA-256
  `e1553bba06078e7041b6222049b8207d90e498c98bbbdf4c86b56a540cd12aa0`)
  starts from the batch root. It has two Bitcoin attestations at height
  980018, through transactions
  `4f3612e9083f7a2f6841ea18a9d424a7b03f72f63590481c48bbc169fc9ea3ea` and
  `ebcea794558a782ac664df1ef9c7965d4380a2a6eb35d72d70dcc8059fe77e72`,
  both ending in Merkle root
  `127f4250b26977070b8f1fe35a5d3c425a731d9e52f58912b6db215dfbac7e4f`.
  It also keeps three pending calendar attestations, which are not used.
- The header from the node hashes to the block hash above, meets its own
  target and carries that Merkle root. The node's tip was 980029, so the
  block had 12 confirmations.
- The seven cases give the stated results: CONSISTENT, FORK_DETECTED,
  LATE_ANCHOR, ANCHORED_ON_TIME, ANCHORED, ANCHOR_UNVERIFIABLE, and
  NOT_YET_ANCHORED then REJECTED.

## Observations

1. **The block time is a second outside fact.** The proof fixes the
   height and the Merkle root, not a time. AV-3, AV-4 and AV-7 use the
   block time, which the file states in `block_time_utc` and
   `anchor_time_utc`. Here it was taken from the header the node gave,
   1797189835 (2026-12-13T19:23:55Z), and it matches the file.
2. **Which block time decides the delay.** The header time is 19:23:55.
   The block's median time past, as the node reports it, is 18:47:50,
   2165 s earlier. Measured to the header time, AV-4 is anchored 1435 s
   after its claimed time of 19:00:00. Measured to the median time past,
   the anchor would come 730 s before the checkpoint it anchors. Neither
   value is the time the block was mined. A maximum-delay rule has to
   name the block time it uses and the tolerance it accepts.
3. **The proof in the file is the upgraded one.** The set's README gives
   18:57 UTC for the submission, and each `anchor.method` says about
   19:07 UTC. The Bitcoin part of the proof exists only after the block,
   so the bytes in v1.1 come from a reissue of the set after
   confirmation, as its README says (v1.1 adds the proof bytes).
4. **AV-6 and AV-7 at t2 are decided by the rule in the case text.** AV-7
   at t2 assumes no anchor is presented after the deadline; cpB4 is in
   fact anchored. Neither result is derived from the proof bytes.

## Not checked

- That the two transactions are in the block as listed by the node. The
  proof's own Merkle paths reach the header's Merkle root, which is the
  commitment that matters here.
- Batch leaves 4 and 5, and any notary index of anchored checkpoints.
- The receipt URIs on sebbi.pro, which were not fetched.
- The pending calendar attestations.

## Files

- `read_anchor.py`: the reader.
- `output.txt`: the run's output.
- `SHA256SUMS`: digests of the files in this folder.
