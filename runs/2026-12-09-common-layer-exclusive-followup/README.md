# Exclusive-carriage follow-up vectors, read independently (9 December 2026)

## Target

- Repository: https://github.com/titan-capital-forensics/scitt-common-layer-interop
- Commit: `883263d2f6970d9fa8deb7246aeb8e4abc409259`
- File: `vectors/section_6_carrier_placement/carrier_placement_exclusive_followup.json`,
  8225 bytes, SHA-256
  `8ab90aa7f5d2a3edca42469ff84fc6322ae9004af311f209234b192f1bbc65ef`

Six signed statements written by the repository's maintainer for
Section 6 of draft-mih-scitt-common-layer-00, posted to the SCITT list:
https://mailarchive.ietf.org/arch/msg/scitt/QwMBdCAU4nWXg_ySc_m9zE7jQ7s/

The file sits in the same directory as two earlier vector files that
were contributed by the author of this run (see Contributions in the
top-level README). Those files are not the subject of this run.

## Method

`read_exclusive_followup.py` reads the JSON file as data. It uses the
Python standard library only: its own CBOR reader, its own check of the
deterministic encoding rules of RFC 8949, Section 4.2.1, its own
Sig_structure encoding (RFC 9052, Section 4.4, empty external_aad) and
its own Ed25519 verification (RFC 8032), self-tested on RFC 8032,
Section 7.1, test 1. The CBOR and Ed25519 code is the same code as in
`check_placement.py`, which the author of this run contributed to the
target repository earlier. No code from the target repository was run:
not the maintainer's checker, not the two verifiers, not the generator.

For each case the reader says what the signed bytes carry (a citation
in the protected header, in the unprotected header, in the payload),
checks the signature, works out the five reporting fields from those
facts and from the inputs given with the case, and compares them with
the expected fields in the file. It uses the result names of the file.
It also checks that the inputs given with each case (selected carrier,
payload state) are the ones it recorded for that case id: in two of the
cases a different selected carrier would give the same five fields.

The reader was tried against 1623 damaged copies of the file: each
byte of each statement changed in turn, statements cut short, each
expected field replaced, the given inputs changed, a case removed, and
the disclosed bytes, the artifact digests and the public key changed.
Every copy was refused by at least one check other than the file
digest, and none made the reader stop with an error. The script for
that test is not published here.

## Run

    git -c core.autocrlf=false clone https://github.com/titan-capital-forensics/scitt-common-layer-interop.git
    git -C scitt-common-layer-interop checkout 883263d2f6970d9fa8deb7246aeb8e4abc409259
    python3 -I read_exclusive_followup.py scitt-common-layer-interop/vectors/section_6_carrier_placement/carrier_placement_exclusive_followup.json output.txt

The reader writes `output.txt` itself, with LF line endings. The file
here was produced on the operator's Windows machine and is
byte-identical to the output of the same command on Linux.

## Result

97 of 97 checks pass.

What the bytes carry, case by case (A and B are the two artifact
digests published in the file). The file gives no short labels per
case; in file order the six are C7, C8 and C8a to C8d in the
maintainer's naming.

| Case id | Protected header | Unprotected header | Payload |
|---|---|---|---|
| selected_payload_inspected_and_citation_matches | no citation | no citation | attached, cites A |
| dual_carrier_same_citation_under_exclusive_carriage | cites A | no citation | attached, cites A |
| selected_payload_match_with_tampered_unprotected_header | no citation | cites B | attached, cites A |
| dual_carrier_conflicting_citations_under_exclusive_carriage | cites A | no citation | attached, cites B |
| noncanonical_cbor_carrier_rejected_strict | no citation | no citation | attached, cites A, first map key written as `18 01` |
| section13_protected_ref_visible_payload_withheld | cites A | no citation | detached; the disclosed bytes carry no citation |

- All six signatures verify under the published test-only key: five over
  the attached payload, one over the disclosed detached bytes.
- In all six cases the five expected fields are the ones the reader
  derives from the bytes and the given inputs.
- Controls: one bit changed in a signed citation breaks the signature
  (payload and protected header); the unprotected citation is outside
  the signature; the non-deterministic payload, with its first map key
  written in the shortest form, is byte-for-byte the payload of the
  first case, and the signature is over the bytes as sent.

## Observations

1. `NONCONFORMING_DUPLICATE_CARRIAGE` is the expected value both where
   the two carriers cite the same digest and where they cite different
   digests. The second is not a duplicate. The five expected fields of
   these two cases are identical, so the fields alone do not tell a
   conflict from a repeat.
2. The expected values of `noncanonical_cbor_carrier_rejected_strict`
   follow only if an attached payload must be in deterministic form.
   The payload there is well-formed CBOR and its signature verifies.
   The `profile_for_these_cases` block of the file does not state that
   rule. The reader applies it because the expected values need it,
   and says so in its output.

## Not checked

- The maintainer's checker (`check_exclusive_followup.py`), the Python
  and Rust verifiers and the generator in the target repository. The
  statement bytes were not regenerated.
- Whether these six cases are the right set, and whether the result
  names are the right names. Section 6 of the draft does not define
  them.
- The private-use header label -70003 stands in for a label that has
  no permanent assignment; nothing here says what that label will be.
- The other files of the commit.
