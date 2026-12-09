# Exclusive-carriage follow-up vectors at 4f47d29, corrected reading (9 December 2026)

## Correction

This run corrects one check of the two earlier runs of the same day:

- `runs/2026-12-09-common-layer-exclusive-followup/` (file at 883263d)
- `runs/2026-12-09-common-layer-exclusive-followup-revised/` (file at 4f47d29)

Both printed PASS for "outer encoding and protected header in
deterministic form" in `noncanonical_cbor_carrier_rejected_strict`.
That was wrong. The statement begins `d8 12`: its tag 18 is written in
a two-byte head, which is not the shortest form (`d2`). The reader's
check of RFC 8949, Section 4.2.1 found the problem in the tag's head
and then dropped it, keeping only the problems of the tagged item.
The gap was pointed out by another independent reader of the same file.

The earlier runs are left as they were, with their timestamps. Their
other results stand: the payload checks, the signatures and the five
expected fields do not depend on the outer tag. The other five
statements begin `d2` and are not affected.

## Target

- Repository: https://github.com/titan-capital-forensics/scitt-common-layer-interop
- Commit: `4f47d2910f623a62699387a117d610c273dff8b0`
- File: `vectors/section_6_carrier_placement/carrier_placement_exclusive_followup.json`,
  8500 bytes, SHA-256
  `b2fc0e692bf3a6b29a8e0eca93bd321636bf5996e114c49c2b4e1936198f8716`

## Method

Same reader as in the `-revised` run, with two changes: the tag head is
now kept in the deterministic form check, and the outer encoding of
each statement is compared with a recorded list of deviations per case
id (one: the two-byte tag head of the non-canonical case). Python
standard library only. No code from the target repository was run.

The reader was tried against 1623 damaged copies of the file, built as
in the earlier runs, and against the two statements with their tag
heads rewritten (`d2` to `d8 12` and back). Every copy was refused by at
least one check other than the file digest, and none made the reader
stop with an error.

## Run

    git -c core.autocrlf=false clone https://github.com/titan-capital-forensics/scitt-common-layer-interop.git
    git -C scitt-common-layer-interop checkout 4f47d2910f623a62699387a117d610c273dff8b0
    python3 -I read_exclusive_followup.py scitt-common-layer-interop/vectors/section_6_carrier_placement/carrier_placement_exclusive_followup.json output.txt

The file here was produced on the operator's Windows machine and is
byte-identical to the output of the same command on Linux.

## Result

104 of 104 checks pass, with the outer encoding of the non-canonical
case now reported as not in deterministic form.

## Notes

- In `noncanonical_cbor_carrier_rejected_strict` both the payload (map
  key 1 written `18 01`) and the outer tag (`d8 12`) use a longer head
  than needed. The profile rule `deterministic_cbor_payloads` covers
  the payload only; it says nothing about the outer tag, and the
  expected fields do not depend on it.

## Not checked

- The maintainer's checker, the Python and Rust verifiers and the
  generator at 4f47d29.
- Whether the result names are the right names.
- The other files of the commit.
