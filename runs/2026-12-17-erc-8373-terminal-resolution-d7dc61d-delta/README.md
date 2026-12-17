# ERC-8373 | Successor admission at equal anchor times

Independent normative derivation for PR #2361, 17 December 2026.
This delta extends the [16 December record at 3308489][prior] with two cases.
The earlier record and its timestamp stand unchanged.

**168/168 cases and 320/320 projected fields match the vectors.** All 166
previous rows match the published output. The five reference checkers agree
on 168/168 cases in a separate comparison. Four ordering counterfactuals
distinguish anchor time from block number and position.

## Two new cases

Indices are zero-based within `successor-paths/held_rotation_admission_cases`.
The [admission procedure][admission] stops at the first failed check (L231).
Both fixtures stipulate a verified successor anchor, a complete terminal
history and no unresolved terminal authority (L229-234). Anchors are final
unless stated otherwise ([L297][finality]). Subject equality is stipulated.

| Case | Candidate binding | Other record | First failing step | Decision | Evidence |
|---|---|---|---|---|---|
| [H, 9][h] | Block 1800, time 1800 | Held rotation in block 1801, time 1800 | (2)(c) | `refuse` | `unverifiable` |
| [T, 10][t] | Block 1001, time 1000 | Tip in block 1000, time 1000 | (3) | `refuse` | `refuted` |

**H.** The identity state already contains a hold on a different rotation
(L225). Step (2)(c) asks whether its anchor time is at or before the
candidate's (L234). Since `1800 <= 1800`, the consumer refuses the binding
in the earlier block and preserves the hold's reason,
`rotation_ownership_unverifiable` ([L313][hold]). This decision assumes the
hold is already known. The fixture does not model reopening a prior admission.

**T.** The held set is empty. The candidate names the tip as predecessor,
but step (3) requires a strictly later anchor time (L235). The test
`1000 > 1000` fails even though the block number increased. The vector
specifies no separate reason field.

### What changes under a different ordering

Each run replaces the ordering key at one step only across all 11 held
admission cases. The inclusive hold test, strict tip test, self exception
and ownership checks stay in place. Position order compares block number,
transaction index and log index on the same chain ([L291][positions]).

| Replacement | Step | Changed indices | New outcome in every changed case |
|---|---|---|---|
| Block number | (2)(c) | 9 | `admit/verified` |
| Block number | (3) | 10 | `admit/verified` |
| Position | (2)(c) | 5, 6, 9 | `admit/verified` |
| Position | (3) | 7, 8, 10 | `admit/verified` |

Block number misses the hold in H because `1801 <= 1800` is false. In T it
accepts `1001 > 1000`. In each alternative the remaining checks pass.
The ordinary rotation has verified possession, predecessor PQ continuity,
no recovery or applicable terminal constraint, and the same owner with a
complete, empty transfer history (L236-241, [L258-263][ordinary]).
Cases 5 to 8 distinguish transaction or log order within one block.
Only H and T distinguish block number from time.

### Chain model

The [vector description][description] sets `chainId` to 1 and calls the last
two cases synthetic. Ethereum mainnet requires each child block's timestamp
to exceed its parent's (Ethereum Execution Specifications, Prague
`fork.py`, `validate_header`, [lines 376-377 at 125048f8][execspecs]). Equal timestamps in adjacent
blocks cannot occur there. The ERC permits non-decreasing timestamps on a
registry chain ([L213][history]). The [assets README, L120][assets] describes
the adjacent-block tie under that assumption. H and T exercise that model.

## Continuity and comparison

| Family | Identical previous rows | New rows | Matching cases | Matching fields |
|---|---:|---:|---:|---:|
| Terminal resolution | 63 | 0 | 63 | 103 |
| Terminal signer | 23 | 0 | 23 | 43 |
| Terminal message | 7 | 0 | 7 | 14 |
| Terminal transfer | 13 | 0 | 13 | 26 |
| Successor paths | 60 | 2 | 62 | 134 |
| Total | 166 | 2 | 168 | 320 |

The prior independent model supplies the calculation for the unchanged
text. The two comparisons in `successor_admission` now share an ordering
helper so each can be varied separately. The prior results, the new case
descriptions and the intended counterfactual effects were known in advance.

1. Pin the specification and five vector files. Strip all `expected*` fields,
   names, descriptions and notes recursively. Derive the cases and calculate
   the four counterfactuals without checker code or published output.
2. Compare projections with the expected objects, counting scalar leaves,
   including nested artifact fields. H adds three fields and T adds two.
3. Match every old row by group and index against [the prior output][output],
   including inputs, name, full derivation, projected and expected results.
   Compare the shared transfer separately. Only the two appended rows are
   exempt. The output retains both new rows and per-group counts.
   `previous_groups_sha256` hashes the matching group prefixes encoded by
   Python `json.dumps` with sorted keys, ASCII escaping and separators
   `(',', ':')`. It differs from the digest of the complete prior file.
4. Only then load the five pinned author checkers in a separate Python
   process. Compare each checker's projected result with the derivation
   using the same stripped input. No checker supplies a normative predicate.

The [previous scope and limitations][prior] still apply. The model accepts
stipulated evidence. It does not authenticate anchors, establish history
completeness, verify signatures or maintain a live held set. In the separate
terminal-transfer family, block numbers still stand in for absent timestamps
as in the prior record. The successor comparisons here use explicit anchor
times. No change to a previous case or to ERC wording is inferred.

## Provenance

