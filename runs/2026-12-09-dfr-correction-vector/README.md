# DFR correction vector, read against the live register (9 December 2026)

## Target

- Repository: https://github.com/data-fidelity-register/spec
- Commit: `389024d9b89cc80881ab01c908c4fcf973c42a2e`
- File: `conformance/correction-vectors.json`, 2356 bytes, SHA-256
  `b75181ec863c41a2a21881877625c12eaa05dc2ca49e84732d5478959d86528f`

The vector describes a correction on a published register: one entry
in two forms, before and after its cited source URL was corrected,
with both entry seals, the commitments of the two releases and the
link from the successor to its predecessor.

The two releases were fetched from the register on 9 December 2026 at
16:36:45 UTC and are not copied here:

| Release | File | Bytes | SHA-256 |
|---|---|---|---|
| OpenClassrooms-2026-09-27-74FFA2 | release.json | 2164 | 6f37e4b580366095c8cb3e1b78b6a0d4b84dc1cca2b1f1fb65fc7661aa920837 |
| OpenClassrooms-2026-09-27-74FFA2 | ledger.json | 411514 | a03ce155fdbca581a8b51f6b1505732a4088c6f118128e58ec015be82edd499e |
| OpenClassrooms-2026-09-27-A747A5 | release.json | 2164 | 58b20a294f1b4511725e9b1f06e9cbbdc9beecf22462c1cf0794a8499684eedc |
| OpenClassrooms-2026-09-27-A747A5 | ledger.json | 411605 | d739baffc2f3f20bddf53c4f7eab9c594c67b75057af80ca86336ad11f9c7661 |

from `https://dfr.openclassrooms.edu/releases/<release id>/`.

## Method

`read_correction.py` uses the Python standard library only and does no
network access. It reads the vector file, the Merkle vectors of the
same repository and the four fetched files as data. Nothing from the
specification repository or from the reference verifier was run.

It has its own entry seal (SHA-256 over the six sealed fields, keys in
alphabetical order, compact separators, raw UTF-8, literal null) and
its own RFC 6962 Merkle Tree Hash, with the leaf rule of the
specification's v0.2.2 revision, Section 4: each leaf input is the seal
as a 64-character lowercase hex string, seals sorted byte-wise,
duplicates kept. The Merkle code is first tried on the nine vectors of
`conformance/merkle-vectors.json` at the same commit (18480 bytes,
SHA-256
`f36b540136267025c31cafbfb9b9bb9ae740e084799b5925b7efb2851ef37328`).

Before the run the reader was tried on a made-up register of the same
shape, damaged in twelve ways (a value changed, a seal replaced, an
entry removed or duplicated, a second change of facts, a sentinel seal,
ledger bytes changed, the successor replaced by a copy of its
predecessor, and others). Each was reported by at least one failed
check. That script and the made-up register are not published here.

## Run

On Windows the repository cannot be checked out whole, because one file
name at its root ends in a space. The commands take the two vector
files only.

    git clone --no-checkout -c core.autocrlf=false https://github.com/data-fidelity-register/spec.git
    git -C spec checkout 389024d9b89cc80881ab01c908c4fcf973c42a2e -- conformance/correction-vectors.json conformance/merkle-vectors.json
    mkdir before after
    curl -sS -f -L -o before/release.json https://dfr.openclassrooms.edu/releases/OpenClassrooms-2026-09-27-74FFA2/release.json
    curl -sS -f -L -o before/ledger.json https://dfr.openclassrooms.edu/releases/OpenClassrooms-2026-09-27-74FFA2/ledger.json
    curl -sS -f -L -o after/release.json https://dfr.openclassrooms.edu/releases/OpenClassrooms-2026-09-27-A747A5/release.json
    curl -sS -f -L -o after/ledger.json https://dfr.openclassrooms.edu/releases/OpenClassrooms-2026-09-27-A747A5/ledger.json
    python3 -I read_correction.py spec/conformance/correction-vectors.json spec/conformance/merkle-vectors.json before after output.txt

The reader writes `output.txt` itself, with LF line endings. The file
here was produced on the operator's Windows machine.

## Result

35 of 35 checks pass.

- Both seals in the vector recompute from the six fields. The two
  forms differ in `source_url` only, by one added character.
- In each release, `ledger.json` has the SHA-256 that `release.json`
  lists for it, has 642 entries, and every one of the 642 seals
  recomputes from its entry.
- The RFC 6962 root over the 642 sorted seals is the release commitment
  in both releases: `63003a1b...e59a` and `89d2e6a6...9a11`, as in the
  vector. The successor names the predecessor's commitment.
- The four membership expectations hold: the old seal is in the first
  release and not in the second, the new seal the other way round.
- 91 seals left and 91 entered, as the vector says. Each entry that
  left pairs with one that entered with the same label, value, unit,
  period and context, and in all 91 pairs the source URL changed in the
  same way, by the same added character.
- The two roots differ, so the change class is `facts`, as the vector
  says.
- The SHA-256 of the corrected entry's bytes as served in `ledger.json`
  is `4aa85347...4d11`, which is not its seal.

## Observations

1. The vector file does not say where the register is served. The field
   `before_release_still_served` is a path without a host. The host
   used here was found outside the file; `ledger.openclassrooms.com`
   redirects to it.
2. From the vector file alone a reader can recompute the two seals and
   nothing else. The two commitments and the four membership
   expectations need the two `ledger.json` files, and the vector does
   not carry their digests.
3. Both releases have 642 distinct seals, so this vector does not
   exercise the rule that duplicate seals are kept.

## Not checked

- The signature over each release, the Rekor entries, `release_digest`
  and the other file hashes listed in `release.json`.
- That the host belongs to the publisher named in the release id.
- The other releases of the register, and the register's index.
- The reference verifier.
- What "as served" means for one entry is this reader's choice: the
  bytes of the entry's JSON object as they stand in `ledger.json`.
