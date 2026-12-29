# ERC-8404 ordered adapters at 1efb7b4

## Request and scope

The author of [pipavlo82/recomputable-verification-receipts#22][pr] asked
for a full independent review of both adapters at this head. The
[scope reply][scope] sets out the check recorded here.

This independent normative derivation asks which check ends recomputation
first, especially when several checks could fail. For each of 66 cases it
predicts the step, disposition, diagnostic reason and whether evaluation ran.
The comparison covers those four fields and, separately, the exact stdout
bytes from Python and TypeScript.

## Identity and pins

| Item | Pinned identity |
| --- | --- |
| [Adapter directory][adapters] | `pipavlo82/recomputable-verification-receipts` at `1efb7b40c8283ca3810de03438df1db100c8700e`, `conformance/erc8404-1325d22d/` |
| [Procedure][erc] | `ethereum/ERCs` at `1325d22d77de61030c2a4b7fe26a7b74c286486a`, `ERCS/erc-8404.md` |
| Procedure SHA-256 | `a6f18d2dbbb54d6f6e66d3c4d4d28e820c35459e6b47edf8d9c0eee70322ce1f` |
| Installed profile | `rvr-sha256-equals-erc8404-1325d22d-1` |
| Canonical profile SHA-256 | `5851d0dc41a18c5d6c570f79b5f95bdcfc7632883d65378a38fbac81a529fea1` |
| [Report contract][contract] | `rvr.ordered.observation` version `1`, SHA-256 `4ab71003386571e9cdc5b1cdf2e9010f7fc63b5f6df68c4e6478643e3a5be05d` |

The [input archive][input] is included unchanged. The other three archives
are identified below by their original bytes. Their contents are included
as files under `derivation/`, `tools/` and `observations/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `ERC-8404-PR22-1EFB7B4-REVIEW-INPUTS-v1.zip` | 46039 | `81c9912130a63837f418fee22ff4423052b7eb47472e1fd209edce23de23eaa3` |
| `ERC-8404-PR22-1EFB7B4-REVIEW-PHASE1-v1.0.zip` | 11369 | `537da96e0c109a1a6d4362527bcef8dd8d7c8fb7b57dda0e1d2ec89f3280a2bf` |
| `derivation/predictions.json` | 22434 | `a32d5c72283fb8ae856766f7c1a0d823f2f13295dcbf670c08299fdae7cf8f04` |
| `ERC-8404-PR22-1EFB7B4-REVIEW-PHASE2-TOOLS-v1.1.zip` | 10115 | `a4ac1c50cfaef7d73e54d5a166caad21c547ec755b5ce784ec42eb22a12db6c4` |
| `ERC-8404-PR22-1EFB7B4-REVIEW-RUNS.zip` | 52579 | `f697d75807380db17714aefe98ec7f74603cb65f0554e3625d2e92ae0b8d8980` |
| `observations/comparison.json` | 65806 | `37116920330fe7379004ff6bdbb2b2773f4c1d0980e6de3ae55d695893436bf8` |
| `observations/observed/runs.json` | 31161 | `6a8edf08778f45c134038c061632891ae05fa09d4b290de1741ae20cc0c98962` |

## Order of events

On 29 December 2026, in UTC:

1. The case set was fixed first. The 24 S cases include the unchanged
   example S01 and individual changes. The 42 M cases combine conditions.
2. The [predictions](derivation/predictions.json) were frozen at
   `2026-12-29T20:28:18Z` using only the input archive. Neither adapter
   had been run on this case set before the freeze.
3. After the freeze, I captured both adapters on Linux x86-64
   with Python 3.14.4 and Bun 1.3.14 (`bun-linux-x64-baseline`). Before
   capture the runner checked the pinned HEAD and a clean Git status.

## Result

| Comparison | Cases matching |
| --- | ---: |
| Python against the preferred prediction, all four fields | 66/66 |
| TypeScript against the preferred prediction, all four fields | 66/66 |
| Python stdout against TypeScript stdout, byte for byte | 66/66 |

All 132 invocations exited with code 0 and empty stderr. None timed out.
`compare.py` exited with code 0. No difference was found in these 66 cases.
See the [case comparisons](observations/comparison.json) and
[run metadata](observations/observed/runs.json).

## Ten cases with a second reading

Both adapters followed the preferred reading in all ten. Agreement shows
which reading they implement. The alternatives remain in the
[frozen notes](derivation/NOTES.md#undecided-cases).
Line numbers below refer to the pinned ERC unless a file is named.

### S10, M24, M25 and M26: two labels at step 4c

The reason string falls outside the verification namespace (L415) and
also fails the receipt schema's enumeration. Both adapters report
`UNKNOWN_REASON`. Reporting the failed enumeration would give
`PROFILE_CONSTRAINT`. Both readings reject at 4c. Neither the diagnostic
list nor the profile tie-break selects between these labels (L430, L458).

### M20, M21, M22, M23 and M41: pointer pattern

Lines 107 and 145 of `trust/manifest.schema.json` apply `^/.*$` to
`reasonCodeProjection` at L406. The preferred reading lets the dot match
U+0085 and excludes U+2028. The [earlier pointer-field record][earlier]
covers this boundary. L119-L121 govern canonical bytes.

- In M20-M23, U+0085 passes the pattern. M21 stops on the missing payload
  at step 3. M20, M22 and M23 stop at step 4 because the modified profile
  is not installed. Excluding U+0085 would reject all four at step 1 with
  `PROFILE_SCHEMA_INVALID`.
- In M41, U+2028 causes `PROFILE_SCHEMA_INVALID` at step 1. Allowing it
  would reach `SELECTED_PROFILE_DIGEST_MISMATCH` at step 2.

### M39: receipt constraint or original projection

`REFUTED` and `rvr.v0.digest_match` each pass their own enumeration.
Both adapters report `ORIGINAL_PROJECTION_MISMATCH` at 4d when the
receipt outcome disagrees with the supplied original (L398-L400, L417).
Reading the outcome-to-reason mapping as a joint receipt constraint
would give `PROFILE_CONSTRAINT` at 4c without the original (L415).

## Coverage and limits

The cases reach 19 of the 33 combinations of step, disposition and reason
in the report contract. The following 14 were not observed.

| Step | Disposition | Reason | Why it was not reached |
| --- | --- | --- | --- |
| 1 | CANNOT_RECOMPUTE | BOOTSTRAP_UNAVAILABLE | The trusted bootstrap schema is outside the package a case can change (L356). |
| 4a | GATE_REJECTED | DECLARATION_INVALID | Only the pinned profile is installed. Changes to its manifest identity or required dependency bytes stop by step 4. |
| 4b | GATE_REJECTED | RESOURCE_BINDING, MISSING_AUTHORITY, INVALID_RESOURCE | Modified schema resources cannot pass the earlier identity and capability checks. |
| 4b | CANNOT_RECOMPUTE | UNSUPPORTED_CAPABILITY | No changed profile reaches the resource capability check. |
| 4c | GATE_REJECTED | PROFILE_CONSTRAINT, INVALID_SCHEMA | A changed profile stops earlier. On the installed profile the overlapping cases take the other readings described above. |
| 4d | GATE_REJECTED | RAW_ORIGINAL_MISMATCH | Deliberately excluded after prior exposure to a reported mismatch in this area. |
| 4d | GATE_REJECTED | DELIVERY_INVALID | No case imposes a delivery obligation. |
| 4d | CANNOT_RECOMPUTE | ORIGINAL_UNAVAILABLE, DELIVERY_UNAVAILABLE | No case requires original bytes or delivery evidence. S16 reproduces without an original. |
| 7 | EVALUATION_FAILED | INVOCATION_FAILED | No case induces an invocation failure. |
| 8 | EVALUATION_FAILED | INVALID_CANDIDATE_RESULT | No case induces an invalid evaluator result. |

The four-field comparison does not validate the remaining report fields
or the contents of the canonical result. Raw stdout equality is a separate
observation. The adapter sources and tests were not reviewed line by line.
The derivation and comparison used neither the author's expected reports
nor `vectors.json`. The runner copies that optional file with the checkout
package.

## Existing repository files

Relative to the [branch point][base], Git shows 37 added files, 36 under
`conformance/erc8404-1325d22d/` and one under `tests/`. No existing file
was modified or deleted.

On 28 December I also ran the author's
`python3 -I -B -S conformance/erc8404-1325d22d/check.py --legacy`
with the same Python and Bun versions. It exited with code 0 and reported
`"status":"PASS"`. Its 1320 stdout bytes had SHA-256
`722becbfcd03b5673cc4c587f644c58174696cfdeee5a80bd1d9851c7250b690`.

## Exposure

This was partially blind. Before case design and the prediction freeze:

1. Both adapters had run on eight inputs for the [earlier record][earlier]
   at this head. M20-M23 and M41 reuse its manifest edits. Their effect
   on pointer handling was already known.
2. I had read another reviewer's first review on the pull request. It
   reported 34/36 matches, acceptance of a non-canonical original and
   one error in the reviewer's own predictions.
3. I had read the author's response to that review about L413.
4. A screenshot of the same reviewer's later review showed the title of
   pipavlo82/recomputable-verification-receipts#23, a nesting limit of
   96 levels and a remark about case-insensitive filesystems. I had not
   read the details of that review.

I did not read the issue itself, `trustless-ai/independent-runs#5` or
the other reviewer's run folder before publication. The frozen
[derivation notes](derivation/NOTES.md) also record prior familiarity
with ERC-8404 and its earlier combined failures. The input-only scope in those
notes applies to the derivation. It does not describe all prior exposure
during case design.

## Tool history

The initial comparator looked for the disposition arm and
`evaluationPerformed` at the top level. Both adapters put these fields
inside `observation` and keep `diagnostic.step` and `diagnostic.reason`
at the top level under `diagnostic`. The comparator was corrected once
before the capture used here. The three field lookups in v1.1 follow this
observed envelope.
The predictions and `run_adapters.py` are unchanged. See the
[field mapping](tools/README.md#mapping-and-comparison).

## Reproduction

Start in this record directory with a clean checkout named
`recomputable-verification-receipts` beside it at the pinned head.
Use a POSIX shell, Git, Python 3.9 or later, Bun, `sha256sum`, `mktemp`,
`basename` and `cmp`. Each run creates a fresh sibling directory and leaves the
new capture there. The final loop compares each language with its own
recorded stdout. It skips `runs.json` because runtime versions can differ.

```sh
set -eu
sha256sum -c SHA256SUMS
checkout=../recomputable-verification-receipts
work=$(mktemp -d ../erc8404-replay.XXXXXXXX)
name=ERC-8404-PR22-1EFB7B4-REVIEW-INPUTS-v1
python3 -I -m zipfile -e "inputs/$name.zip" "$work"
python3 -I tools/run_adapters.py "$checkout" "$work/$name" derivation "$work/fresh"
python3 -I tools/compare.py derivation "$work/fresh"
count=0
for old in observations/observed/*.py.json observations/observed/*.ts.json
do
    cmp "$old" "$work/fresh/observed/$(basename "$old")"
    count=$((count + 1))
done
test "$count" -eq 132
printf '%s stdout files matched. Fresh capture in %s/fresh\n' "$count" "$work"
```

Scoped check, not an approval.

[pr]: https://github.com/pipavlo82/recomputable-verification-receipts/pull/22
[scope]: https://github.com/pipavlo82/recomputable-verification-receipts/pull/22#issuecomment-8165281329
[adapters]: https://github.com/pipavlo82/recomputable-verification-receipts/tree/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d
[erc]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md
[contract]: https://github.com/pipavlo82/recomputable-verification-receipts/blob/1efb7b40c8283ca3810de03438df1db100c8700e/conformance/erc8404-1325d22d/report-contract.json
[earlier]: https://github.com/CryptoGeekPT/independent-runs/tree/2be5ae8b2b4a540eb8ebd735763ebc2da6a98b3e/runs/2026-12-28-erc-8404-pointer-fields-1efb7b4
[base]: https://github.com/pipavlo82/recomputable-verification-receipts/commit/0c3bdc274c3463a8757bbca8bcc192ccc10d1f67
[input]: inputs/ERC-8404-PR22-1EFB7B4-REVIEW-INPUTS-v1.zip
