# ERC-8404 | Combined failures and original-result availability

Independent normative derivation for ethereum/ERCs #2397 at
[a479a7b01dc640bc09c4b74d0cca7acd4ec6984c][head]. Candidate v1.2, 18 December 2026.

**Frozen result.** The SHA-256 of the 26054 bytes of `derivation.json` is
`af757534acd5c64afa3d4cc3a51a57a29c5c3ac67f6025a4f0f9fda247ca9c09`.
The digest was reported before release of the ten withheld report cells.

**Result.** All ten released reports agree with the frozen derivation on
the comparable fields, using the supplied-original reading for C7. Of 38
released fields, 27 agree directly and 10 diagnostics agree after translating
the deciding predicates. One field, A2's candidate reason, was undetermined.
K1 and K2 are two control requirements from L479, outside the count of ten.
The examples show both routes to the K2 gate without identifying a paired
execution that changes only availability.

| Observable | Matched / compared | Basis |
|---|---:|---|
| Disposition | 10/10 | Normalize the field name under L64, L701 and L715 |
| `evaluationPerformed` | 10/10 | Boolean, including the late rejection |
| `originalChecks` | 3/3 | A1 to A3 |
| `rawOriginal` | 3/3 | A1 to A3 |
| `candidateOutcome` | 1/1 | A2, given in the condition |
| Decisive predicate | 10/10 | Post-release mapping to the report's `reason` |

## Scope and exposure

The author requested the derivation. The request was accepted before work
began. The operator opened issue #14 on the order of checks and commented
on the missing-original rule in PR #17 of
`pipavlo82/recomputable-verification-receipts`. The operator was independent
of the drafting of the current text and had participated in its history.

The normative provisions and other examples remained visible. Only the
second cells of L705-L711 and L719-L721 were withheld. Phase 1 used
the redacted copy, the conditions and the supplied pins. The live PR was never opened.
Phase 2 restored the withheld cells only after the freeze. The source links below identify
the target for readers.

Prior discussion covered the order of checks and the earlier absence of
a combined control. The request identified the precedence clauses and
the relevant controls. The visible examples and input labels were read
before the freeze. L479 describes the required control pair, L486-L487
describe reconstruction controls, L661 and L668 show related observations,
and L682 and L684 illustrate precedence. The table at L737-L739 includes
a complete report for withheld PRESENT bytes at L739. K1 and K2 are
open-text controls. The ten reports were withheld, but the exercise was
not blind to these clues.

## Method

The rows describe abstract conditions. No actual receipt, manifest, payload
or evaluator implementation is supplied. The analysis translates the pinned
conditions into facts by hand. The script applies the same ordered rules to
each set. It checks case labels and line numbers against the redacted source.
It never uses an example reason or stored verdict as a decision input.
`evaluationPerformed` describes invocation in the modeled procedure at L415.
The script itself performs no profile evaluation or conformance certification.

The [procedure][procedure] orders checks. L317 subordinates internal
precedence to that order. L424 stops at the first terminal check.
L452 allows a diagnostic to describe a separately established fact within
the same substep and disposition. It cannot turn a later unchecked defect
into the deciding fact. A separate local comparison under L753 leaves the
procedure unchanged. Labels in `derivation.json` are local to this derivation.

## Comparison method

`compare.py` joins each frozen condition to its released cell by line and
checks the entire condition string. It compares values and types. The
combined rows put gates in `status`. A1 and A2 use `status` for recomputation
and A3 uses `disposition` for the late gate. No missing scope field is
inferred from a reduced report. Step numbers in `comparison.json` come
from the derivation. The reports expose no step-number field.

### Predicate to reason

The dictionary below applies to all reports. It was built after the
freeze. It checks which fact determined the disposition. It does not test
prediction of local diagnostic strings.

| Frozen predicate | Illustrative reason |
|---|---|
| `envelope_shape` | `PROFILE_SCHEMA_INVALID` |
| `profile_identity` | `SELECTED_PROFILE_DIGEST_MISMATCH` |
| `payload_gap` | `PRESENT_PAYLOAD_UNAVAILABLE` |
| `package_gap` | `DEPENDENCY_UNAVAILABLE` |
| `package_integrity` | `DEPENDENCY_DIGEST_MISMATCH` |
| `supplied_identity` | `ORIGINAL_RESULT_DIGEST_MISMATCH` |
| `supplied_projection` | `ORIGINAL_PROJECTION_MISMATCH` |
| `witness_projection` | `ORIGINAL_PROJECTION_MISMATCH` |
| `four_way_equality` | `IDENTICAL` |
| `candidate_difference` | `RESULT_DIGEST_DIVERGED_ORIGINAL_UNVALIDATED` |

The two routes to a projection failure share a reason. Invocation and the original-input
premise distinguish them. No released report names the alternative
`payload_consistency` check. Its spelling is left unspecified.

## Rule chains

For [C1 to C7][combined], L701 makes other inputs valid and available.
A contradictory projection is a relational mismatch against the canonical
result (L392-L394), with valid receipt shape and namespace (L81, L409).
For [A1 to A3][absent], L715 supplies earlier success. L398 distinguishes
absence from supplied empty or malformed bytes. Reconstruction must be
permitted and independent obligations met at 4d (L319-L321, L411, L723).

