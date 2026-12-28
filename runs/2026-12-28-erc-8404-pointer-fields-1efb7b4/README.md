# ERC-8404 | Pointer fields in the profile manifest

An independent normative derivation for pipavlo82/recomputable-verification-receipts#22.
Candidate v1.0, 28 December 2026.

**At [1efb7b4][head], Python and Bun agree with the derivation in all eight
cases.** Both reject U+2028 at step 1. U+0085 passes the two patterns.
With the original receipt digest the run stops at step 2. With the updated
digest it stops at step 4. In all cases both adapters report
`evaluationPerformed = false`.

| Revision | Fields matching the derivation | Reports matching all four fields | Python and Bun stdout pairs identical in bytes |
| --- | ---: | ---: | ---: |
| [1efb7b4][head], requested check | 64/64 | 16/16 | 8/8 |
| [6c0f91d][parent], additional control | 54/64 | 12/16 | 4/8 |

## Request and pins

On 28 December 2026, pipavlo82 asked in a public comment on
pipavlo82/recomputable-verification-receipts#22 for the first stopping
step, disposition, reason and evaluation count for two pointer fields.
The request also covered a separate rerun of the Python and Bun baseline.

| Material | Pin |
| --- | --- |
| [Conformance folder][folder] in pipavlo82/recomputable-verification-receipts | `1efb7b40c8283ca3810de03438df1db100c8700e` |
| [ERC-8404 procedure][steps] in ethereum/ERCs | `1325d22d77de61030c2a4b7fe26a7b74c286486a` |
| [Trusted manifest schema][schema], SHA-256 | `148afeb484d3866c1caae82e574182c1b748dd461dfaeb1d8095ecf4905690c1` |
| [Report contract][report], rvr.ordered.observation version 1, SHA-256 | `4ab71003386571e9cdc5b1cdf2e9010f7fc63b5f6df68c4e6478643e3a5be05d` |
| Original canonical manifest, 3659 bytes, SHA-256 | `5851d0dc41a18c5d6c570f79b5f95bdcfc7632883d65378a38fbac81a529fea1` |

## Method and exposure

