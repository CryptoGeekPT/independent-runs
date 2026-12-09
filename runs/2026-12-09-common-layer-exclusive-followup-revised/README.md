# Exclusive-carriage follow-up vectors after revision, read independently (9 December 2026)

## Target

- Repository: https://github.com/titan-capital-forensics/scitt-common-layer-interop
- Commit: `4f47d2910f623a62699387a117d610c273dff8b0`
- File: `vectors/section_6_carrier_placement/carrier_placement_exclusive_followup.json`,
  8500 bytes, SHA-256
  `b2fc0e692bf3a6b29a8e0eca93bd321636bf5996e114c49c2b4e1936198f8716`

This is a second reading. The first one, of the same file at commit
883263d, is in `runs/2026-12-09-common-layer-exclusive-followup/` and
ended with two observations. The maintainer revised the file after
them and posted the new commit and digest to the SCITT list on
9 December 2026.

## What changed in the file between 883263d and 4f47d29

Compared as parsed JSON, three things and nothing else:

- `whole_statement_carriage` of
  `dual_carrier_conflicting_citations_under_exclusive_carriage` went
  from `NONCONFORMING_DUPLICATE_CARRIAGE` to
  `NONCONFORMING_CONFLICTING_CARRIAGE`.
- `profile_for_these_cases` gained `deterministic_cbor_payloads: true`.
- `profile_for_these_cases` gained a note for that field.

The six signed statements are byte for byte the ones read at 883263d.
The reader checks that against six digests taken in the first reading.

## Method

Same reader as in the first run, with these changes: the pinned file
digest; the carriage value for two carriers that cite different
digests; one check that the profile block states the deterministic
form rule; one check per case that the statement bytes are the ones
read before; and the closing notes. Python standard library only. No code from the target
repository was run: not the maintainer's checker, not the two
verifiers, not the generator.

The reader was tried against 1623 damaged copies of the file, built as
in the first run. Every copy was refused by at least one check other
than the file digest, and none made the reader stop with an error. The
script for that test is not published here.

## Run

    git -c core.autocrlf=false clone https://github.com/titan-capital-forensics/scitt-common-layer-interop.git
    git -C scitt-common-layer-interop checkout 4f47d2910f623a62699387a117d610c273dff8b0
    python3 -I read_exclusive_followup.py scitt-common-layer-interop/vectors/section_6_carrier_placement/carrier_placement_exclusive_followup.json output.txt

The reader writes `output.txt` itself, with LF line endings. The file
here was produced on the operator's Windows machine and is
byte-identical to the output of the same command on Linux.

## Result

104 of 104 checks pass.

- All six signatures verify under the published test-only key.
- In all six cases the five expected fields are the ones the reader
  derives from the bytes and the given inputs.
- The two observations of the first run are answered: the same-digest
  case and the conflicting-digest case now have different expected
  values, and the profile block states the rule that the non-canonical
  case rests on.
- Run on the file at 883263d, this reader fails three checks and no
  others: the file digest, the profile rule, and the carriage value of
  the conflicting-digest case.

## Notes

- The profile note cites RFC 8949, Section 4.2. The reader checks the
  core requirements of Section 4.2.1 (shortest-form arguments, definite
  lengths, map keys in bytewise order of their encodings).

## Not checked

- The maintainer's checker, the Python and Rust verifiers and the
  generator at 4f47d29. The statement bytes were not regenerated.
- Whether the result names are the right names. Section 6 of the draft
  does not define them.
- The other files of the commit.
