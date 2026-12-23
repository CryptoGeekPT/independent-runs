# Tree size and Merkle proofs: two checks for the CCF profile Last Call (23 December 2026)

## Target

The IETF Last Call on draft-ietf-scitt-receipts-ccf-profile-08. On
22 December 2026 Konrad Gruszka proposed, on the last-call and SCITT
lists, one sentence for the end of the paragraph of Section 3 that
mentions a tree of size 1:

> A Verifier that needs the tree size, for example to derive the leaf
> index from the path, relies on a source that it trusts independently
> of the receipt and that binds the size to the root recomputed from the
> proof (this document defines neither the source nor the derivation).

Two data points were given in the thread:

- Konrad Gruszka: of the 2080 (tree size, leaf index) pairs in trees of
  sizes 1 to 64, 714 have left-or-right flags that another size up to
  255 matches at a different index.
- Staford Titus Selvaraj, citing a check by Laurent Lemonnier of
  21 December: an RFC 9162 consistency proof from size 76188 to size
  91229 also verifies, with the same proof and roots, for any claimed
  newer size from 81921 to 98304.

This run recomputes both.

## Method

`check_tree_size.py` uses the Python standard library only. It was
written from the Merkle Tree Shape and the inclusion proof verification
of the -08 text (Part A) and from RFC 9162, Section 2.1.4.2 (Part B).
No code from the thread's authors was executed.

Part A needs no input. For every tree size from 1 to 64 it builds a
tree, takes the path of every leaf, checks that the path folds to the
root as the -08 verification algorithm does, and records the
left-or-right flags. It then counts the pairs whose flags also fit a
different index in a tree of another size up to 255.

Part B reads one input, in `inputs/`:

| File | Source |
| --- | --- |
| `consistency-proof-76188-91229.json` | Laurent-Lemonnier/dps-scitt-decision-layer at 9079c5e6c0fa05b1d8b036765e19fbc5be188fde, `interop/point-in-time-consistency/` |

It verifies the proof for the claimed pair, then tries every newer size
from 76189 to 1048576 with the older size fixed, and every older size
from 1 to 91228 with the newer size fixed.

## Run

    python3 -I check_tree_size.py inputs/consistency-proof-76188-91229.json report.txt

The report is written by the script with LF line endings. The run takes
about 15 seconds and gives the same bytes from this folder.

## Result

All checks pass, and both numbers are the ones given in the thread.

- **Inclusion.** There are 2080 pairs in trees of sizes 1 to 64. For
  714 of them the same flags fit a different index in another tree of
  size up to 255.
- **Consistency.** The proof verifies for (76188, 91229). With the older
  size fixed, the same proof and roots verify for 16384 newer sizes,
  81921 to 98304, and for no other size up to 1048576. With the newer
  size fixed, the only older size that verifies is 76188. One bit
  changed in a proof hash or in either root is rejected.

## Observations

1. The flags of an inclusion proof almost never fix the tree size: for
   2078 of the 2080 pairs, some index in another tree of size up to 255
   has the same flags. The 714 are the pairs where the index differs
   too.
2. The consistency proof fixes the older size and leaves the newer one
   open over a range. In the CCF profile the receipt signature covers
   only the newer root (Section 7.3 of -08), so a size has to come from
   a source outside the receipt, which is what the proposed sentence
   says for inclusion and Section 7.3 already says for consistency.
3. For the base format, the same gap is recorded in RFC 9942 errata
   9316 (inclusion receipts) and 9317 (consistency receipts).

## Not checked

- Part B uses an RFC 9162 proof, with RFC 9162 node prefixes. It is not
  a CCF consistency proof, which has another format and carries no
  sizes. The point about sizes is the same; the bytes are not.
- Where the two roots come from. The older root is the one anchored in
  Bitcoin block 979731 that the run of 21 December checked; the newer
  root is as given in the input file.
- Sizes above 1048576 in Part B, and trees above 64 or other sizes
  above 255 in Part A.

## Files

- `check_tree_size.py`: the two checks.
- `inputs/`: the consistency proof.
- `report.txt`: the output.
- `SHA256SUMS`: digests of the files in this folder.
