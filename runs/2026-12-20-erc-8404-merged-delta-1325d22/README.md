# ERC-8404 | Merged text and admission order

Independent normative derivation following ethereum/ERCs#2397, merged as
[1325d22d77de61030c2a4b7fe26a7b74c286486a][merged]. Candidate v1.0, 20 December 2026.

**18 of 18 new decisions agree on the comparable fields.** All stop before
evaluation. The 10 cases in the [earlier record][previous] retain their
first terminal step, state and invocation flag. V5 has a conditional
reading with a different initial step and state, recorded separately below.

| Comparison | Matches | Differences |
| --- | ---: | ---: |
| V1-V8, before and after, step and state together | 16/16 | 0 |
| N1-N2, state and invocation plus mapped reason | 2/2 | 0 |
| L754, invocation checked against all 18 decisions | 18/18 | 0 |
| C1-C7 and A1-A3, retained cases | 10/10 | 0 |

Only the first two rows count toward the 18. The cells expose 36 directly
comparable fields (32 in V and four in N) and two local names compared
after translation. No N report gives a step. No V decision cell gives an
invocation flag. L754 is the common statement in the controls section.
It covers all 16 V decisions. Extending the same check to N1 and N2 agrees
with the two explicit Booleans. These checks do not add new cases.

**Frozen result.** The 21,646 bytes of `derivation.json` have SHA-256
`675b2fc01199a674a323e686b1c41b26f1fb60aa8182e323bb3d7c72b63ce87d`.
The original `derive.py` and `derivation.json` are unchanged.

## Scope and exposure

The ERC author requested the earlier derivation and the request was
accepted before work began. The operator had opened
pipavlo82/recomputable-verification-receipts#14 on check ordering and
commented on the missing-original rule in
pipavlo82/recomputable-verification-receipts#17. The earlier record
described independence from drafting at that revision and participation
in its history. The operator also posted two comments on ethereum/ERCs#2397
before its merge. The merged text incorporates clarifications on topics
raised in that discussion. The decisions here come from the procedure
with that prior exposure.

The earlier discussion covered check ordering and the absence of a
combined control. The original request identified the precedence clauses
and the controls. At a479a7b the ten reports were withheld, while the
conditions, input labels, procedure and examples remained visible. These
included L479, L486-L487, L661, L668, L682, L684 and the complete report
for a missing PRESENT payload at L739. The earlier analysis used a redacted
copy and did not open the live pull request.

All line references below use the merged revision unless specified.
For this delta the results of C1-C7 and A1-A3 were already known and
visible. Only the reports at L721-L722, the final sentence of L754 and
the two decision cells on each of L758-L765 were withheld. The other
examples remained visible, including the withheld-payload example at
L750. A visible example can disclose the same predicate or diagnostic.

Phase 1 used only the redacted Markdown, conditions and pins. The digest
was reported before the release dated 2026-12-20T20:38Z in RELEASE.txt.
Phase 2 introduced the released cells and the earlier README. The pins
bind content. The release record documents chronology. The source was
restored locally from those inputs. Source links are for inspection.

## Comparison method

The example conditions are abstract. The derivation translates them
manually into facts and applies the same ordered predicates to every
case. It models whether the evaluator would run. It performs no profile
evaluation or conformance certification (L432, L472).

The comparator pins both archives and the frozen JSON. It restores the
report text verbatim between Markdown backticks, the common sentence
and the 16 decision cells. The resulting 831 lines reproduce the full
file's byte count, SHA-256 and Git blob ID. The comparator joins on
case and source line, checks the complete condition and each applicable
change, and compares types as well as values. It decodes the step and
the state separately. The word `gate` at L754 denotes `GATE_REJECTED`.
A disagreement retains both values in `comparison.json`. A failed pin
or row binding is an input error.

### Predicate to reason

| Case | Frozen deciding fact | Post-release mapping |
| --- | --- | --- |
| N1 | No payload resolves for a PRESENT member (`payload_gap`, L408) | `PRESENT_PAYLOAD_UNAVAILABLE` |
| N2 | An available payload has a PRESENT descriptor without the mandatory digest (`missing_descriptor_digest`, L153-L163, L419) | `CLOSURE_INVALID` |