The [author's README at L37][exposure] asks reviewers to disclose prior
exposure to fixture expectations. The input archive includes that passage
in `trust/author-readme-excerpts.md`. This check was **partially blind**.

- Before derivation, I read the request. It said that the change aligns
  Python with ECMAScript line terminators and that the ten new tests cover
  one field per pattern.
- To assemble the inputs I read the [diff at 1efb7b4][head]. It showed the
  expected results for two neighbouring fields,
  `canonicalResultContract.outcomeProjection` and
  `canonicalResultContract.schemaPointer`. I had seen those expectations.
  The input archive excluded them, the adapters, the tests, the expected
  reports and `package/vectors.json`.
- [NOTES.md](NOTES.md) covers the derivation step only. Its account of
  access applies to work from the prepared archive. The exposure above
  occurred before that work. The notes also record earlier ERC-8404 work.

**Order of events.** The derivation was frozen on 2026-12-28 at 17:49:38Z,
before any baseline or adapter run for this check. Both revisions were
run later that day. The frozen archive had SHA-256
`ce5f04c080efb23e5bde672dc423c9873c5f6fe3716035c331605b3e57297a14`.
The original `derive.py`, `NOTES.md` and [derivation.json](derivation.json)
remain unchanged. The 2507 bytes of `derivation.json` have SHA-256
`b1f256976a122dceaa394f6ea1d9394b3c76c413bc6e5e0928161e4cb690d34d`.

## Frozen decisions

Each case starts from [alpha.json][alpha] and the same [local trust
settings][trust]. Each modified manifest inserts one scalar C in one
segment. All other package files, the candidate and the original result
stay fixed.

| Field in the tables | Full name | Original | Modified |
| --- | --- | --- | --- |
| Projection | `canonicalResultContract.reasonCodeProjection` | `/reasonCode` | `/reason` + C + `Code` |
| Evidence | `evidenceSetContract.schemaPointer` | `#/$defs/evidenceSet` | `#/$defs/evidence` + C + `Set` |

Run A keeps `receipt.verificationProfileDigest`. Run B sets it to the
SHA-256 of the modified canonical manifest. The two runs share the same
manifest. The [canonical byte rules][bytes] encode both scalars literally.
The derivation checks the original anchor and the exact byte insertion.

| Cases | Field | Scalar | Canonical bytes | Manifest SHA-256 |
| --- | --- | --- | ---: | --- |
| c01, c02 | Projection | U+2028 | 3662 | `bcd0566918af9e4db61eaf0cc54a01deb29502614f1501b51c2c7f9020ce1342` |
| c03, c04 | Projection | U+0085 | 3661 | `10dc590ecc52dac753451e8aafa1bbc78b49d98daeea3c910625006bb7e304f6` |
| c05, c06 | Evidence | U+2028 | 3662 | `50d8c3209fb3fdd0b5928c55d269cf48480271e7539eacb4cbbd0ad4a7eaf1bb` |
| c07, c08 | Evidence | U+0085 | 3661 | `aad9d931f4c535e93a094f9dfb54cd6426d3e857fa008500c630737181a18763` |

| Case | Field | Scalar | Run | Step | Disposition | Reason | Derived calls |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| c01 | Projection | U+2028 | A | 1 | GATE_REJECTED | PROFILE_SCHEMA_INVALID | 0 |
| c02 | Projection | U+2028 | B | 1 | GATE_REJECTED | PROFILE_SCHEMA_INVALID | 0 |
| c03 | Projection | U+0085 | A | 2 | GATE_REJECTED | SELECTED_PROFILE_DIGEST_MISMATCH | 0 |
| c04 | Projection | U+0085 | B | 4 | CANNOT_RECOMPUTE | PROFILE_UNSUPPORTED | 0 |
| c05 | Evidence | U+2028 | A | 1 | GATE_REJECTED | PROFILE_SCHEMA_INVALID | 0 |
| c06 | Evidence | U+2028 | B | 1 | GATE_REJECTED | PROFILE_SCHEMA_INVALID | 0 |
| c07 | Evidence | U+0085 | A | 2 | GATE_REJECTED | SELECTED_PROFILE_DIGEST_MISMATCH | 0 |
| c08 | Evidence | U+0085 | B | 4 | CANNOT_RECOMPUTE | PROFILE_UNSUPPORTED | 0 |

The [first terminal check][steps] wins. Generic validation at L406 precedes
the receipt digest check at L407. When both pass, required dependencies
and the PRESENT payload are available at L408. The [verified profile
identity][identity] has changed. Only the original profile is installed,
so capability at L409 stops the run before 4a. Evaluation begins at L421.
The report contract supplies the diagnostic names.

## Baseline rerun

From the repository root, with Bun on PATH, the command was
`python3 -I -B -S conformance/erc8404-1325d22d/check.py --legacy`.

The runs used Linux x86-64, Python 3.14.4, Git 2.53.0 and Bun 1.3.14.
The author reports testing with Python 3.12.10 and Bun 1.3.14.
**The Python version here differs from the version the author tested.**
The processor lacked AVX2. The Bun build was `bun-linux-x64-baseline.zip`
from oven-sh/bun release `bun-v1.3.14`, checked against the release
checksums before use. Its archive SHA-256 was
`a063908ae08b7852ca10939bbdc6ceed3ddabce8fb9402dce83d65d73b36e6c7`.

| Commit | Exit | Status | stdout bytes | stdout SHA-256 |
| --- | ---: | --- | ---: | --- |
| 1efb7b4 | 0 | PASS | 1320 | `722becbfcd03b5673cc4c587f644c58174696cfdeee5a80bd1d9851c7250b690` |
| 6c0f91d | 0 | PASS | 1302 | `1c28fca51d28f9441ca69b1ba678cb47469dd6ff2f5148ba61ee794c5f04a04a` |

Both baseline stderr streams were empty. The [1efb7b4 capture][capture]
reports `checks.rawIdenticalReports` 903, `checks.distinctTestPackets` 884,
`checks.named` 183, `checks.precedenceMatrix` 720,
`differential.pointerCases` 10 and `legacy.state` `passed`.
Its `ercRevision` and `profileDigest` match the procedure and original
manifest pins above. The [parent capture][control] has no
`differential.pointerCases` entry. The author's baseline stdout was
unavailable for a byte comparison. These counts come from the baseline
alone and do not enter the eight derived cases.

## Comparison at 1efb7b4

The requested run used a fresh clone with a clean tree. The runner checked
HEAD, rebuilt the four packages and verified each canonical digest against
the frozen rows. It ran Python and Bun once per input. The captures retain
the input digests, exit codes and exact output streams in Base64. The
generated package and input copies can be rebuilt with `run_adapters.py`.

All 16 adapter commands exited 0 with empty stderr. The [comparison][check]
matches 64/64 values across step, disposition, reason and
`evaluationPerformed`. Each of 16 reports matches on all four fields.
Separately, the full Python and Bun stdout bytes agree in 8/8 pairs.
`compare.py` exited 0.

## Additional control at 6c0f91d

The author did not request this control. The parent
[6c0f91d0ab53895b279127aa642953bf559cda9d][parent] ran in a second clean
worktree of the same clone. The [control comparison][control-check] gives
54/64 fields, 12/16 reports and 4/8 byte-identical stdout pairs.
Bun matches all eight derived cases. Both adapters match all four U+0085
cases. The only differences are in Python for U+2028.

| Cases | Run | Python step | Disposition | Reason | Fields that differ per report |
| --- | --- | --- | --- | --- | --- |
| c01, c05 | A | 2 | GATE_REJECTED | SELECTED_PROFILE_DIGEST_MISMATCH | Step and reason |
| c02, c06 | B | 4 | CANNOT_RECOMPUTE | PROFILE_UNSUPPORTED | Step, disposition and reason |

Python reproduces the first alternative reading in the frozen
[notes](NOTES.md#alternative-readings), in which the dot admits U+2028.
The reports establish the stopping steps without identifying which
matching mechanism produced them. All four invocation flags remain false.
The comparator exits 1 in normal mode and 0 with `--record-only`.
Both modes preserve the same differences.

## Observations for the author

1. **Pattern semantics.** The [schema][patterns] gives `^/.*$` and
   `^#(?:/.*)?$`. The pinned files leave the matching semantics to
   the dialect. JSON Schema 2020-12 Core section 6.4 and Validation
   section 6.3.3 recommend ECMA-262 with SHOULD. With neither multiline
   nor dotAll, ECMA-262 edition 11, section 11.3 table 33 and sections
   21.2.2.1, 21.2.2.6 and 21.2.2.8 exclude U+2028 from the dot.
   The parent illustrates how a different match can change the first
   terminal step.
2. **U+0085.** Both patterns admit this scalar. In B, only the installed
   profile identity stops the run at step 4. The behaviour of a supported
   profile with this pointer beyond that check was neither derived nor
   tested.
3. **Invocation.** The command line exposes a Boolean. The comparison maps
   the derived count `"0"` to `evaluationPerformed = false`. There is no
   independent counter in the adapter reports.

## Limits

This covers two fields, two scalars and two receipt variants. LF, CR and
U+2029 are outside the derivation. The ten new tests were not independently
derived. The baseline was rerun without auditing the suite. This is a
scoped check, not an approval of the pull request.

## Inputs and licensing

The [input archive](inputs/ERC-8404-PR22-1EFB7B4-INPUTS-v1.zip) has SHA-256
`2bfcfba722cdb1c592c6d67a0c71614b1c65be709b79693b53a066ff11d1ca98`.
Its README and SHA256SUMS identify the source paths and exact bytes.
The package files, example, trusted schema and report contract come from
the [pinned conformance folder][folder] under the Apache License 2.0.
The archive also contains the input instructions and selected verbatim
excerpts from the author's README. [UPSTREAM-LICENSE](inputs/UPSTREAM-LICENSE)
is a byte copy of the [upstream LICENSE][license] at that commit, 10377
bytes with SHA-256
`fa7fe2e14249d2da31c0d2a0bbefc17a1994a93b42ae652a3dab450b6f1c0251`.
The procedure text comes separately from ethereum/ERCs and carries its
[CC0 waiver][cc0].

## Reproduction

Run each block from this record directory in a POSIX shell. The first
block needs Python 3 with the standard library, sha256sum, mktemp and cmp.
It works offline. Each comparison writes a new file. The strict parent
comparison is expected to exit 1.

```sh
set -eu
sha256sum -c SHA256SUMS
tmp=$(mktemp -d)
input=inputs/ERC-8404-PR22-1EFB7B4-INPUTS-v1.zip
python3 -I derive.py "$input" > "$tmp/derived.json"
python3 -I -O derive.py "$input" > "$tmp/optimized.json"
cmp derivation.json "$tmp/derived.json"
cmp derivation.json "$tmp/optimized.json"
python3 -I compare.py derivation.json observed/observed-1efb7b4.json "$tmp/head.json"
cmp observed/comparison-1efb7b4.json "$tmp/head.json"
python3 -I compare.py derivation.json observed/observed-6c0f91d.json "$tmp/parent.json" --record-only
cmp observed/comparison-6c0f91d.json "$tmp/parent.json"
rc=0
python3 -I compare.py derivation.json observed/observed-6c0f91d.json "$tmp/strict.json" || rc=$?
test "$rc" -eq 1
cmp "$tmp/parent.json" "$tmp/strict.json"
```

For fresh runs, the next block fetches the two pinned revisions and
executes upstream code. It requires Git, repository access and Bun on
PATH. Use the versions above to reproduce the recorded environment.
Each runner invocation includes its own baseline. Version strings and
raw streams are part of the capture, so different environments can
change file hashes. Inspect the new comparisons in the directory printed
by the block.

```sh
set -eu
work=$(mktemp -d)
head=1efb7b40c8283ca3810de03438df1db100c8700e
parent=6c0f91d0ab53895b279127aa642953bf559cda9d
git init -q "$work/repo"
git -C "$work/repo" fetch --no-tags https://github.com/pipavlo82/recomputable-verification-receipts.git "$head" "$parent"
git -C "$work/repo" checkout --detach "$head"
git -C "$work/repo" worktree add --detach "$work/parent" "$parent"
python3 -I run_adapters.py "$work/repo" "$head" derivation.json "$work/head-run"
python3 -I compare.py derivation.json "$work/head-run/observed.json" "$work/head.json"
python3 -I run_adapters.py "$work/parent" "$parent" derivation.json "$work/parent-run"
python3 -I compare.py derivation.json "$work/parent-run/observed.json" "$work/parent.json" --record-only
printf '%s\n' "$work"
```

[head]: https://github.com/pipavlo82/recomputable-verification-receipts/commit/1efb7b40c8283ca3810de03438df1db100c8700e
[parent]: https://github.com/pipavlo82/recomputable-verification-receipts/commit/6c0f91d0ab53895b279127aa642953bf559cda9d
[folder]: https://github.com/pipavlo82/recomputable-verification-receipts/tree/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d
[alpha]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d/examples/alpha.json
[schema]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d/trust/manifest.schema.json
[patterns]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d/trust/manifest.schema.json?plain=1#L145-L146
[report]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d/report-contract.json
[exposure]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d/README.md?plain=1#L37
[trust]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d/README.md?plain=1#L71
[license]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/LICENSE
[steps]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L404-L430
[identity]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L323
[bytes]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L89-L138
[cc0]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L829-L831
[capture]: observed/observed-1efb7b4.json
[check]: observed/comparison-1efb7b4.json
[control]: observed/observed-6c0f91d.json
[control-check]: observed/comparison-6c0f91d.json
