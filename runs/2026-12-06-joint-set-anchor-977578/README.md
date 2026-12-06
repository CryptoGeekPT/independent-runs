# Bitcoin anchor of the joint test set registrations, checked against an own node (6 December 2026)

## Target

The joint test set for draft-dobson-ai-decision-receipt and
draft-yetis-scitt-figure-receipts, compiled 6 December 2026 by Justin
Dobson and announced on the SCITT list:
https://mailarchive.ietf.org/arch/msg/scitt/tWtHYECuxZgiv9sIaabnyJjc0NE/

- Published at: https://sebbi.pro/scitt-vectors/set
- File read: `anchor-proofs.json`, 13892 bytes,
  SHA-256 `0f5711aa5a25f4c712918f2c5431fd293e90ec30cd748830bfb85a22406919ee`
- The set's `SHA256SUMS`, 407 bytes,
  SHA-256 `fbc399627d15bb4c85d0d4908508df565dad500a5e0663eb4837d05ba46bcf71`

The files were received from the set's author by email on 6 December
2026. The five files listed in `SHA256SUMS` match it. The published
copies were not fetched for this run: the address answered HTTP 502
when tried at about 10:38 UTC.

Section 5, check B, of the set's `SET.md` reports the Bitcoin anchor of
the three vector registrations (chain blocks 56384, 56385 and 56386 of
the service's own chain) at height 977578. Section 6 lists as not
checked that the block header came from one explorer, and invites
anyone with a node to repeat the check. This run does that.

## Method

`read_anchor.py` uses the Python standard library only. It was written
separately from the set's `verify_anchor.py`, which was read for the
file format and not executed. It differs in three ways:

- the RFC 6962 root is recomputed by the recursive definition of the
  audit path, under two leaf rules (32 raw bytes, and 64 ASCII hex
  characters), so the set's note on the leaf input is tested both ways;
- the OpenTimestamps proof is parsed in full, every branch, to its last
  byte, and the transaction each Bitcoin path passes through is reported;
- the block header is taken as the 80 raw bytes from the operator's own
  Bitcoin node. The reader derives the block hash from the header,
  checks the hash against the target in the header's own bits field,
  and compares the header's Merkle root with the one the proof ends in.

## Run

On the operator's own Bitcoin full node, the RPC calls

    getblockhash 977578
    getblockheader <that hash> false
    getblockcount

gave

    00000000000000000002161fef6cdc6ef8690f97cce0dd033df0235bd06f3c75
    0040e8354ee30bea8755f0385285fe9e9875a8f519d368ee0ab1010000000000000000006063a6e581e65001cc180931d3d32998325ddc28adc9a5efff07e5d9b23b54c0535e076b731602173d629e10
    979000

Then:

    python3 -I read_anchor.py anchor-proofs.json <header> <block hash>

`output.txt` is the output of that run on the operator's Windows
machine. Without the two node values the reader runs the first 35
checks and prints `NOT COMPARED`.

## Result

39 of 39 checks pass.

- Each of the three chain blocks is included in batch root
  `2a9db2a84d9da1f4b5000777113fd48f3bbbf59f87636ca0f672b0bec8ac6c0e`
  (tree size 56390) when the leaf input is the 64 ASCII hex characters
  of the audit hash. With the 32 raw bytes the path does not reach the
  root. This agrees with the note in `SET.md`.
- The three entries carry the same OpenTimestamps proof (2672 bytes,
  SHA-256 `5416ee8954cac256eb384ca109a7a6299c56d038028b435c72f4f1d561b96654`).
  It starts from the batch root and has two Bitcoin attestations at
  height 977578 and three pending calendar attestations, which are not
  used.
- The two Bitcoin paths pass through two different transactions,
  `f799189372e2c8c5a7483bdad1be61497838aa1dabb04ceb6648a5587e03124b` and
  `c26fd54b0d2b2e8ec8d1a080b06dac6be533384c03d7ed0ec9e460e9be5c2bc7`,
  and end in the same Merkle root,
  `c0543bb2d9e507ffefa5c9ad28dc5d329829d3d3310918cc0150e681e5a66360`.
- The header the node gave for height 977578 hashes to
  `00000000000000000002161fef6cdc6ef8690f97cce0dd033df0235bd06f3c75`,
  meets its own target, and carries that Merkle root. Both values equal
  the ones stated in `SET.md`.
- The node's tip was at 979000, so the block had 1423 confirmations
  (979000 - 977578 + 1).

So the registrations of the three vectors are committed in block 977578
of a chain validated by the operator's node, not only according to an
explorer.

## Not checked

- That the two transactions are in the block as listed by the node. The
  proof's own Merkle paths reach the header's Merkle root, which is the
  commitment that matters here.
- The link between each EntryID and its chain block, and that each leaf
  is the audit hash of that block: stated by the service.
- The Ed25519 signatures on the seven receipts, and the MMR peak.
- The anchor of the decision seals at height 977556.
- The earlier open items of 27 November: the revision 3 statement
  signature, the Rekor entry for sequence 6, and the receipt's own
  anchor proof.
- Block times are not used anywhere in this run.

## Files

- `read_anchor.py`: the reader.
- `output.txt`: the run's output.
- `SHA256SUMS`: digests of the files in this folder.