The mapping uses the exact frozen predicate. N1 reuses the earlier C3
mapping. N2 maps a specific descriptor defect to the broader closure
diagnostic. Neither name is claimed as a prediction of the report contract.
The derived steps 3 and 5 remain visible without scoring them against
the reports. The gate in N2 occupies the example's `status` field (L710).

## Decision rules

[Steps 1 to 10](https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L404-L430)
run in order. The first terminal check ends the procedure (L430).
Evaluation starts at step 7 (L421). The
[observation table](https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L443-L456)
determines the Boolean for each arm. A gate has an admission disposition
and no recomputation status (L64). The historical report convention in
L710 does not change this distinction.

The decision columns give the step and state. `G` means the admission
disposition `GATE_REJECTED`. `C` means the recomputation status
`CANNOT_RECOMPUTE`. The derivation uses the full field names and values.
Its first line reference identifies the decisive procedure clause.
Supporting lines cover prerequisites, precedence and invocation.

## New cases

The [combined cases](https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L708-L722)
use L710. The [paired controls](https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L752-L765)
use the visible part of L754. Unmentioned inputs are valid and available.
Each receipt pins its applicable profile, including when a policy changes
(L323). For all 18 decisions, `evaluationPerformed` is `false`
(L421, L447, L449).

| Case | Decision | First terminal check |
| --- | --- | --- |
| N1, L721 | 3 C | The ID and status permit lookup. The missing digest does not defer it. No payload resolves (L408, L186). |
| N2, L722 | 5 G | The payload satisfies availability. The descriptor lacks a required digest (L408, L153-L163, L419). |

| Case | Before | After | What changes the first terminal check |
| --- | --- | --- | --- |
| V1, L758 | 1 G | 1 C | Boolean false fails receipt shape before bootstrap. A string passes type checking, so the unavailable bootstrap stops step 1 before namespace membership (L81, L356, L406, L415). |
| V2, L759 | 3 C | 4c G | Dependency absence precedes namespace membership. Restoration exposes the unlisted string (L406, L408, L415, L308). |
| V3, L760 | 5 G | 3 C | The empty ID defers every payload lookup. Closure fails. Repairing the ID exposes the missing PRESENT payload at step 3 (L151, L186, L408, L419). |
| V4, L761 | 5 G | 3 C | Two entries satisfy availability but violate multiplicity, even with identical bytes. Removing both leaves none (L163-L165, L408, L419). |
| V5, L762 | 3 C | 4d G | The required package dependency is missing. Once restored and checked, the supplied original exposes the outcome contradiction (L317-L319, L408, L411, L417). |
| V6, L763 | 4a G | 4d G | With no declared source there is no corresponding lookup to fail. The declaration fails at 4a. A valid available package source lets the projection check run (L317-L319, L408, L411, L417). |
| V7, L764 | 5 G | 3 C | UNAVAILABLE needs no payload at step 3 but fails the snapshot member requirement at step 5. PRESENT with no payload stops at step 3 (L175, L319, L408, L419). |
| V8, L765 | 4d C | 4a G | The rule requires delivery evidence even without an explicit policy. Declaring reconstruction alone contradicts that obligation before availability is tested (L325-L331, L411, L417). |

### V5 observation

The initial [V5 cell][v5] agrees with the frozen reading in which the
required package dependency cannot be resolved. Step 3 stops with
`CANNOT_RECOMPUTE` (L408). The availability check precedes the projection
contradiction. The alternative in the frozen record requires the enclosing
dependency to resolve and pass its pin. If extracting the snapshot from
those authenticated bytes fails, [L319][snapshot] and L411 instead give
step 4a and `GATE_REJECTED`.

This conditional initial decision differs from the released cell in two
fields, step and state. Invocation remains false. Both readings reach
the supplied-original projection gate at 4d after successful restoration
(L417). The conditional reading is preserved outside the counts because
it changes the premise. No result was substituted after release.

