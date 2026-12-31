# Statement resources of one sebbi.pro entry (30 December 2026)

## Target

On 30 December 2026 Justin Dobson wrote on the SCITT list that the
sebbi.pro Transparency Service serves two resources beside the standard
`GET /entries/{id}` (the Resolve Receipt resource of RFC 10103):
`GET /entries/{id}/statement` for the Signed Statement and
`GET /entries/{id}/transparent` for the Transparent Statement with the
Receipt attached
(https://mailarchive.ietf.org/arch/msg/scitt/GFgZ9xLyp3s_fAcFsJLQP9mr7zM/).

This run reads both resources for one entry and asks two things. Are the
bytes of the statement resource the Signed Statement as registered, that
is, the bytes whose SHA-256 is the entry-digest the Receipt commits to?
And is the Transparent Statement that same encoding with the Receipt
added under label 394 and no other byte changed?

- entry_id `0e84311ff8cb7a768322fc09970272a10de15e53735ca77840682218cb163665`

It is the entry of the point-in-time exercise, read before in
[2026-12-21-as-of-t-sebbi-entry-0e84311f-corrected](../2026-12-21-as-of-t-sebbi-entry-0e84311f-corrected/).

## Method

`read_statement_endpoints.py` uses the Python standard library only. It
was written from RFC 9052 (COSE_Sign1 and Sig_structure), RFC 9943
(Section 6.3: the unprotected header is an empty map before inclusion;
Section 7: a Transparent Statement carries Receipts under label 394 in
the unprotected header), the COSE receipts MMR profile
(draft-ietf-scitt-receipts-mmr-profile: Leaf Values, inclusion proofs,
hash_pospair64), RFC 8032 (Ed25519) and RFC 8949 (CBOR). The Ed25519 and
MMR functions are those of the reader of the run of 21 December. No code
published by the service was executed.

The comparison is on bytes. The reader finds the byte span of each of
the four items of the COSE_Sign1 without re-encoding anything, replaces
the span of the unprotected header of the Transparent Statement with the
single byte `a0`, keeps every other byte, and compares the result with
the bytes of the statement resource.

Inputs, in `inputs/`, fetched with four anonymous GET requests, with a
pause of two seconds between them, starting at 2026-12-30T23:32:38Z. The
three entry resources were asked with `Accept: application/cose`.

| File | Source |
| --- | --- |
| `statement.cose` | `GET https://sebbi.pro/entries/<entry_id>/statement` |
| `transparent.cose` | `GET https://sebbi.pro/entries/<entry_id>/transparent` |
| `receipt.cose` | `GET https://sebbi.pro/entries/<entry_id>` |
| `scitt-keys.cbor` | `GET https://sebbi.pro/.well-known/scitt-keys` (a COSE_KeySet in CBOR) |
| `*.headers` | four lines of the response headers of each request, as received: the status line, content-type, date and content-length. The other header lines are not used by any check and are not kept here |
| `fetched-utc.txt` | the operator's clock before the first request |
| `prior-anchored-receipt.json` | the service's anchored receipt for the entry, issued 2026-12-20T17:14:23Z; the same file as `inputs/anchored-receipt.json` in the run of 21 December |

## Run

    python3 -I read_statement_endpoints.py case.json inputs report.txt

The report is written by the reader with LF line endings. The run gives
the same bytes from this folder.

## Result

31 of 31 checks pass.

- **Responses.** The three entry resources answer 200 with content-type
  application/cose.
- **Key.** The key set holds one Ed25519 key, the same public key as in
  the anchored receipt of 20 December.
- **Statement resource.** 1170 bytes: a COSE_Sign1 with tag head `d2`,
  array head `84` and the unprotected header as the single byte `a0`.
  Its SHA-256 is the entry_id in the path. They are the same bytes as
  the statement in the anchored receipt of 20 December.
- **Receipt.** 666 bytes, for MMR index 11473, with 13 path hashes and
  the peak at MMR index 16382 (8192 leaves). It verifies with the
  published key against the leaf
  H(0x00 || pos || H(ts-leaf-data) || entry_id) with empty ts-leaf-data,
  `84f733fdba2a80ebf1939f86d2298b7c223295e20e4da87d70df041e8bb1fb1a`,
  the leaf of 21 December.
- **Transparent resource.** 1843 bytes. Tag head, array head, protected
  header, payload and signature are the same bytes as in the statement
  resource. The unprotected header is a map of 674 bytes with label 394
  alone, holding an array of one byte string: the 666 bytes of the
  receipt above. With that map replaced by `a0` and every other byte
  kept, the bytes are those of the statement resource, and their SHA-256
  is the entry_id.
- **Controls.** One bit changed in the protected header, or the tag
  rewritten in its two-byte form `d8 12`, makes the comparison fail.

## Observations

1. **For this entry the statement resource serves the registered
   encoding.** The SHA-256 of its bytes is the entry-digest in the leaf
   the Receipt commits to.
2. **The Transparent Statement keeps that encoding.** A verifier that
   holds only the Transparent Statement recovers the entry-digest by
   replacing the unprotected header with `a0`, without decoding and
   re-encoding the rest.
3. **Nothing is added but the Receipt, in shortest form.** 674 = 1 (map
   head) + 3 (label 394) + 1 (array head) + 3 (byte string head) + 666,
   and 1170 - 1 + 674 = 1843. So a client that holds the registered
   bytes and adds the Receipt from `GET /entries/<entry_id>` as one byte
   string, in an array of one item under label 394, gets the same 1843
   bytes as the transparent resource returns.
4. **The Receipt has not changed since 21 December.** `receipt.cose`
   has the same SHA-256 as `receipt.bin` in the run of 21 December.

## What this run does not show

- **Whether registration changes the bytes.** The bytes the Issuer
  submitted are not public. The registered form of this entry already
  has an empty unprotected header and a one-byte tag head, so the run
  does not show what the service does with a statement submitted with a
  non-empty unprotected header or with another outer encoding. That is
  the case measured on another ledger in
  draft-gruszka-scitt-statement-identification-05, Sections 5.4 and 11.
- Other entries. This is one entry, read once.

## Not checked

- The Issuer's signature on the statement.
- The anchoring of the entry; the run of 21 December covers it.

## Files

- `read_statement_endpoints.py`: the reader.
- `case.json`: the case.
- `inputs/`: the input files listed above.
- `report.txt`: the run's output.
- `SHA256SUMS`: digests of the files in this folder.