| Case | First terminal check | Disposition | Evaluated | Deciding rule |
|---|---|---|---|---|
| C1 | 1, generic envelope | GATE_REJECTED | False | The authenticated bootstrap schema rejects the manifest before its hash is compared (L350, L400-L401). |
| C2 | 2, profile identity | GATE_REJECTED | False | The canonical manifest hash fails before dependency resolution (L131-L132, L401-L402). |
| C3 | 3, payload availability | CANNOT_RECOMPUTE | False | An enumerable PRESENT descriptor lacks its payload. The original digest check at 4d is never reached (L163, L184, L402, L411). |
| C4 | 3, dependency resolution | CANNOT_RECOMPUTE | False | Missing required bytes stop the run before projection checks (L244, L339-L348, L402, L411, L420). |
| C5 | 3, dependency pin | CANNOT_RECOMPUTE | False | Bytes failing their pin cannot supply a dialect claim for 4a or 4b (L348, L386, L402, L405-L407). |
| C6 | 4d, supplied result digest | GATE_REJECTED | False | L411 orders the digest comparison before both projections. L424 stops on that mismatch, even within 4d. |
| C7 | 4d, supplied result projections | GATE_REJECTED | False | Resolution passed at 3. The projection fails before step 5 checks resolved bytes (L392-L394, L402, L411, L413). See the presence boundary below. |
| A1 | 10, four identities | REPRODUCED | True | Step 9 validates both projections against the matching witness. Step 10 establishes all four equalities (L60, L414-L417, L420, L422, L445). |
| A2 | 9, unequal digest | DIVERGED | True | The valid candidate differs. VERIFIED is candidate-scoped. The original remains unvalidated (L417-L419, L446, L448). |
| A3 | 9, witness projections | GATE_REJECTED | True | The matching witness contradicts a projection. The late gate has no associated result even if other identities differ (L420, L437, L442, L450). |
| K1 | 3, unspecified subcheck | CANNOT_RECOMPUTE | False | The earlier obstacle prevents the check of the projection (L402, L443, L473-L475, L479). |
| K2 | 4d or 9, projection | GATE_REJECTED | Conditional | L479 requires reaching the projection gate. Its timing depends on the original route (L411, L420, L441-L442, L450). |

### Validation scope

The [observation rules][observation] at L432-L435 and L450 give the following
semantic fields. Passing ingress alone would establish only a parsing fact.

| Case | originalChecks | rawOriginal | Associated canonical result |
|---|---|---|---|
| A1 | MATCHING_WITNESS_VALIDATED | NOT_PERFORMED | Exact candidate bytes |
| A2 | NO_MATCHING_WITNESS | NOT_PERFORMED | Exact candidate bytes |
| A3 | FAILED | NOT_PERFORMED | Absent |

A1 does not identify a particular verification outcome. L445-L448 require
the candidate outcome and digest for A1 and A2. Where their values are
unknown, the JSON lists the unspecified fields as metadata. It is not a
wire report. L64 separates a gate from a recomputation status.

## Findings and limits

### C7, original availability

[L711][combined] reports `ORIGINAL_PROJECTION_MISMATCH` with invocation
false. This selects the supplied-original branch at 4d. The disposition
and invocation flag alone cannot distinguish the two readings.

L701 makes unnamed inputs valid and available. Treating the original as
one of those inputs yields 4d. L398 allows a separate original and defines
absence by whether bytes were provided or resolved. L711 does not state
that fact explicitly. If availability of an optional input does not entail
supply or resolution, L411 allows deferral when reconstruction is permitted.
L413 then rejects the wrong payload at step 5 before the witness check.
The order is fixed once presence is specified. The input ambiguity remains.

### F1 and F2, controls at L479

- **F1, K1.** [L479][controls] requires a step-3 failure to mask the
  contradictory projection. L402 yields `CANNOT_RECOMPUTE` without
  evaluation. [L694][separation] confirms the missing-dependency status.
  C4 at L708 realizes that variant, including the contradiction. A missing
  PRESENT payload or a failed required pin can also stop step 3. Restoring
  a pin requires correct bytes. C3 and C5 illustrate those checks with
  different secondary defects. L479 leaves the subcheck open.
- **F2, K2.** Restoration must expose the projection gate. L478 keeps the
  result digest intact for a projection control. L695 covers either a
  supplied result or a validated matching witness. Both yield
  `GATE_REJECTED` with no associated result. L479 alone leaves the
  representation and invocation flag open. The table gives two observable
  matches for different premises.

| K2 premise | Route | Table evidence | Limit |
|---|---|---|---|
| Restore only C4's dependency with an otherwise valid supplied original | L411, 4d, invocation false | C7 at L711 matches the gate, invocation and reason | C7 adds a wrong resolved payload |
| Original absent, reconstruction permitted, matching candidate digest | L420, 9, invocation true | A3 at L721 matches all five fields, including FAILED and NOT_PERFORMED. [L668][late] also confirms the late gate | A3 does not identify a prior step-3 obstacle |

