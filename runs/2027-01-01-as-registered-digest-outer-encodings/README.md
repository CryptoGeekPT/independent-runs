# As-registered digest: outer encodings of one statement (1 January 2027)

## Target

A digest rule for Signed Statements is under discussion on the SCITT
list, in the thread "Need an addition to SCRPAI to retrieve a
Transparent Statement": keep tag 18, write the unprotected header as the
single byte a0, and take the SHA-256. From the bytes a service
registered, that is meant to give the digest its Receipt commits to. The
proposed answer to Open Issue 9 of draft-mih-scitt-common-layer-00 uses
the same encoding of the unprotected header.

This run asks from which other bytes the rule gives the same digest. It
takes one public test statement and builds twelve outer encodings of the
same signed content: the unprotected header, the lengths, the tag and
the array head vary, and the protected header, payload and signature do
not.

I sent two of these cases to the thread on 1 January 2027. The message
is quoted in full in
https://mailarchive.ietf.org/arch/msg/scitt/BB_QwydYgWLa4YYUh-xzwv0XLCg/
and it has one error, corrected below. Staford Titus Selvaraj wrote that
he plans to use the cases as test vectors for a verifier
(https://mailarchive.ietf.org/arch/msg/scitt/iO5GB5hYxzuDS3eeq-Eak1wF2WU/).

## Method

`length_cases.py` uses the Python standard library only. It was written
from RFC 8949 (heads, definite and indefinite lengths), RFC 9052
(COSE_Sign1 and Sig_structure) and RFC 8032 (Ed25519). The Ed25519
functions are those of the reader of the run of 30 December. Nothing is
fetched by the reader and no service was contacted.

Input, in `inputs/`:

| File | Source |
| --- | --- |
| `composition-vectors.json` | `composition/composition-vectors.json` of https://github.com/justrightdecorators-ops/scitt-statement-references at commit 0f589226fce9be4dc9ad1f2d9c52eeb20c544079 (BSD 3-Clause, Justin Antony Dobson). Only Statement A is used: 181 bytes, signed with a published test key. No code from that repository was executed |
| `composition-vectors.LICENSE` | the `LICENSE` file of the same repository at the same commit |

Statement A is `d2 84`, a protected header of 91 bytes with head
`58 5b`, the unprotected header `a0`, a payload of 18 bytes with head
`52`, and a signature of 64 bytes with head `58 40`.

The twelve cases:

| Case | Change from Statement A | Bytes |
| --- | --- | --- |
| c01 | none | 181 |
| c02 | unprotected header with one entry, `a1 04 44 64 65 6d 6f` | 187 |
| c03 | unprotected header as an empty map with a one-byte length, `b8 00` | 182 |
| c04 | unprotected header as an empty indefinite-length map, `bf ff` | 182 |
| c05 | payload head `58 12` instead of `52` | 182 |
| c06 | array head `98 04` instead of `84` | 182 |
| c07 | protected header head `59 00 5b` instead of `58 5b` | 182 |
| c08 | signature head `59 00 40` instead of `58 40` | 182 |
| c09 | tag 18 as `d8 12` instead of `d2` | 182 |
| c10 | no tag | 180 |
| c11 | indefinite-length array, `9f ... ff` instead of `84` | 182 |
| c12 | c02 and c05 together | 188 |

Three digests are computed for each case:

- `sha256_raw`: of the bytes as they stand.
- `sha256_header_a0`: with the byte span of the unprotected header
  replaced by `a0` and every other byte kept. This is the rule as
  written above, applied without decoding and re-encoding the rest.
- `sha256_shortest`: of `d2 84`, each of the three byte strings with its
  shortest head, and the unprotected header `a0`.

## Run

    python3 -I length_cases.py case.json inputs vectors.json report.txt

The run writes `vectors.json` and `report.txt` with LF line endings and
gives the same bytes from this folder. `vectors.json` holds the bytes of
each case in hex and its three digests.

## Result

63 of 63 checks pass.

- **Same signed content.** The twelve encodings carry the same protected
  header, payload and signature. The SHA-256 of the Sig_structure is
  `f3d6d7863064394ca7ee6b7a3e9723803cc4a58588c9b6104135476011440bdb` for
  each, the value the source file lists, and the Ed25519 signature
  verifies in each with the key in the cnf claim.
- **Header rule.** `sha256_header_a0` is the digest of Statement A,
  `81e2f732842f818ad39f569fe4c44a99b7ce2c03c45a8ae817ddcee77c10afe4`,
  in 4 of 12 cases: c01 to c04, where only the unprotected header
  differs. In c05 to c12 it is another value, a different one for each
  change (c12 gives the value of c05).
- **Shortest form.** `sha256_shortest` is the digest of Statement A in
  12 of 12 cases.
- **Pinned values.** The raw digest of c02 and the two digests of my
  message (c05 and c06 under the header rule) were fixed in `case.json`
  before the run and are reproduced.
- **Controls.** One bit changed in the payload of c05 makes the
  signature fail, and c05 without its last byte is refused.

## Observations

1. **Replacing the unprotected header is enough when the rest of the
   outer encoding is already the shortest.** That covers a non-empty
   header and the two longer encodings of an empty map, because the
   whole span of the header is replaced.
2. **It is not enough when something outside that header is longer than
   needed.** A length head with more bytes than needed, tag 18 written
   as `d8 12`, a missing tag or an indefinite-length array each give
   another digest, with the same signed content and a signature that
   still verifies.
3. **A text that defines this digest has to settle those inputs.**
   Either the service rewrites the outer form to the shortest before it
   computes the digest, or it refuses the statement. In Konrad Gruszka's
   runs of a local microsoft/scitt-ccf-ledger the registered bytes were
   recovered from the client's copy by emptying the unprotected map and
   using the shortest length for each outer byte string
   (https://mailarchive.ietf.org/arch/msg/scitt/-Yzn4Va8MbPuQEfAaF-6cDsXCtE/).

## What this run does not show

- **What any Transparency Service does with these inputs.** None of the
  twelve was submitted anywhere. Whether a service accepts, rewrites or
  refuses c03 to c12 is not measured here.
- **What other decoders accept.** The reader of this run accepts the
  longer forms. A stricter decoder may refuse some of them.
- **Encodings inside the signed content.** The bytes of the protected
  header and of the payload are signed and are not varied.
- Other statements and other algorithms. This is one statement, signed
  with Ed25519.

## Correction to my message of 1 January

The message describes the payload case as the head "58 13 instead of
53". That is wrong. The payload of Statement A is 18 bytes, its head is
`52`, and the longer form is `58 12`. The digest in the message,
`f9eadf03eedbe373495a3c34edd269a60d7136dc4678e26b251dc6de9b3469e0`, is
right: it is `sha256_header_a0` of c05 as built here. The array head
case, `98 04`, is as the message describes it.

## Files

- `length_cases.py`: the reader.
- `case.json`: the source, the pinned values and the expected count.
- `inputs/`: the input file and its licence, listed above.
- `vectors.json`: the twelve cases, with bytes and digests.
- `report.txt`: the run's output.
- `SHA256SUMS`: digests of the files in this folder.