## Previously published cases

PINS.txt maps the [earlier rows](https://github.com/ethereum/ERCs/blob/a479a7b01dc640bc09c4b74d0cca7acd4ec6984c/ERCS/erc-8404.md?plain=1#L705-L721)
to [the merged rows](https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L714-L732).
It reports unchanged rows for C1-C6 and A1-A3 and an unchanged report
with a revised condition for C7. The checks below derive the stage
from the merged procedure. The comparator reads the earlier rule-chain
table for the step, state and invocation flag. It also checks the merged
report's state and Boolean and applies the earlier predicate dictionary
to compare each reason with the merged example. No historical report
bytes were supplied separately. The two projection routes share a
diagnostic and differ in their premises and invocation flags.

| Case | Earlier / merged | Retained | Step and decision | evaluationPerformed | Basis |
| --- | --- | --- | --- | --- | --- |
| C1 | L705 / L714 | Yes | 1 G | false | Generic manifest validation precedes digest comparison (L406-L407). |
| C2 | L706 / L715 | Yes | 2 G | false | The profile digest fails before dependency resolution (L407-L408). |
| C3 | L707 / L716 | Yes | 3 C | false | With usable descriptors, payload absence precedes the original digest check (L408, L417). |
| C4 | L708 / L717 | Yes | 3 C | false | Dependency absence precedes projection checks (L408, L417, L485). |
| C5 | L709 / L718 | Yes | 3 C | false | Failed pin verification excludes interpretation of the alleged dialect (L354, L392, L408). |
| C6 | L710 / L719 | Yes | 4d G | false | The supplied original's canonical digest fails before either projection (L417). |
| C7 | L711 / L720 | Yes | 4d G | false | The original is supplied and matches its digest. Projection failure precedes the resolved payload byte check (L408, L417, L419). |
| A1 | L719 / L730 | Yes | 10 REPRODUCED | true | The matching witness passes both projections at 9. All four identities agree at 10 (L426, L428, L451). |
| A2 | L720 / L731 | Yes | 9 DIVERGED | true | Digest inequality leaves the original unvalidated. VERIFIED concerns the candidate alone (L425, L452, L454). |
| A3 | L721 / L732 | Yes | 9 G | true | Digest equality permits a witness, whose projection fails after invocation (L426, L448, L456). |

## Earlier findings under the merged procedure

### C7. Original availability resolved

The earlier condition left the original's presence implicit. [L720][c7]
now states that it was supplied and hashes to the committed result after
canonicalization. The projection fails at 4d (L417). With an absent
original and permitted reconstruction, the bad resolved payload would
have failed at 5 before a witness could exist (L419, L426). That route
no longer fits C7. Both routes give a pre-invocation gate, so the step
still matters.

### F1. The first control now has a paired example

[L485][pair] requires a step-3 failure to precede a projection conflict.
V5 before restoration gives a missing package dependency and a
contradictory outcome. C4 already illustrated the first half. V5 adds
a companion changing availability alone under the declared premises.
The requirement still allows other step-3 failures, including failed
pins and missing PRESENT payloads when lookup is active. C3 and C5
have different secondary defects. V6 starts at 4a and cannot serve
as the step-3 half. The examples describe controls without demonstrating
execution of an actual profile suite (L472-L474).

### F2. Both restoration routes are explicit

L485 specifies a gate at 4d with supplied original bytes and invocation
false, or at 9 with permitted reconstruction, matching result digest
and invocation true. V5 after restoration illustrates the first route
without adding C7's bad payload. A3 illustrates the second route on its
own. It still has no identified paired starting row with the original
absent and availability alone changed. L485 allows either route. Digest
inequality at L425 would terminate with `DIVERGED` before the witness
checks and cannot realize the restored gate.

### F3. Projection order clarified, diagnostic selection remains local

[L430][ordering] explicitly leaves the order of the two projections open
at both 4d and 9. V5 and V6 specify an outcome contradiction. C7 and A3
still permit either projection. C6 stops at the preceding digest check.
For competing failures at the same substep and disposition, a selected
report contract governs the diagnostic. In its absence a committed
profile rule may govern. A single-reason contract must break ties
deterministically when needed. L458 limits the diagnostic to established
facts. Neither the order of terminal stages nor invocation can change.

### F4. Report specificity remains

A2's candidate outcome is VERIFIED. The literal `rvr.v0.digest_match`
in L731 is retained without scoring it. The procedure assigns that choice
to the profile or a named diagnostic contract (L54, L425). This is separate
from the mapped divergence reason. L710 and L726 still use different
example encodings. The earlier original-validation scope fields are
outside the frozen delta comparison. No missing field is inferred. No
common authenticated report contract and options were supplied for
[report-byte comparison][reports] (L462-L466).

### Descriptor boundary clarified

[L408][availability] makes the entire sequence eligible for lookup only
when it can be enumerated and every status and locator is usable. A usable
ID is a non-empty JSON string. V3's empty ID defers all lookup, exposing
the gate at 5. Fixing the ID exposes the missing payload at 3. C3 relies
on L710 for otherwise valid inputs. N1 and N2 show why a missing digest
does not defer lookup. The same clause covers a missing or malformed
byte length. V4 shows that one or more entries satisfy availability while
exact multiplicity waits for step 5 (L165, L419). V7 distinguishes a
valid UNAVAILABLE status from the requirement that a snapshot source
member be PRESENT. Multiple closure defects can still share a stage.
Their diagnostic selection is subject to L430.

## Inputs and reproduction

Both ZIPs in `inputs/` retain their supplied bytes, including the earlier
README inside the release. Each archive contains a manifest with three
entries. The published record at the earlier pin is unchanged.

| Material | SHA-256 |
| --- | --- |
| Input archive | `c1ba2f3d40874242d065c814c07fe117a2fd87788a7c46ead2529cce7113a4ba` |
| Release archive | `374c573c49f2b1c4e063ef865f03dd00a7dc91823da294d6f18e5959f29bea22` |
| Frozen derive.py | `4eb826654935fdc2c6efea67742ba31ea91139fbd9407ec248459fd611fa7cd0` |
| Restored Markdown, 88,341 bytes | `a6f18d2dbbb54d6f6e66d3c4d4d28e820c35459e6b47edf8d9c0eee70322ce1f` |

The restored Git blob is `fc39e81124a0a7e105786cd41fc54161339e0f5c`.
Use Python 3.8 or later with the standard library from this directory.
The shell checks use sha256sum and cmp.

```sh
set -eu
input=inputs/ERC-8404-MASTER-1325D22-DELTA-INPUTS-v1.zip
release=inputs/ERC-8404-MASTER-1325D22-DELTA-PHASE2-WITHHELD-v1.zip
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

The tests exercise both Python modes in temporary directories, replay
without the release, poison released data, and require exit 2 with empty
stdout for appended, truncated or bit-flipped inputs. After pin validation
they mutate each of the 38 directly compared or mapped fields, the common
statement and each invocation flag, the historical decision fields and
the unscored A2 diagnostic. They also check row binding, fact order,
descriptor deferral, restoration, both projection routes and the V5
conditional reading. Replay checks file identity independently of the
semantic comparison.

[merged]: https://github.com/ethereum/ERCs/commit/1325d22d77de61030c2a4b7fe26a7b74c286486a
[previous]: https://github.com/CryptoGeekPT/independent-runs/blob/91768ed6e63d1cd4e14f9b5c31926e2cf5a6d675/runs/2026-12-18-erc-8404-combined-failures-a479a7b/README.md?plain=1
[v5]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L762
[snapshot]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L317-L319
[c7]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L720
[pair]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L484-L485
[ordering]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L430
[reports]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L462-L466
[availability]: https://github.com/ethereum/ERCs/blob/1325d22d77de61030c2a4b7fe26a7b74c286486a/ERCS/erc-8404.md?plain=1#L408
