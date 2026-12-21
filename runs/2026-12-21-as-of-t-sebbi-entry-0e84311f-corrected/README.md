# "As of T" for one sebbi.pro entry, checked against an own node, corrected (21 December 2026)

This run corrects the run of the same day,
[2026-12-21-as-of-t-sebbi-entry-0e84311f](../2026-12-21-as-of-t-sebbi-entry-0e84311f/).
That run said the link from the entry to its Bitcoin anchor could not be
recomputed from public data, because the walk endpoint withholds the
payload of the chain blocks. That is wrong. The service's anchored
receipt for this entry, served on 20 December 2026, carries the
registration block with its payload, the inclusion path of that block in
the tree committed to Bitcoin, and the OpenTimestamps proof. Staford
Titus Selvaraj checked it on 20 December and Laurent Lemonnier used it
on 21 December, both with headers from block explorers. This run checks
the same link with the header from the operator's own node, and binds it
to the receipt served on 21 December.

## Target

The point-in-time exercise posted by Justin Dobson on the SCITT list on
20 December 2026, in the "Point-in-time verification" thread that the
design team follows in ietf-wg-scitt/examples#9. One entry registered
on sebbi.pro and four times T.

- entry_id `0e84311ff8cb7a768322fc09970272a10de15e53735ca77840682218cb163665`
- T1 2026-12-11T21:00:00Z, T2 21:30:00Z, T3 2026-12-12T01:08:00Z, T4 01:09:00Z

The rule, as stated in the anchored receipt: with B the header time of
the Bitcoin block that anchors the entry, held at T if B <= T - 7200 s;
undecidable if |T - B| < 7200 s; otherwise not established, with
inclusion giving no not-before bound. The registration time is the
service's clock and is not a basis for any verdict.

## Method

`read_as_of_t.py` uses the Python standard library only. It was written
from the COSE receipts MMR profile (draft-ietf-scitt-receipts-mmr-profile,
main at 4bfcd01: Leaf Values, inclusion proofs, hash_pospair64), RFC 9052
(COSE_Sign1 and Sig_structure), RFC 9162 (inclusion proofs), RFC 8032
(Ed25519), the OpenTimestamps proof format, the Bitcoin block header
format, and the audit hash rule stated in the anchored receipt. No code
published by the service or by the other readers was executed. The
Ed25519 and OpenTimestamps parts are the same code as in the 2026-12-13
run.

Inputs, in `inputs/`:

| File | Source |
| --- | --- |
| `receipt.bin` | `GET https://sebbi.pro/entries/<entry_id>` on 21 December 2026 (application/cose) |
| `scitt-keys.json` | `GET https://sebbi.pro/.well-known/scitt-keys` on 21 December 2026 (a COSE_KeySet in CBOR) |
| `anchored-receipt.json` | the service's anchored receipt for the entry (format sebbi-anchored-receipt/1, issued 2026-12-20T17:14:23Z), as pinned in stafordtituss/amep at 090231200418a36664bd63c2c2eba937c4aa1a79, `interop/scitt/as-of-t-sebbi/` |
| `walk-76148.json`, `walk-76221.json` | `GET https://sebbi.pro/x/walk/block?index=<n>` on 21 December 2026 |
| `ots-1797030047.bin`, `ots-1797040858.bin` | `GET https://sebbi.pro/x/ots/proof?ts=<ts>` on 21 December 2026, two anchors of the chain head |
| `sebbi-as-of-T-answers.json` | the service's answers attached to the list message of 20 December 2026 |
| `node-headers.txt` | the operator's own Bitcoin full node: `getblockhash <h>` and `getblockheader <hash> false` for 979731, 979742 and 979749 |

## Run

    python3 -I read_as_of_t.py case.json inputs report.txt answers.json

Both outputs are written by the reader with LF line endings. The run
gives the same bytes from this folder.

## Result

42 of 42 checks pass.

- **Statement.** The statement in the anchored receipt is a COSE_Sign1
  with an empty unprotected header, and its SHA-256 is the entry_id.
- **Receipts.** The receipt served on 21 December (666 bytes, 13 path
  hashes, peak at MMR index 16382) and the receipt inside the anchored
  receipt (598 bytes, 11 path hashes, peak at MMR index 12285) both
  verify with the published key. Both are for MMR index 11473 and the
  same leaf, H(0x00 || pos || H(ts-leaf-data) || entry_id) with empty
  ts-leaf-data,
  `84f733fdba2a80ebf1939f86d2298b7c223295e20e4da87d70df041e8bb1fb1a`.
- **Chain block.** Block 76148 names the entry, MMR index 11473 and that
  leaf. Its audit hash recomputes,
  `183cceef98a64e010cac99d97f5829874ffeae0cf9e080caba5458fdcda4358b`,
  and is the one the walk endpoint gives for block 76148, with the same
  previous hash and time.
- **Anchor.** The RFC 9162 path from that audit hash (leaf 0x00 followed
  by the hash as hex text) at index 76147 in a tree of size 76188 reaches
  root `401b9d6f50a73a9af1e9aee15e63c4a7674b757b6e550678d0c80836eef857b4`.
  The OpenTimestamps proof starts from that root, and two of its paths
  reach the Merkle root of block 979731 as read from the operator's node.
  The header hashes to its block hash, meets its own target and has time
  2026-12-11T23:08:17Z.
- **Verdicts.** T - B is -7697, -5897, +7183 and +7243 s: not
  established (held by 23:08:17Z), undecidable, undecidable, held at T.
  These are the answers in the anchored receipt. The answers attached to
  the list message differ only at T1, where they said not_registered on
  the service clock; the anchored receipt replaced that label.
- **Chain head anchors.** The two proofs from the OTS endpoint anchor
  chain head 76221 in block 979731 and chain head 76355 in blocks 979742
  and 979749. They do not decide any verdict.

## Observations

1. **The receipt alone fixes no time.** The receipt served on
   21 December was reissued as the log grew: its peak now closes 8192
   leaves, against 2048 in the copy of 20 December. Both reach the same
   leaf. The time comes only from the anchored receipt.
2. **The walk endpoint withholds what the anchored receipt carries.**
   For block 76148 the walk endpoint returns `"payload": "withheld"`;
   the anchored receipt gives the block in full and its audit hash
   recomputes. A verifier that has only the walk endpoint cannot reach
   the anchor; one with the anchored receipt can, offline.
3. **Index and tree size are not covered by the root**, as the anchored
   receipt itself says. The proof shows the block existed before block
   979731, not its position or the size of the batch.
4. **The receipt uses the current leaf format.** The implementation
   status section of the MMR profile (main at 4bfcd01, "last updated on
   29 November 2026") says sebbi.pro implements -00 and not yet the leaf
   value change made after it. Both receipts here verify only with the
   current Leaf Values formula.

## Not checked

- The issuer's signature on the statement, and the issuer's key at T.
- Consistency from the anchored tree to the current one (Laurent
  Lemonnier's run of 21 December covers it).
- The pending calendar attestations, and that the anchor transactions are
  in their blocks as the node lists them. The proofs' own Merkle paths
  reach the headers' Merkle roots.

## Files

- `read_as_of_t.py`: the reader.
- `case.json`: the case.
- `inputs/`: the input files listed above.
- `report.txt`, `answers.json`: the run's output.
- `SHA256SUMS`: digests of the files in this folder.