An unequal digest on the reconstruction route stops at L419 and cannot
realize K2. Neither row claims to be the restored companion of C4.
`comparison.json` records the field matches for both routes against each
row. L682 restores availability but exposes a policy error at 4a.

### F3, projection granularity

L392-L394, L411 and L420 leave open whether the contradiction concerns
`outcome` or `reasonCode`. They prescribe no tie-break between those
checks. C7, A3 and K2 expose a projection conflict on their projection
routes. C4, C6 and K1 stop earlier. In C6 the digest comparison precedes
both projections even within 4d (L411, L424).

For failures in the same substep with the same disposition, L424 assigns
diagnostic selection to the explicitly selected report contract. A contract
that exposes one reason must define a deterministic tie-break when needed.
Without a selected contract, a committed profile reporting rule may govern
selection. This affects the diagnostic only. The first terminal check stands.

### F4, report specificity

A2 at L720 supplies `candidateReason` as `rvr.v0.digest_match`. L54 and
L419 leave that value to the profile or a named diagnostic contract.
The given `VERIFIED` outcome cannot determine the reason. The comparison
retains the literal without scoring it. The procedure does not determine
the local field sets or spellings (L452, L670, L701, L715). No common
authenticated report contract and options were supplied for a report-byte
comparison under L456-L460.

### Descriptor boundary

C3 assumes a usable locator. Under L402, if enumeration fails or a status
or locator is unusable, the whole sequence is deferred to step 5. C3
states only that a committed PRESENT payload is missing.

## Inputs and reproduction

The supplied ZIP has 27543 bytes and SHA-256
`35f04fb4013de642701ae6d627f5876252a385a422d5551c9ae0c05fa8f28827`.
All three internal manifest entries passed. The redacted text has 82135
bytes, 805 lines and SHA-256
`c38d88a5476d8527faffff55ae27af83d7b762d73b72a8bcade9e4fe3815684b`.
The original is identified in PINS.txt as 83257 bytes, Git blob
`a2c0c55b3395b7bbfc8d4115ffc25665a4e471c2` and SHA-256
`ef9e72db6643033bfc4381be67d6ccbfccc0da4f9a4dee4822b19ee7c96a9ff5`.

The phase 2 ZIP has 1909 bytes and SHA-256
`5887d8b602b2a22a85f6e7e20d0cdf8264767ce32221775f07d94e7c0c661445`.
Both internal manifest entries passed. `RELEASE.txt` records the order of
release and identifies the frozen digest.

PINS.txt refers to "the gate". That is the review step of this workflow, kept separate from the derivation. It prepared the redacted copy, held the ten withheld cells and released them only after the digest of derivation.json had been reported. Both ZIPs are published unchanged in inputs/ because this record pins their digests.

The files bind the content. The frozen `derivation.json` pins the phase 1
ZIP alone. The phase 2 comparator, `compare.py`, pins both ZIPs and the
frozen derivation. `SHA256SUMS` lists both ZIPs.
The chronology relies on the release record. Restoring the ten raw cells
in memory reproduced the original size, SHA-256 and Git blob ID above.
No fetch or reserialization of the report cells was needed.

Use the two ZIPs in `inputs/` as supplied. Run these commands in this
directory with Python 3 and the standard library. The shell checks use
`sha256sum` and `cmp`. Write replays to new files to preserve the freeze.

```sh
set -eu
input=inputs/ERC-8404-PR2397-INPUTS-v1.zip
release=inputs/ERC-8404-PR2397-PHASE2-WITHHELD-v1.zip
sha256sum -c SHA256SUMS
python3 -I derive.py "$input" > replay.json
python3 -I -O derive.py "$input" > optimized.json
cmp derivation.json replay.json
cmp derivation.json optimized.json
python3 -I compare.py "$input" "$release" replay.json > checked.json
python3 -I -O compare.py "$input" "$release" optimized.json > checked-opt.json
cmp comparison.json checked.json
cmp comparison.json checked-opt.json
python3 -I test.py "$input" "$release"
```

With CPython 3.12.16 both modes reproduced both files byte for byte.
`test.py` checks the following properties in temporary working copies.

- Reversing fact order leaves the first terminal check unchanged. Removing
  the first defect in six combined conditions exposes the next check.
- Appending one byte, truncating one byte or flipping one bit in each
  required input gives exit 2 with empty stdout in each mode.
- Derivation runs without the release and without either saved output.
  Replacing all ten reports with garbage in the release ZIP and in loose
  copies leaves the derivation unchanged. The original phase 1 input ZIP
  stays fixed. The comparator rejects the altered release.
- After pin validation, individual in-memory changes to each of the 37
  scored fields cause a mismatch. A change to the unscored field stays
  unscored. The tests also check K1, both K2 routes and C7's alternative.

[head]: https://github.com/ethereum/ERCs/commit/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c
[procedure]: https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md#L396-L426
[observation]: https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md#L428-L452
[controls]: https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md#L468-L487
[combined]: https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md#L699-L711
[absent]: https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md#L713-L723
[separation]: https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md#L694-L695
[late]: https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md#L668
