# ERC-8373 v1 cutoff derivation

## Target

Repository: https://github.com/ethereum/ERCs

Published baseline: `b9ec1192453f5d18b9ad9b45b4e04824dac17de4`.
Candidate revision: `cdffe6a120735f48a018244048b8a5efec2db484` (PR
[#2317](https://github.com/ethereum/ERCs/pull/2317)).
Profile: `pq_key_binding.v1/cutoff-enforcement`. Cases are one-based
positions in the `cases` array, not protocol identifiers.

| Commit | File | Bytes | SHA-256 | Git blob ID |
| --- | --- | ---: | --- | --- |
| b9ec119 | `ERCS/erc-8373.md` | 47555 | `5df1ab58cc4cf8244258dc57640215573e9ab39840846a6c77224818c6a4c0de` | `0b765af04a7192bf2458dc23c5fcb15c06ac8859` |
| b9ec119 | `assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json` | 31321 | `a09c65f22775c5bbd8cc06ae34bc5bb2dc07e8e3be3f6c1f6a5ef5f81f0d7275` | `9b9ada6e5f596e3de0ac8ae73f2017794ce0a4d1` |
| cdffe6a | `ERCS/erc-8373.md` | 47986 | `ce17b6a375794f7f22e53c98937a79ff2a38387b1eff3ba5fb59e7f8ed41c2b4` | `3dda073818c35717bf625591434c880724301aa9` |
| cdffe6a | `assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json` | 42287 | `9d1c778454343c2e1d2aeef493731b3e1ba9ee6e883a292d0b4075d6662e840e` | `16b568c3867557d7745f4b9611bdc780d4cbe3f9` |

## Method

Verify the four input identities (size, SHA-256 and Git blob ID), and the
exact insertion at candidate L149 with all other ERC lines unchanged. Verify
that the first 41 cases and the file-level context are unchanged, including
the exact byte prefix through the last published case. Derive the 12
appended cases against the normative text at the baseline commit, before
comparing any derived results with their candidate expected fields. No
reference enforcer is imported or run. No case-number-specific verdicts
or expected classification counts are encoded in the derivation.

The scoped model assumes a supplied, authenticated and complete ordered
binding chain, authenticated revocation records, a proven artifact anchor
and valid classical verification. The abstract vector binding names and
content addresses identify bindings; omitted predecessor links are
stipulated by the supplied chain order, not cryptographically established.
All 12 artifacts are before the consumer cutoff and carry no PQ companion.
The script rejects cases outside this scope rather than extend the model.

- L146 and L149: compute B as max(anchor, activated_at), using the anchor
  if activated_at is absent. R is the earliest supplied revocation anchor
  for the binding, combining `revoked_at` with named `revocations` records.
  Case-level fields override file-level fields. Check the explicitly
  malformed activation and linearity conditions in L149. R < B is not an
  explicitly enumerated malformed-chain condition in that baseline clause.
- L151: select the last anchored binding with B <= t; if its R <= t, no
  binding governs and there is no predecessor fallback.
- L153, L155-L157 and L159: evaluate state predicates separately. The
  literal selection is recorded even if the R >= B invariant is violated.
  For a single first binding with R <= t < B, both pre_baseline and
  authority_revoked predicates apply if the latter is evaluated for that
  binding. Record both projected outcomes; do not treat the ADMIT path as
  a unique normative verdict. For a pending revoked successor the selected
  predecessor's R is distinct from the pending successor's R. There is no
  local predicate overlap in the selected context, but the disposition of
  the successor's R < B remains unspecified by L149.
- L224-L228, L230 and L232: project the state to evidence and decision.
  The exact off-chain reason/rule strings are reporting conventions using
  the published vector vocabulary, not strings mandated by those clauses.
  The baseline fail-closed rule for an unresolvable chain remains relevant
  when the invariant is violated; it is not assumed to be the unique
  interpretation of that violation.

Classification compares the literal L151 projection with all five expected
fields in the candidate vector. A full match is EXISTING_BEHAVIOR; the same
admission decision with differing fields is
SAME_DECISION_CHANGED_REASON_OR_EVIDENCE; a changed admission decision is
DIFFERENT_DECISION_LITERAL_L151. These are comparison labels, not assertions
that the old text unambiguously specified every matched result.

The candidate L149 addition is verified verbatim against the pinned ERC:

> A revocation anchored before its target's `B` (`R < B`) also makes the chain malformed, but only from the later of `R` and the target's anchor time: an artifact anchored at or after both is unverifiable, and one anchored earlier is resolved as if that revocation did not exist, because a revocation never changes the result for an artifact anchored before it. `R = B` is allowed and leaves that binding an empty in-force interval.

Each case identifies which aspect it exercises. The literal insertion is
not used to derive baseline results.

## Run

With Python 3, from this run directory (POSIX shell or Git Bash):

```sh
git clone -c core.autocrlf=false https://github.com/ethereum/ERCs.git ERCs
git -C ERCs fetch origin cdffe6a120735f48a018244048b8a5efec2db484
git -C ERCs worktree add --detach ../erc8373-baseline b9ec1192453f5d18b9ad9b45b4e04824dac17de4
git -C ERCs worktree add --detach ../erc8373-candidate cdffe6a120735f48a018244048b8a5efec2db484
python3 -I reproduce.py erc8373-baseline erc8373-candidate > output.txt
sha256sum -c SHA256SUMS
```

The Git acquisition step needs network access and availability of the
pinned commits; the script itself is offline and uses only the standard
library. A local copy of each pinned path also works without Git or network
access. The recorded execution used local copies of all four pinned
inputs; their commit-tree membership was separately verified during review.
The script checks file identities, not Git tree membership.

A successful run exits 0 even if the computed classification differs from
an earlier analysis. An input identity mismatch or unsupported input exits
2. The recorded output is ASCII JSON with LF line endings and a final LF;
use byte-preserving redirection (not Windows PowerShell 5 text redirection).

## Result

41 published cases unchanged; 12 appended cases; 31315 identical prefix
bytes through the end of the last published case. File-level context is
unchanged.

| Case | t | Literal L151 state | Literal decision / evidence | Candidate decision / evidence | Comparison |
| ---: | ---: | --- | --- | --- | --- |
| 42 | 25 | pre_baseline | ADMIT / verified | REJECT / unverifiable | Different decision |
| 43 | 24 | pre_baseline | ADMIT / verified | ADMIT / verified | Existing behavior |
| 44 | 35 | authority_revoked | REJECT / refuted | REJECT / unverifiable | Same decision, changed reason/evidence |
| 45 | 25 | pre_baseline | ADMIT / verified | REJECT / unverifiable | Different decision |
| 46 | 15 | in_force (genesis) | ADMIT / verified | ADMIT / verified | Existing behavior |
| 47 | 25 | in_force (genesis) | ADMIT / verified | ADMIT / verified | Existing behavior |
| 48 | 30 | in_force (genesis) | ADMIT / verified | REJECT / unverifiable | Different decision |
| 49 | 45 | authority_revoked | REJECT / refuted | REJECT / unverifiable | Same decision, changed reason/evidence |
| 50 | 29 | pre_baseline | ADMIT / verified | ADMIT / verified | Existing behavior |
| 51 | 30 | authority_revoked | REJECT / refuted | REJECT / refuted | Existing behavior |
| 52 | 17 | in_force (genesis) | ADMIT / verified | ADMIT / verified | Existing behavior |
| 53 | 20 | authority_revoked | REJECT / refuted | REJECT / unverifiable | Same decision, changed reason/evidence |

Totals: 6 full matches, 3 same decisions with a change from
`no_in_force_binding`/`refuted` to `chain_malformed`/`unverifiable`, and 3
changed decisions under the literal reading. Cases 42 and 45 have local
state predicate overlap; cases 43, 44, 46, 47, 48, 49, 52 and 53 violate
the R >= B invariant without overlap in the selected context; cases 50 and
51 exercise equality without that conflict. Cases 52 and 53 additionally
exercise revocation before the target anchor. Case 48 illustrates the
behavioral impact on a predecessor while the revoked successor is still
pending. Unchanged published expectations do not establish unchanged
behavior on previously uncovered inputs.

The recorded run exits 0. Normal and optimized isolated Python produced
byte-identical output. Each of the four separately modified inputs was
rejected with exit 2.

## Not checked

Signatures (including classical verification and revocation authentication),
anchor proofs, historical-state completeness, binding admission, terminal
or recovery statements, Solidity, v2 cases, and dynamic behavior of any
reference enforcer. The case inputs are abstract, not complete signed
statements. No claim is made that the supplied historical chain is complete
or that a revocation before its target is independently admissible. No
conclusion about general conformance
or current upstream state follows from this scoped comparison.

## Files

- `reproduce.py`: offline scoped normative derivation and comparison.
- `output.txt`: recorded machine-readable per-case derivation, including
  input identities, profile, revision, clause references, applicability,
  exceptions, ambiguity status, timing, projections and classification.
- `SHA256SUMS`: SHA-256 hashes of the README, script and output.
