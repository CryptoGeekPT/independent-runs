# ERC-8373: terminal resolution and successor paths

Independent normative derivation. Scoped review, not an approval.

Head: `3308489354dfdb6ba305ca12db3ff5aad1d2549d`.
Base: `26d98cf60817ded11bf7a2fe56b964071fca908d`.
Previous reviewed head: `faf01463e31d5b9174f61fb0e491384856d90e91`.

[Pinned specification](https://github.com/ethereum/ERCs/blob/3308489354dfdb6ba305ca12db3ff5aad1d2549d/ERCS/erc-8373.md) | [Pinned assets](https://github.com/ethereum/ERCs/tree/3308489354dfdb6ba305ca12db3ff5aad1d2549d/assets/erc-8373) | [Previous specification](https://github.com/ethereum/ERCs/blob/faf01463e31d5b9174f61fb0e491384856d90e91/ERCS/erc-8373.md).

Record directory date: 2026-12-16. Calculation date: 2026-12-15.
This record supersedes the 12 December review for the PR, not the historical files or their timestamp.

## Result

| Family / array | Cases | Matching | Fields |
|---|---:|---:|---:|
| `successor-paths/anchor_finality_cases` | 9 | 9 | 15 |
| `successor-paths/held_rotation_admission_cases` | 9 | 9 | 23 |
| `successor-paths/recovery_distinct_key_cases` | 5 | 5 | 10 |
| `successor-paths/rotation_resolution_cases` | 5 | 5 | 10 |
| `successor-paths/succession_cases` | 32 | 32 | 71 |
| `terminal-message/cases` | 7 | 7 | 14 |
| `terminal-resolution/cases` | 63 | 63 | 103 |
| `terminal-signer/cases` | 14 | 14 | 28 |
| `terminal-signer/resolution_cases` | 9 | 9 | 15 |
| `terminal-transfer/cases` | 13 | 13 | 26 |
| Total | 166 | 166 | 315 |

All projected fields match (315/315). The later, separate comparison with five pinned author checkers matches 166/166 projected records. All 20 counterfactual modes discriminate at least one case. There is no observed text-versus-expected projection mismatch in these fixture models. This is not a full admission or cryptographic verifier.

## Provenance and exposure

The supplied archive has 134773 bytes and SHA-256 `fe1e9ec3a7478cb1499627a4b85aae0ff37c7e16201d36eb047e0cdb6f71b3e7`. All 21 entries in its SHA256SUMS match; all 17 listed Git blob IDs were recomputed from bytes. The previous export was also checked (24/24 manifest members). Applying the supplied complete delta to its ten affected previous files reproduces all ten current files byte for byte. This validates the exported delta, not the membership of files in a remotely obtained Git tree. A separate review confirmed the PR head with git ls-remote as 3308489354dfdb6ba305ca12db3ff5aad1d2549d at 21:28 UTC on 15 December 2026.

The prior accepted reproducer was reused as the implementation baseline; this is not a blind derivation. The author checkers were run at this head before calculation; all passed. Replay reports by other reviewers at 5a11271c and at this head were known before calculation. The previous record, current specification, fixture inputs and descriptive text, including the informative assets README, were read before calculation. No current expected result was used to decide a case. Current expected values are compared only after the independent results and counterfactuals have been calculated. The five current checker programs are invoked only at the subsequent comparison stage, not used to construct the independent predicates. Their interfaces were known from the previous record. No vector generator was executed.

## Inputs and reproduction

The six normative inputs and five comparison-only inputs are pinned below. `reproduce.py` checks SHA-256 on all files it uses, uses Python standard library only and exits 2 with no stdout on a pin failure. The specification pin fixes the text to which the explicitly coded rules refer; it is not interpreted as executable prose.

| Export-relative path | Bytes | SHA-256 |
|---|---:|---|
| `head/erc-8373.md` | 91875 | `41ab6eb76943d1ca5e8fb34b6b954d4beb8905117ef3b4b77a2cffb7eb93a748` |
| `vectors/head/pq-key-binding-v1.successor-paths-vectors.json` | 96159 | `82879ddb285c3a067bfaf38bbfb8c494bdafef81dd9bee3adb5abd44c4f422e4` |
| `vectors/head/pq-key-binding-v1.terminal-message-vectors.json` | 5525 | `8405c115f9d07249f5d5ad2aa2ba47aedf7840e949e7b86c44d3ae859b43d3d7` |
| `vectors/head/pq-key-binding-v1.terminal-resolution-vectors.json` | 42193 | `215f865a9a77e967c9a63566446b0f53699dc5d059ba6757c8b39ec43f8489d9` |
| `vectors/head/pq-key-binding-v1.terminal-signer-vectors.json` | 21557 | `6165badfe3c97372e46dcf0150e920fe6b45095426eba79bd7711a60caf18fa4` |
| `vectors/head/pq-key-binding-v1.terminal-transfer-vectors.json` | 8511 | `5d73334c5f20c6a85cfc135542c81fbfc1693c04bf679a8e8577229eefe74455` |
| `reference/head/successor_paths_check.py` | 16663 | `bc0b9ef24b23476f6b23666fb20095801aa04fa20883ec24b5c6d06c23465ad5` |
| `reference/head/terminal_message_check.py` | 3190 | `1d6a712e04e976d5b821cbf115da8ffa0c530e2ea07e77ad9d2e8ed186e3175e` |
| `reference/head/terminal_resolution_check.py` | 8925 | `2870791777b0666107e70a1201aa85f74928877a5de9e170a9f8e1543fe890d8` |
| `reference/head/terminal_signer_check.py` | 4903 | `16b2e577b3146c0c53fa68e46ae665fb66279bdaabc102ded6db2c57f0cad20a` |
| `reference/head/terminal_transfer_check.py` | 5767 | `beb09f1673de56d4ef2ffd1db5c626690bd56f0d0ef7a2858b51ed4998b68949` |

Export the pinned files into the layout above. For example, from a local repository with the commit fetched, the following commands produce the required input tree (not a live branch checkout):

```sh
commit=3308489354dfdb6ba305ca12db3ff5aad1d2549d
mkdir -p inputs/head inputs/vectors/head inputs/reference/head
git show "$commit:ERCS/erc-8373.md" > inputs/head/erc-8373.md
for f in terminal-resolution terminal-signer terminal-message terminal-transfer successor-paths; do
  n=pq-key-binding-v1.$f-vectors.json
  git show "$commit:assets/erc-8373/$n" > "inputs/vectors/head/$n"
done
for n in terminal_resolution_check.py terminal_signer_check.py terminal_message_check.py terminal_transfer_check.py successor_paths_check.py; do
  git show "$commit:assets/erc-8373/$n" > "inputs/reference/head/$n"
done
```

Run from the record directory with the input tree path (the above export commands can be run separately).

```sh
python3 -I reproduce.py /path/to/inputs --normative-only > normative.json
python3 -I reproduce.py /path/to/inputs > reproduced.txt
cmp reproduced.txt output.txt
python3 -I -O reproduce.py /path/to/inputs > optimized.txt
cmp optimized.txt output.txt
sha256sum -c SHA256SUMS
```

`--normative-only` neither needs nor reads reference/. The full run stages the pinned five checkers and normative inputs in a temporary directory and invokes the checker adapter only after the independent projection and expected comparison. This stage is separately labeled in output.txt; it is not a security sandbox for arbitrary third-party code. The run relies on the pinned sources. Every case has model inputs, independent trace and projected result, expected result and separate reference comparison. Indices below are zero-based and local to each array. Diagnostic strings are fixture vocabulary, not inferred states.

## Normative mapping and assumptions

| Model | Rules and evidence boundary |
|---|---|
| Ordinary resolution | L188-200: B <= t, R <= t ends authority, no predecessor fallback. The supplied chain is an abstract admitted chain; malformation and full binding authentication are not revalidated here. |
| Terminal resolution | L202-213: complete history through t, discard anchor-refuted records, apply anchor-verified authority outcomes at or before t; uncertainty, owner, other subtype, unlifted incident, held rotation, ordinary state in that order. Rule 4 uses the activation boundary, not the successor anchor alone. |
| Signer | L107, L129-131, L285-295: tip binding, PQ route, no classical fallback after a failed PQ signature; classical-only incident requires ownership and a fleet route. Entitlement, route and signature outcomes are stipulated, not established here. |
| Transfer | L234, L239-243, L281-295: authority before content, registry-chain positions, no effect of a refuted record. Block numbers proxy anchor times in these particular fixtures; no real timestamp or transfer proof is derived. The terminal steps alone do not admit a full successor. |
| Terminal message | L107, L129-131, L273: flat ASCII string records, SHA-256 of canonical JSON and domain-separated message, format and tip match. No actual PQ signature verification. |
| Successor paths | L233-263, L297-315: anchor finality, held rotation check, strictly later anchor time, member format, possession, terminal gate, recovery/rotation/succession and ownership. Only the predicates represented in the fixture are computed. |
| Ownership and finality | L297-315: finality and completeness are supplied model flags. For ownership, read the stipulated transfers in position order on the registry chain, not in timestamp order. No actual node, reorganization or state proof. |

The held-rotation tests use explicit anchor_time on the tip, candidate binding and held rotation. The fixture uses block number as its timestamp surrogate; same-block positions have equal anchor times. Positions are compared only for transfer/ownership predicates in the normative successor model. Step (2)(c) compares time inclusively, except the held binding itself, and step (3) compares time strictly. The previous reproducer used block number as a proxy for step (3); this record uses explicit anchor time. Step (2)(a,b), subject equality and unavailable admission predicates are stipulated in the successor-path models. Re-evaluation of a held binding is modeled as an admission outcome, not a persistent state-machine transition or proof that the held set is exhaustively constructed.

## Closure of findings

| Finding | Current evidence | Status in this scope |
|---|---|---|
| A6 / G1 | L225 retains held rotations, L234 step (2)(c) blocks every other successor at/after the hold and preserves its reason; L313 requires re-evaluation from step 1 and releases only on judgment. L208 preserves position_not_final too. Held-admission 0-8 and resolution 55-62 exercise the stated predicates. | Resolved in text and modeled results. |
| A3 / F2 | L15 and L368 include terminal records as well as revocation. L375 qualifies unlifted-for-this-artifact incidents and distinguishes missing evidence and held rotations from termination. | Resolved. |
| A1 / F5 | L251, L269 unchanged; resolution 43-45 now have successor k2 rather than k1; 46-48 are a refused-recovery history with no admitted successor or lift; 49-51 test admission before activation. Recovery distinct key 1-2 reject same key. | Resolved for the identified fixture inconsistency. |
| A2 / F1 | L200 now distinguishes the ordinary state from final application of the terminal rules; L192 and L202-209 agree. | Resolved. |
| A4 / N1 | L186 explicitly respects ordered rules and owner precedence; L227 distinguishes ending authority from a hold; L204-206 and L239-240 order the outcomes. | Resolved for the previous wording finding. |
| A5 | L251. | Open design question, unchanged; no position taken in this review. |
| A7 | Resolution, transfer and signer vector descriptions: signer rule no longer open, succession is defined, and authority uses the tip at position. Assets README L116-120 describes current sets. | Original description findings resolved. |

Previously closed F3, F4, F6, N2, R1, R2 and R3 remain closed in this scoped comparison. L202/L213/L234/L285-289 separate anchor, authority and completeness (F3); L213/L289/L291/L297 distinguish refuted positions from pending finality (F4); L234(2)(b) and L289/L293, transfer 6 (F6); L231-234 authenticate t_b before completeness (N2); L267 refers to (1)-(5) (R1); L186/L206/L375 name the terminal subtypes (R2); assets README L116 names (2,6,7) (R3). N1 is covered by A4 above.

### A6 and anchor-time witnesses

| Held-rotation admission index | First decisive step | Result |
|---:|---|---|
| 0 | 2(c) | `refuse/unverifiable` (`rotation_ownership_unverifiable`) |
| 1 | 2(c) | `refuse/unverifiable` (`position_not_final`) |
| 2 | 2(c) | `refuse/unverifiable` (`rotation_ownership_unverifiable`) |
| 3 | 8 | `admit/verified` |
| 4 | 8 | `admit/verified` |
| 5 | 2(c) | `refuse/unverifiable` (`rotation_ownership_unverifiable`) |
| 6 | 2(c) | `refuse/unverifiable` (`rotation_ownership_unverifiable`) |
| 7 | 3 | `refuse/refuted` |
| 8 | 3 | `refuse/refuted` |

Indices 5 and 6 have a hold at the candidate timestamp but at a later transaction or log index. Both refuse/unverifiable at (2)(c); replacing the comparison with position order admits both. Indices 7 and 8 have the candidate in the tip block, at a later transaction or log index. Both refuse/refuted at (3); position order admits both. Index 3 tests the self exception; index 4 is before the hold. Index 2 demonstrates succession is subject to the same hold. These are comparisons of anchor time, not a requirement to sort the list of holds; multiple simultaneous holds with different diagnostic reasons are not exercised. Resolution 61 preserves position_not_final; 59 and 62 keep earlier owner/incident precedence. The checks do not prove an implementation maintains or releases its persistent held set correctly.

### A1 recovery witnesses

| Index | Artifact time | Derived state | Binding |
|---:|---:|---|---|
| 43 | 250 | `in_force` | g1 |
| 44 | 450 | `authority_revoked` | none |
| 45 | 600 | `in_force` | b |
| 46 | 250 | `in_force` | g1 |
| 47 | 450 | `authority_revoked` | none |
| 48 | 600 | `authority_revoked` | none |
| 49 | 400 | `authority_revoked` | none |
| 50 | 499 | `authority_revoked` | none |
| 51 | 500 | `in_force` | b |

The previous export and current expected values for 43-45 were compared: all three expected objects are unchanged. Only the admitted successor key changes from k1 to k2. The independent computation gives the same three projections. The same-key negative model at 46-48 has no admitted b and no lift; the refusal itself is checked in recovery distinct key cases 1 and 2, not recomputed from these resolution-only inputs. At 49-51 the admitted recovery anchor is 400 and B_b is 500. The artifact stays revoked at 400 and 499; at 500 b governs. Changing rule 4 to use the successor anchor instead of B_b changes 49 and 50. The endpoint-equality mutant from the previous record is retired, since the normative positive now uses distinct keys; the same-key admission mutant and early-lift mutant test the applicable rules. The reachability diagnostic finds no explicitly same-key admitted recovery in the current resolution set. It cannot certify all stipulated histories reachable. Absolute owner-retirement controls still stipulate later bindings for negative precedence testing.

## Counterfactuals

A mode changes one predicate while retaining other model inputs. A discriminant means the projected field object changes, not necessarily the binary decision. The table enumerates every changed case; full before/after objects are in output.txt.

| Mode | Discriminating cases (family/array: indices) |
|---|---|
| `allow_same_key` | `successor-paths/recovery_distinct_key_cases`: 1, 2 |
| `bare_message` | `terminal-message/cases`: 0, 1, 5 |
| `exclusive_terminal` | `terminal-resolution/cases`: 1, 8, 15, 17, 23 |
| `ignore_2c` | `successor-paths/held_rotation_admission_cases`: 0, 1, 2, 5, 6 |
| `ignore_7k` | `successor-paths/recovery_distinct_key_cases`: 3, 4 |
| `ignore_8c` | `successor-paths/succession_cases`: 20, 22 |
| `ignore_chain` | `successor-paths/succession_cases`: 25, 26, 27; `terminal-transfer/cases`: 10 |
| `ignore_classical_owner` | `terminal-signer/cases`: 10, 11 |
| `ignore_hold` | `successor-paths/rotation_resolution_cases`: 2, 3; `terminal-resolution/cases`: 56, 57, 61 |
| `ignore_successor_finality` | `successor-paths/succession_cases`: 28, 29, 31 |
| `ignore_tip` | `terminal-message/cases`: 2; `terminal-signer/cases`: 8, 9; `terminal-signer/resolution_cases`: 7 |
| `ignore_transfer_completeness` | `successor-paths/succession_cases`: 16, 17 |
| `ignore_unknown` | `terminal-resolution/cases`: 23, 24, 29 |
| `inclusive_checkpoint` | `terminal-resolution/cases`: 38 |
| `lift_at_anchor` | `terminal-resolution/cases`: 49, 50 |
| `position_for_2c` | `successor-paths/held_rotation_admission_cases`: 5, 6 |
| `position_for_3` | `successor-paths/held_rotation_admission_cases`: 7, 8 |
| `retry_classical` | `terminal-signer/cases`: 12; `terminal-signer/resolution_cases`: 8 |
| `successors_only` | `terminal-resolution/cases`: 1, 2, 3, 4, 6, 8, 9, 15, 17, 18, 20, 21, 23, 24, 26, 27, 28, 29, 32, 33, 35, 36, 37, 38, 39, 40, 44, 47, 48, 49, 50, 56, 57, 59, 61, 62 |
| `verified_only` | `terminal-resolution/cases`: 17, 18, 21 |

In particular, ignoring (2)(c) changes held-admission 0,1,2,5,6. Position instead of time at (2)(c) changes 5,6; at (3) changes 7,8. The 20 modes are independent sensitivity checks, not proof of mutation completeness.

## Limitations

No real anchor verification, signatures, identity binding, checkpoint authentication, transfer-history completeness, timestamp guarantees, reorganization behavior, complete recovery authorization, actual PQ companion verification, or full binding admission is established here. The terminal-message calculation recomputes bytes, not signatures. A failure reason is a projection, not a fourth state. `history_through` is a fixture input, not a measured history bound. A1 reachability checks only the explicit endpoint-key premise. The record does not establish that the revised proposal preserves every frozen profile: no complete frozen corpus was supplied for that purpose. A5 remains open as design, without evaluation here.

## Reproduction controls

Both isolated modes (-I and -I -O) produced identical output from the pinned input-only tree. Each of the 11 used files was independently changed by appending one LF in each mode: all returned exit 2 with empty stdout. The normative-only output was also identical after deleting reference/ and equals the full output with the separate reference comparison removed. The record package uses ASCII and LF.