- Previous head [3308489354dfdb6ba305ca12db3ff5aad1d2549d][base].
- Reviewed head [d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c][head].
- Squash merge [6c3989e32c3ece7ba84730363a2611f4c25c0f16][merge] on
  17 December 2026 at 10:08:34 UTC. A separate Git comparison confirmed
  one commit since the previous head and byte identity of
  `ERCS/erc-8373.md` and `assets/erc-8373` between the reviewed head and
  the merge. The reproducer operates on exported files.

The input archive contains 100514 bytes with SHA-256
`c0fe0bc3160e0e1f327e44f37d970d7c014c302ca82d3ca258ed7523b229f3d6`.
All 18 sizes, SHA-256 values and Git blob IDs in `PINS.txt` were checked,
as were the three entries in the prior record's `SHA256SUMS`.
The [specification][spec] matches the previous pin and has Git blob
`be341c1fac99f444c66e8ec7c275171e16f9ceef`.

The supplied patch touches the assets README, successor-paths JSON and
[successor checker][checker]. Reversing it restored the prior vector and
checker hashes. Applying it again reproduced all three head files byte for
byte. The JSON changes are confined to the description and H and T.
The checker adds two block-number alternatives. The other four vector files
and four checkers retain their previous SHA-256 values.

## Reproduction

Use Python 3 with the standard library only (tested with CPython 3.12.16).
Run from this directory. Set `inputs` to the extracted directory containing
`head`, `prev-record` and `reference`, or build the minimal export below.

```sh
sha256sum -c SHA256SUMS
python3 -I reproduce.py "$inputs" > reproduced.txt
cmp output.txt reproduced.txt
python3 -I -O reproduce.py "$inputs" > optimized.txt
cmp output.txt optimized.txt
python3 -I reproduce.py "$inputs" --normative-only > normative.json
```

The last command requires only the specification, five vector files and
prior output. It omits just `reference_comparison`. Full mode additionally
requires all five checker files and checks the seven supplementary export
files if present. A missing required input, pin failure or comparison
mismatch exits 2 with diagnostics on stderr and empty stdout.

### Minimal export from local Git repositories

Set `ercs` and `runs` to the two clones containing the indicated commits.
Use a fresh input directory. Git is only needed for this export.

```sh
set -eu
inputs=$(mktemp -d)
head=d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c
record=f06e7eb5588f693da54e54bd273a878a6afd5cff
prior=runs/2026-12-16-erc-8373-terminal-resolution-3308489
mkdir -p "$inputs/head/vectors" "$inputs/reference" "$inputs/prev-record"
git -C "$ercs" show "$head:ERCS/erc-8373.md" > "$inputs/head/erc-8373.md"
for family in terminal-resolution terminal-signer terminal-message terminal-transfer successor-paths
do
    v=pq-key-binding-v1.$family-vectors.json
    c=$(printf '%s' "$family" | tr '-' '_')_check.py
    git -C "$ercs" show "$head:assets/erc-8373/$v" > "$inputs/head/vectors/$v"
    git -C "$ercs" show "$head:assets/erc-8373/$c" > "$inputs/reference/$c"
done
git -C "$runs" show "$record:$prior/output.txt" > "$inputs/prev-record/output.txt"
```

The following Git checks are separate from the model calculation.

```sh
base=3308489354dfdb6ba305ca12db3ff5aad1d2549d
merge=6c3989e32c3ece7ba84730363a2611f4c25c0f16
git -C "$ercs" rev-list --count "$base..$head"
git -C "$ercs" diff --name-status "$base" "$head"
git -C "$ercs" diff --exit-code "$head" "$merge" -- ERCS/erc-8373.md assets/erc-8373
```

[prior]: https://github.com/CryptoGeekPT/independent-runs/tree/f06e7eb5588f693da54e54bd273a878a6afd5cff/runs/2026-12-16-erc-8373-terminal-resolution-3308489
[output]: https://github.com/CryptoGeekPT/independent-runs/blob/f06e7eb5588f693da54e54bd273a878a6afd5cff/runs/2026-12-16-erc-8373-terminal-resolution-3308489/output.txt
[base]: https://github.com/ethereum/ERCs/commit/3308489354dfdb6ba305ca12db3ff5aad1d2549d
[head]: https://github.com/ethereum/ERCs/commit/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c
[merge]: https://github.com/ethereum/ERCs/commit/6c3989e32c3ece7ba84730363a2611f4c25c0f16
[spec]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/ERCS/erc-8373.md
[admission]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/ERCS/erc-8373.md#L225-L241
[finality]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/ERCS/erc-8373.md#L297
[hold]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/ERCS/erc-8373.md#L313
[positions]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/ERCS/erc-8373.md#L291
[ordinary]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/ERCS/erc-8373.md#L258-L263
[history]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/ERCS/erc-8373.md#L213
[description]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/assets/erc-8373/pq-key-binding-v1.successor-paths-vectors.json#L2
[h]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/assets/erc-8373/pq-key-binding-v1.successor-paths-vectors.json#L3494-L3551
[t]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/assets/erc-8373/pq-key-binding-v1.successor-paths-vectors.json#L3552-L3596
[assets]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/assets/erc-8373/README.md#L120
[checker]: https://github.com/ethereum/ERCs/blob/d7dc61d9fe8eba2ec488a7e4a4bde3fe2043929c/assets/erc-8373/successor_paths_check.py
[execspecs]: https://github.com/ethereum/execution-specs/blob/125048f8fdac4439621b294bb935c43d5dc1784f/src/ethereum/forks/prague/fork.py#L376-L377
