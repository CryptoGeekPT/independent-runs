# "As of T" for one sebbi.pro entry, checked against an own node (21 December 2026)

## Target

The point-in-time exercise posted by Justin Dobson on the SCITT list on
20 December 2026, in the "Point-in-time verification" thread that the
design team follows in ietf-wg-scitt/examples#9. One entry registered
on sebbi.pro, four times T, and the service's answers, attached to that
message as `sebbi-as-of-T-answers.json` (1252 bytes, SHA-256
`5920379af3a91d9e62c67f3df1c7b828b379a7862587bc87d3017c2e5e4264a7`).

- entry_id `0e84311ff8cb7a768322fc09970272a10de15e53735ca77840682218cb163665`
- T1 2026-12-11T21:00:00Z, T2 21:30:00Z, T3 2026-12-12T01:08:00Z, T4 01:09:00Z
- service answers: T1 not_registered, T2 undecidable, T3 undecidable, T4 held_at_T

The rule, as stated in the answers file: held at T only if a Bitcoin
anchor whose header time is at or before T - 7200 s includes the entry;
undecidable if that header time is within 7200 s of T; otherwise a
not-after bound from the first anchor after T; registered but not yet
pinned if no anchor includes the entry.

## Method

`read_as_of_t.py` uses the Python standard library only. It was written
from the COSE receipts MMR profile (draft-ietf-scitt-receipts-mmr-profile,
main at 4bfcd01: Leaf Values, inclusion proofs, hash_pospair64), RFC 9052
(COSE_Sign1 and Sig_structure), RFC 8032 (Ed25519), the OpenTimestamps
proof format and the Bitcoin block header format. No code published by
the service was executed. The Ed25519 and OpenTimestamps parts are the
same code as in the 2026-12-13 run.

The inputs were fetched from public sebbi.pro endpoints on 21 December
2026 between 16:09 and 16:27 UTC and are kept in `inputs/`, because the
live answers change as the log grows:

| File | Source |
| --- | --- |
| `receipt.bin` | `GET https://sebbi.pro/entries/<entry_id>` (application/cose) |
| `scitt-keys.json` | `GET https://sebbi.pro/.well-known/scitt-keys` (a COSE_KeySet in CBOR) |
| `ots-1797030047.bin`, `ots-1797040858.bin` | `GET https://sebbi.pro/x/ots/proof?ts=<ts>`, the two anchor proofs named by the Time Machine |
| `walk-76148.json`, `walk-76181.json`, `walk-76221.json` | `GET https://sebbi.pro/x/walk/block?index=<n>` |
| `scan-76120-76221.txt`, `scan-retry.txt`, `scan-retry2.txt` | `POST https://sebbi.pro/x/timemachine/at` with `{"t":1797037740,"what":"record","ref":<n>}` for every chain block from 76120 to 76221: block, kind, sealed time, hash. The first pass hit the per-minute rate limit on 56 blocks (lines with `None`); the two retries cover them. |
| `sebbi-as-of-T-answers.json` | the attachment of the list message |
| `node-headers.txt` | the operator's own Bitcoin full node: `getblockhash <h>` and `getblockheader <hash> false` for 979731, 979742 and 979749 |

`case.json` names the entry, the four T, the tolerance, the chain blocks
of the registration record (76148) and of the MMR checkpoint after it
(76181), and the two anchors. The two block numbers come from the scan.

## Run

    python3 -I read_as_of_t.py case.json inputs report.txt answers.json

Both outputs are written by the reader with LF line endings. The run
gives the same bytes from this folder.

## Result

32 of 32 checks pass.

- The key set holds one Ed25519 key. The receipt is a COSE_Sign1 with
  alg EdDSA, the same kid, vds 3 (MMR) and a detached payload. Its one
  inclusion proof is for MMR index 11473, a leaf, with 13 path hashes and
  no ts-leaf-data.
- The leaf is H(0x00 || pos || H(ts-leaf-data) || entry_id), with
  pos = 11474 and empty ts-leaf-data. The path leads to the peak at MMR
  index 16382,
  `0653d10492afa10c6aa6b557101e04d2f190d7a370e045cf4aeff6df71f854de`,
  and the signature over that peak verifies with the published key.
  Changing one bit of the entry_id, a path hash, the protected header or
  the signature makes it fail.
- The three headers from the node hash to their block hashes and meet
  their own targets. 979731 has header time 2026-12-11T23:08:17Z.
- Anchor `ots-1797030047.bin` stamps
  `9e2a374c4484597348c9db99432756236cae9ab01cc6e9b0aa95403e90355373`,
  the audit hash of chain block 76221. Two paths reach the Merkle root of
  block 979731. Anchor `ots-1797040858.bin` stamps the hash the service
  gives for head 76355 and reaches blocks 979742 and 979749.
- From 979731, T - header time is -5897 s for T2, +7183 s for T3 and
  +7243 s for T4. T1 is before the registration record (21:16:56 by the
  service clock). The four verdicts are the service's: not_registered,
  undecidable, undecidable, held_at_T.

## Observations

1. **The receipt shows inclusion now, not at T.** Its peak closes 8192
   leaves of the log as it is today. A receipt for the same entry posted
   on the list on 20 December had 598 bytes and 11 path hashes; this one
   has 666 bytes and 13. It was reissued as the log grew. On its own it
   fixes no time.
2. **The link from the entry to the anchored head is not recomputable
   from public data.** The registration record (block 76148, 21:16:56),
   the MMR checkpoint after it (block 76181, 22:02:22) and the anchored
   head (block 76221, 22:59:27) all come back from the walk endpoint with
   `"payload": "withheld"`, `"withheld_reason": "not_on_public_list"` and
   `"server_recomputes": true`. Everything on either side of that link is
   checked here. The link itself, and so held_at_T at T4, rests on the
   service's word. For a third party to reach held_at_T offline, the
   evidence would need the MMR checkpoint committed by the anchored head
   and a consistency proof from that checkpoint to the state the receipt
   is against, or an inclusion proof against the checkpoint itself.
3. **Which record is the entry's is matched by time.** Block 76148 is the
   only SCITT_REGISTERED record at 21:16:56 in the scanned range, the
   time the answers file gives. Its payload is withheld, so the entry_id
   is not read from it.
4. **The receipt uses the current leaf format.** The implementation
   status section of the MMR profile (main at 4bfcd01, "last updated on
   29 November 2026") says sebbi.pro implements -00 and not yet the leaf
   value change made after it. This receipt verifies only with the
   current Leaf Values formula.

## Not checked

- That the entry_id is the data-hash of the Signed Statement as
  registered. The statement bytes were not fetched.
- The registration time, which is the service clock.
- That the tip of `ots-1797040858.bin` is chain block 76355, as the
  service says. That anchor is later than 979731 and does not decide any
  verdict.
- The chain's audit hashes, which only the service recomputes.
- The pending calendar attestations, and that the anchor transactions are
  in their blocks as the node lists them. The proofs' own Merkle paths
  reach the headers' Merkle roots.

## Files

- `read_as_of_t.py`: the reader.
- `case.json`: the case.
- `inputs/`: the fetched files and the node headers.
- `report.txt`, `answers.json`: the run's output.
- `SHA256SUMS`: digests of the files in this folder.
