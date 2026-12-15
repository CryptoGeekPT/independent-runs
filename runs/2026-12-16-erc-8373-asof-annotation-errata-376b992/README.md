# ERC-8373: as-of annotation errata

Independent normative derivation. Scoped review, not an approval.

Head: `376b992551f8cf7f03a2d9099e2c61fc41573fb4`.
Base: `b336f7b5a33164f07e3bbc5e72e88a510b7cc672`.
Previous review head: `6104df01f289f5a6bb03ec253a4d7e1959eeafc5`.

[Pinned specification](https://github.com/ethereum/ERCs/blob/376b992551f8cf7f03a2d9099e2c61fc41573fb4/ERCS/erc-8373.md) | [Pinned as-of vectors](https://github.com/ethereum/ERCs/blob/376b992551f8cf7f03a2d9099e2c61fc41573fb4/assets/erc-8373/pq-key-binding-v2.revocation-asof-vectors.json) | [Base as-of vectors](https://github.com/ethereum/ERCs/blob/b336f7b5a33164f07e3bbc5e72e88a510b7cc672/assets/erc-8373/pq-key-binding-v2.revocation-asof-vectors.json) | [Pinned frozen v1 cutoff set](https://github.com/ethereum/ERCs/blob/376b992551f8cf7f03a2d9099e2c61fc41573fb4/assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json).

Record directory date: 2026-12-16. Calculation date: 2026-12-15.

## Result

The supplied JSON delta is annotation-only: 18 scalar values in six whole_chain_v1 objects and the top-level description. No case input, v2 expected result, or whole_chain_rule_gives value changes. The independent v1 projection matches 30/30 annotations (90/90 fields); the base matches only 24/30. The literal whole-chain alternative matches all 24 provided counterfactual annotations (72/72 fields). All nine exact frozen-v1 input twins match their full five-field expected results. One additional control has the same chain and artifact but a different cutoff; it matches as well. In the independent model, deleting and poisoning both annotation fields leaves all 30 inputs and results unchanged. A separate source audit at the pinned head and replay of the author consumers establish that neither annotation is read by those consumers; see the consumer audit below.

## Provenance and exposure

The supplied archive has 31733 bytes and SHA-256 `7a86aa035371b39bb86a10f2f8983df1887665769caf9c5240aaf23cf8f8b4fb`. Its 6/6 SHA256SUMS entries match and all four listed Git blob IDs were recomputed. The older 8 December export (SHA-256 `4edcd8f4c3961b60e2447c8726c19455f0dc12c95c3808fc192eecf4a6b80a90`) also passed its manifest (5/5). The base vector file, frozen v1 set and ERC text are byte-identical across those exports. Applying the supplied description patch to the earlier head yields the new head JSON byte for byte. These are checks on exports, not a fresh remote Git tree comparison. A separate review confirmed the PR head with git ls-remote as 376b992551f8cf7f03a2d9099e2c61fc41573fb4 at 21:28 UTC on 15 December 2026 and audited the consumers in the pinned Git tree, as described below.

The earlier review conclusions and the six intended correction indices were known. The annotation values and fixture descriptions were inspected during preparation. This is independent of author enforcement code, not blind. derive() reads only projected model inputs, not annotations, expected fields, names of cases or their descriptions; comparison occurs after the 30 v1 and 30 literal results are computed. The frozen twin calculation uses the same predicate before comparison with each twin expected object. No author code was used in the independent derivation. The author-consumer executions were performed separately, as reported in the consumer audit below.

## Input pins and reproduction

| Export-relative path | Bytes | SHA-256 |
|---|---:|---|
| `head/erc-8373.md` | 59669 | `2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c` |
| `head/pq-key-binding-v1.cutoff-vectors.json` | 42287 | `9d1c778454343c2e1d2aeef493731b3e1ba9ee6e883a292d0b4075d6662e840e` |
| `head/pq-key-binding-v2.revocation-asof-vectors.json` | 38795 | `0e5336fd9f385aa493570fcee8e4ea8b80155e25746c6504bf6a06a7b36cfcbc` |
| `base/pq-key-binding-v2.revocation-asof-vectors.json` | 38423 | `60277db1632fd62478ffeaacfca19e2afd2c9540b9c6fef9ea715dbf90c33d79` |

The four used input files are SHA-256 pinned. The script uses Python standard library only. It reports semantic JSON paths, before/after scalar values, and hashes of the description strings (rather than reprinting unrelated historical discussion references). It preserves the full independent traces, annotations and comparisons.

From a local Git repository with the two commits fetched:

```sh
head=376b992551f8cf7f03a2d9099e2c61fc41573fb4
base=b336f7b5a33164f07e3bbc5e72e88a510b7cc672
mkdir -p inputs/head inputs/base
git show "$head:ERCS/erc-8373.md" > inputs/head/erc-8373.md
for f in pq-key-binding-v1.cutoff-vectors.json pq-key-binding-v2.revocation-asof-vectors.json; do
  git show "$head:assets/erc-8373/$f" > "inputs/head/$f"
done
f=pq-key-binding-v2.revocation-asof-vectors.json
git show "$base:assets/erc-8373/$f" > "inputs/base/$f"
```

From the run directory:

```sh
python3 -I reproduce.py /path/to/inputs > reproduced.txt
cmp output.txt reproduced.txt
python3 -I -O reproduce.py /path/to/inputs > optimized.txt
cmp output.txt optimized.txt
sha256sum -c SHA256SUMS
```

## Semantic delta

The comparison uses JSON structure, not textual line counts. There are exactly 19 leaf differences: the description and decision/evidence/rule under whole_chain_v1 for zero-based indices 0, 1, 4, 5, 19, 20. The six old annotations all said REJECT/chain_malformed/unverifiable. The following table is derived from the new input and then compared to the new annotation.

| Index | t | R | Target A | B | max(R,A) | New v1 decision/rule/evidence |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 10 | 25 | 20 | 30 | 25 | `ADMIT/pre_baseline_legacy_admit/verified` |
| 1 | 24 | 25 | 20 | 30 | 25 | `ADMIT/pre_baseline_legacy_admit/verified` |
| 4 | 15 | 30 | 20 | 40 | 30 | `ADMIT/anchored_before_cutoff/verified` |
| 5 | 25 | 30 | 20 | 40 | 30 | `ADMIT/anchored_before_cutoff/verified` |
| 19 | 12 | 15 | 20 | 20 | 20 | `ADMIT/anchored_before_cutoff/verified` |
| 20 | 17 | 15 | 20 | 20 | 20 | `ADMIT/anchored_before_cutoff/verified` |

The other 24 whole_chain_v1 objects, all 30 expected objects and all case inputs are unchanged. All 24 present whole_chain_rule_gives values are unchanged. Six cases (23-28) omit that alternative. The current frozen v1 file is byte-identical to the one supplied on 8 December. The supplied base file is the same blob as the earlier base export. The complete base-to-head tree diff was confirmed in the separate source audit below.

## Normative derivation

L184: each anchored binding has activation boundary B=max(A,activated_at); a premature activation, non-forward binding anchor, decreasing activation boundary or wrong predecessor link makes the whole chain malformed in v1. The R<B exception starts at max(R,A), not at the artifact governing binding and not at the earliest malformed time regardless of t. Before max(R,A), disregard the offending revocation. R=B is allowed. Unanchored bindings take no part. L186-196: last eligible binding with B<=t; R<=t ends its authority without fallback. L190-192 and L259-268: resolve before C; classically verified pre-cutoff pre-baseline/in-force cases admit; revoked cases refuse; malformed evidence is unverifiable. L170 and L266 distinguish no binding from unavailable evidence; for all-unanchored/empty chain cases the fixture reason vocabulary projects respectively unverifiable/refuted. Diagnostic strings are reporting conventions, not an independently normative state. L294 confirms v1 global binding-malformation behavior and the R<B exception. The chain order, anchors, classical verification and revocation authenticity are stipulated, not checked.

For the literal whole-chain counterfactual, make every R<B malformed irrespective of t, without changing any other rule. This is not the live v1 profile or the v2 as-of profile. The alternative differs from live v1 only at 0,1,4,5,19,20. In every case where the alternative is present, the independently computed projection matches its three fields.

### All 30 annotation projections

| Index | v1 rule | Decision | Evidence | Base correct | Head correct |
|---:|---|---|---|---|---|
| 0 | `pre_baseline_legacy_admit` | ADMIT | verified | no | yes |
| 1 | `pre_baseline_legacy_admit` | ADMIT | verified | no | yes |
| 2 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 3 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 4 | `anchored_before_cutoff` | ADMIT | verified | no | yes |
| 5 | `anchored_before_cutoff` | ADMIT | verified | no | yes |
| 6 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 7 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 8 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 9 | `anchored_before_cutoff` | ADMIT | verified | yes | yes |
| 10 | `no_in_force_binding` | REJECT | refuted | yes | yes |
| 11 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 12 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 13 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 14 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 15 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 16 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 17 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 18 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 19 | `anchored_before_cutoff` | ADMIT | verified | no | yes |
| 20 | `anchored_before_cutoff` | ADMIT | verified | no | yes |
| 21 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 22 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 23 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 24 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 25 | `chain_malformed` | REJECT | unverifiable | yes | yes |
| 26 | `pre_baseline_legacy_admit` | ADMIT | verified | yes | yes |
| 27 | `anchored_before_cutoff` | ADMIT | verified | yes | yes |
| 28 | `binding_anchor_unavailable` | REJECT | unverifiable | yes | yes |
| 29 | `no_bindings_in_chain` | REJECT | refuted | yes | yes |

## Frozen v1 input twins

Exact twin means identical effective consumer_cutoff, bindings (including array order and members), artifact and revocations, after resolving document defaults. The v2 profile label is not an input to a v1 projection. Case names, prose and expected results are not used in matching. Search all 53 frozen cases, not only the recently appended ones. Missing revocations are normalized to an empty list.

| As-of index | Frozen v1 index | C | Derived rule | Full frozen expected match |
|---:|---:|---:|---|---|
| 1 | 42 | 100 | `pre_baseline_legacy_admit` | yes |
| 2 | 41 | 100 | `chain_malformed` | yes |
| 3 | 43 | 100 | `chain_malformed` | yes |
| 4 | 45 | 100 | `anchored_before_cutoff` | yes |
| 5 | 46 | 100 | `anchored_before_cutoff` | yes |
| 6 | 47 | 100 | `chain_malformed` | yes |
| 8 | 48 | 100 | `chain_malformed` | yes |
| 20 | 51 | 100 | `anchored_before_cutoff` | yes |
| 21 | 52 | 100 | `chain_malformed` | yes |

As-of index 23 and frozen v1 index 17 have identical chain and artifact, but C=100 versus C=1790000000. These are not exact input twins. In both, premature activation causes whole-chain malformation before the cutoff comparison (L184, L294). The independent projection matches the frozen five-field result and the three-field annotation. No whole-corpus rerun of 53 cases is claimed: only the matched pre-cutoff/malformation controls are evaluated.

## Description check

The revised description correctly separates annotations from v2 expectations; the v1 R<B exception starts at max(R,target A) (L184), not at the governing binding. Its six listed discriminants agree exactly with the calculated difference between live v1 and the literal alternative. L165-172 and L294 distinguish v2 as-of resolution from v1 and retain the same R<B start boundary. No published profile uses the literal whole-chain rule as its general R<B rule; this does not mean that no individual result can coincide. The description says v1 is frozen, consistent with L292 and L294. The correction does not change a normative input or a normative expected result.

## Consumer audit (observed at the pinned head)

The specification derives enforcement from anchored chain inputs and configured profile, not these fixture annotations (L137, L153-172, L184-196, L259-268). The independent code projects only binding, artifact, cutoff and revocation inputs. For all 30 cases it explicitly recomputes after removing both annotations and after replacing both with poison values; the input and full derivation are identical. These tests establish non-interference for this reproducer.

A separate source audit and replay were performed in a clone of the ERCs repository at the pinned head, with Python 3.13, on 15 December 2026. The observations below are reported from that execution, not produced by reproduce.py. The source audit established:

- `git diff --name-status base head` identifies only `assets/erc-8373/pq-key-binding-v2.revocation-asof-vectors.json` as modified.
- `git grep` for `whole_chain` outside `*.json` yields no hits.
- References to the as-of fixture occur in ERC L320 and assets README L114 and L128 (descriptive text), and in the two author consumers, `cutoff_enforce.py` (fixture path passed as an argument, loop at L326-342) and `asof_candidate.py` (L30-39). The consumers read only name, bindings, revocations, artifact, consumer_cutoff, profile and expected. Neither reads the two annotations.
- `test/CutoffVectors.t.sol` reads only the v1 cutoff vectors.

Both author scripts were run on the head file, the base file, and a copy with both annotations replaced by poison values. Each run reported 30/30; the three outputs for each script were byte-identical. Reported output SHA-256 values:

| Author consumer | Cases per run | SHA-256 (same for all three inputs) |
|---|---:|---|
| `cutoff_enforce.py` | 30/30 | `865332d0ca08d86b3197f980fa33f3b08fbefb5cb13a001ab0fd14dc95d588eb` |
| `asof_candidate.py` | 30/30 | `94f00e94b7aee70fd7d0a4514ff3f625dd4501d41e4d3bffea3c8dc170aa8fc2` |

Reproduction steps for the source audit, from a local repository with both commits fetched:

```sh
head=376b992551f8cf7f03a2d9099e2c61fc41573fb4
base=b336f7b5a33164f07e3bbc5e72e88a510b7cc672
fixture=assets/erc-8373/pq-key-binding-v2.revocation-asof-vectors.json

git diff --name-status "$base" "$head"
git grep -n -F whole_chain "$head" -- . ':!*.json' ':!**/*.json'
git grep -n -F pq-key-binding-v2.revocation-asof-vectors.json "$head" -- .
git ls-tree -r --name-only "$head" | grep -E '(^|/)(cutoff_enforce.py|asof_candidate.py|CutoffVectors.t.sol)$'
```

The no-hit grep returns exit 1. Inspect the consumers at the identified paths using git show at the pinned head, including their loaders and the lines above; classify text references separately from actual data reads. Inspect the Solidity fixture loader as well. This is necessary because generic field iteration could consume values without spelling their names.

Create temporary fixture copies outside the repository:

```sh
mkdir -p audit-inputs
git show "$head:$fixture" > audit-inputs/head.json
git show "$base:$fixture" > audit-inputs/base.json
python3 -I - audit-inputs/head.json audit-inputs/poison.json <<'PY'
import json
import sys
from pathlib import Path

src, dst = map(Path, sys.argv[1:])
data = json.loads(src.read_text(encoding="utf-8"))
for case in data["cases"]:
    for key in ("whole_chain_v1", "whole_chain_rule_gives"):
        if key in case:
            case[key] = "POISON_NOT_A_RESULT"
dst.write_text(json.dumps(data, ensure_ascii=True, indent=2) + "\n",
               encoding="utf-8")
PY
```

This snippet supplies an equivalent poison control, preserving absent annotations; it is not a transcript of the separate execution. Run the two pinned consumers in a disposable checkout at the pinned head for each of the three inputs. Pass the fixture path to `cutoff_enforce.py` as an argument; for `asof_candidate.py`, follow the loader at L30-39 and supply the fixture at the path it reads. Do not edit the pinned working tree. Capture stdout separately for each run, check 30/30, compare head, base and poison outputs byte for byte within each consumer, and compute SHA-256 on those outputs. The exact invocation of the separate execution and its output bytes are not included in this package; the commands above and the pinned consumer source provide the reproduction procedure. The audit is separate from the independent derivation and is not an assertion about arbitrary external consumers.

## Scope and classification

Annotation erratum, not a new normative behavior: the live v1 rule and v2 expected outcomes are not changed in the provided vector delta. The calculation does not establish actual signatures, anchors, complete history, full admission or all v1/v2 behavior. The separate consumer audit confirms non-use of the annotations by the author consumers at the pinned head.

## Reproduction controls

Both isolated modes (-I and -I -O) produced identical output from the pinned input-only tree. Each of the 4 used files was independently changed by appending one LF in each mode: all returned exit 2 with empty stdout. The record package uses ASCII and LF.
