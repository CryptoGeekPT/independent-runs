# ERC-8373 cutoff rejection evidence: PR #2330

## Target and status

Static normative derivation against ethereum/ERCs PR #2330 at
`7118deaf902d25a05c71cbbd74e3ec4820d8e260`, and the eight vector files
at `82c4965764958e97a2d8bcd67e347d8c964bd4f3`. All case indices below
are one-based array positions. Only `expected` is the frozen comparison
object; as-of `whole_chain_v1` and `whole_chain_rule_gives` annotations
are not used. This is a candidate record for the pinned head, not an
approval. The wording scope issue identified at 9fb2435 is closed by
7118dea, as demonstrated below.

## Inputs and provenance

Repository: https://github.com/ethereum/ERCs

The complete input paths, commit IDs, blob IDs, byte lengths and SHA-256
values are listed below and embedded in reproduce.py and output.txt.
The paths are relative to the repository root. Commit-tree membership
was verified separately as reported by the provider of the pinned inputs;
this reproducer verifies bytes and blob IDs, not membership in Git trees.
The PR head is available in ethereum/ERCs as `refs/pull/2330/head`.
This ref is mutable: use the pinned commit below, not whatever head it
may resolve to later. The membership checks below were reported as
verified separately; commands and returned blob IDs are provided for
repetition in a checkout containing the pinned commits.

- `ERCS/erc-8373.md`
  - Commit: `7118deaf902d25a05c71cbbd74e3ec4820d8e260`
  - Blob: `66493101ec23a88f329ab786e488efc87aafefef`
  - Bytes: 59876
  - SHA-256: `303314b52442133fcc17ed5456d0fa08d14336f108a92a7fcf539157f2362c8a`
- `assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `16b568c3867557d7745f4b9611bdc780d4cbe3f9`
  - Bytes: 42287
  - SHA-256: `9d1c778454343c2e1d2aeef493731b3e1ba9ee6e883a292d0b4075d6662e840e`
- `assets/erc-8373/pq-key-binding-v1.holder-cutoff-ignored-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `06c4983d12620ad5b648a55b5d5fbc0afd0b0e17`
  - Bytes: 2709
  - SHA-256: `3ffa18da9f74fafaece9aa3d7fe7f996425b18f8804e08540171912b261f802f`
- `assets/erc-8373/pq-key-binding-v1.revocation-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `1bbf648b7f4deddca94d24c1868f9e1d5c8577bf`
  - Bytes: 5282
  - SHA-256: `93ba4aa23aa30d46ced33832625eb7069ec34112497e275fa5fdfcc9a9f490f7`
- `assets/erc-8373/pq-key-binding-v1.rotation-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `37d15f9dc519ecb07b333264480a9e0d3f3e06c6`
  - Bytes: 5686
  - SHA-256: `7221aaa34c4b294f45e02d454ca9d0215cdc64c88a3fa6b92ed23ae21154305c`
- `assets/erc-8373/pq-key-binding-v2.holder-cutoff-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `fa10b3160ec9797e0c7e4581d463c27c6c6c9668`
  - Bytes: 22659
  - SHA-256: `658ad71c4ecdda2870da14163e4dc9f7bf6203c9806352dab3d60a819ac66037`
- `assets/erc-8373/pq-key-binding-v2.revocation-asof-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `2dcbd336d9b70008063dbbccdae5d9a6e3367053`
  - Bytes: 38423
  - SHA-256: `60277db1632fd62478ffeaacfca19e2afd2c9540b9c6fef9ea715dbf90c33d79`
- `assets/erc-8373/pq-key-binding-v2.revocation-order-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `d82ed1f20004400cc3edb0123e53ed04ef77d935`
  - Bytes: 6497
  - SHA-256: `3596c74149d9bf58e2cf4f07550cf3c5287469d8eb6c58c5a87c32db3156b8df`
- `assets/erc-8373/pq-key-binding.unknown-profile-vectors.json`
  - Commit: `82c4965764958e97a2d8bcd67e347d8c964bd4f3`
  - Blob: `a3c9f807bab8126a1874326b8c86083ab0440a2c`
  - Bytes: 4289
  - SHA-256: `372fa8b2162128b4fa4546be781e190c034a5c98d720486b55d0332d11d3f258`

Commit-tree checks (each command followed by its reported output):

```text
git rev-parse 7118deaf902d25a05c71cbbd74e3ec4820d8e260:ERCS/erc-8373.md
66493101ec23a88f329ab786e488efc87aafefef
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json
16b568c3867557d7745f4b9611bdc780d4cbe3f9
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding-v1.holder-cutoff-ignored-vectors.json
06c4983d12620ad5b648a55b5d5fbc0afd0b0e17
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding-v1.revocation-vectors.json
1bbf648b7f4deddca94d24c1868f9e1d5c8577bf
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding-v1.rotation-vectors.json
37d15f9dc519ecb07b333264480a9e0d3f3e06c6
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding-v2.holder-cutoff-vectors.json
fa10b3160ec9797e0c7e4581d463c27c6c6c9668
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding-v2.revocation-asof-vectors.json
2dcbd336d9b70008063dbbccdae5d9a6e3367053
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding-v2.revocation-order-vectors.json
d82ed1f20004400cc3edb0123e53ed04ef77d935
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:assets/erc-8373/pq-key-binding.unknown-profile-vectors.json
a3c9f807bab8126a1874326b8c86083ab0440a2c
```

The nine files match their pinned byte identities. The reproducer does
not fetch the PR or verify tree membership.

A separate comparison against the supplied 82c4965 ERC (59171 bytes,
SHA-256 `827575113c0eb11ba9bed4838ee2f7fc11a134c9e5ba2aeb23651e65ac103fc5`)
shows that the sole text addition is L140 and its following blank line.
That baseline file is not a replay dependency. A byte-level comparison
of the ERC at 9fb243579b3e44ae8de88ed3bbc16dafb01e9f94 and the final
pinned head shows that only L140 changed: the first sentence and the
C_eff sentence are unchanged; the second sentence now begins with
"For an `in_force` artifact at or after the cutoff, a companion that
is present...". All eight vector files are byte-identical across the
input sets. The earlier ERC is not a replay dependency.

## Method

All line references are to the pinned candidate ERC unless explicitly
identified as baseline. Expected results were visible before the
review; this is independent calculation, not blind derivation. No
reference implementation is imported, invoked or executed. The script
extracts only effective fixture inputs (case overrides or file defaults),
resolves all 134 records, then compares decision and evidence. Diagnostic
labels, case names, descriptions and annotations do not determine outcomes.

- L258: an unproven artifact anchor stops before resolution.
- L156, L259: an unsupported configured profile stops without fallback.
  Suite profile strings have fixture suffixes after `/`; only the name
  before that separator is used. This is fixture decoding, not a proposal
  for accepting alternate configured profile spellings.
- L183, L185, L187-195: distinguish a missing chain, empty chain, and
  a nonempty chain without anchored bindings. For each anchored binding,
  B=max(A,activated_at), defaulting to A. R is the earliest supplied
  revocation (including fixture revoked_at). Ignore unanchored bindings.
  List order represents the supplied authenticated chain. Check temporal
  malformations; R<B fails from max(A,R) in both profiles. v2 additionally
  limits other malformations to the as-of prefix (L164-169). Resolve the
  last eligible binding; no fallback after revocation. A later anchored
  binding can classify pre_baseline but cannot govern (L169).
- L148, L158-162, L260: v1 uses C. v2 takes the earliest max(S,A) among
  admitted declarations with A<t and C_eff=min(C,H); a present applicable
  non-integer stops. Revocation and rotation do not remove a holder date.
- L134-142, L261-265: apply the cutoff after resolution. For the evidence
  comparison, L140 now explicitly scopes its second sentence to an
  in_force artifact at or after the cutoff (C_eff in v2), as required
  by the ordered procedure. The earlier unqualified alternative is
  recorded below. An absent companion is
  different from a present unchecked companion. A checked valid companion
  under another key does not count. Successful verification is stipulated
  for admitted paths; it is not cryptographically performed here.

## Result and necessity of the clauses

134 cases: 62 admitted, 72 rejected. All 134 decision/evidence pairs
agree with the frozen expected fields (268/268 fields). Of the 72
rejections, 30 are within the paragraph's scope, 42 outside it. All
30 within scope match: 29 refuted and one unverifiable. None of the
62 admissions has an unchecked companion. This is coverage over the
eight supplied suites, not a proof over all possible inputs.

The following witness lists show which frozen cases exercise each
part of L140. Removing a part would remove its explicit evidence
assignment here; this is not a claim that no other clause could imply
that assignment. Abbreviations refer to the full pinned filenames above.

| Clause / shape | Count | Witnesses |
|---|---:|---|
| pre_baseline at or after cutoff | 3 | v1 cutoff 28,29,30 |
| authority_revoked regardless of cutoff | 11 | v1 cutoff 10,16,31,36,38,51; v1 revocation 3,4,6; v2 asof 11; v2 order 5 |
| no binding at all | 2 | v1 cutoff 17; v2 asof 30 |
| in_force post-cutoff, absent companion | 10 | v1 cutoff 4; v1 holder-ignored 2; v2 holder 1,5,6,8,10,13,14,15 |
| in_force post-cutoff, checked invalid | 1 | v1 cutoff 5 |
| in_force post-cutoff, valid under wrong key | 2 | v1 cutoff 6; v1 rotation 7 |
| required companion present but unchecked | 1 | v1 cutoff 7 |
| C_eff substitution | 7 of the 30 | v2 holder 1,6,8,10,13,14,15 |

For the eight v2 holder rejections in scope, C_eff is 500 in cases
1,6,13,14,15; 700 in cases 8,10; 1000 in case 5. Seven have t<C
but t>=C_eff, so comparing against C alone would not give the same
result. Case 5 is a control. All have C=1000.

## Outside the paragraph

All 42 causes below are derived from supplied fixture inputs, not from
frozen diagnostic or evidence labels. The frozen evidence is consulted
only for comparison. These are conditional on the fixture abstraction.
The code records the cause, timing intervals considered and clauses in
each machine-readable record; it does not invent an in-force state
where resolution stops. A malformed holder date can stop after state
resolution but before cutoff evaluation.

| Cause | Count | Witnesses |
|---|---:|---|
| activated_at < anchor | 5 | v1 cutoff 18; v2 asof 14,15,25,26 |
| B earlier than predecessor B | 3 | v1 cutoff 40; v2 asof 18,19 |
| R < B at or after max(A,R) | 15 | v1 cutoff 42,44,45,48,49,53; v2 asof 3,4,7,8,9,22,23; v2 order 1,3 |
| artifact anchor unavailable | 3 | v1 cutoff 33,34,35 |
| binding anchor unavailable | 3 | v1 cutoff 22,23; v2 asof 29 |
| chain unavailable | 1 | v1 cutoff 13 |
| malformed applicable holder date | 6 | v2 holder 17,18,19,20,21,23 |
| unknown profile | 6 | unknown-profile 1-6 |

A null chain and a nonempty chain without anchors prevent resolution;
these are distinct from an explicitly empty chain. L183 and L265
support the former interpretation; the fixtures stipulate availability,
not independently authenticated history. No reliance on frozen labels
was needed to identify the 42 stopping causes in this model.

## Classification and ambiguity

Normative category: explicitation of what the frozen vectors already
fix (existing behavior within the frozen corpus), not the D4 exception
for resolving a contradiction or an untreated invariant violation.
Behavioral impact: identical on the compared decision/evidence fields
of the frozen corpus. This classification does not establish identity
of behavior on untested inputs or uniquely determined prior evidence
semantics. The previous text named the evidence vocabulary (baseline
L265) and incomplete-step outcome (baseline L263), but did not assign
refuted expressly to all cutoff rejections. An alternative reading
could treat absent companion as missing evidence under L126. That
sentence concerns transition verification, not the artifact cutoff;
the ordered cutoff procedure and frozen expectations support refuted
for the completed rejection and unverifiable for a required check
that cannot be completed. L140 makes that distinction explicit.

Ambiguity status: CLOSED for the second sentence's scope at 7118dea.
At 9fb2435 the first sentence assigned refuted to pre_baseline
post-cutoff, authority_revoked and empty-chain refusals. The second
sentence, read literally without a guard, assigned unverifiable to any
present unchecked companion, even on those paths. The ordered procedure
(L261-263) does not require checking a companion on those paths. The
unqualified reading could also reach an in_force pre-cutoff admission.
No frozen vector exercises these combinations.

The output preserves the five synthetic scope witnesses in both profiles,
kept separate from frozen counts: pre_baseline post-cutoff, revoked,
empty chain, in_force pre-cutoff and in_force at cutoff, each with a
present unchecked companion. The historical unqualified reading at
9fb2435 differs from the ordered procedure in eight of the ten witnesses;
the other two are controls. The `evidence_conflict` field refers to this
historical reading. The scoped second sentence at 7118dea is applicable
only to the two in_force at-cutoff controls. It assigns unverifiable to
both, in agreement with the ordered procedure. On the other eight paths
it makes no evidence assignment (JSON null), so the ordered procedure
and the first sentence where applicable continue to govern. There are
zero scoped evidence conflicts. The output explicitly records both heads
and both sets of results. These witnesses are not conformance expectations.
The closure is specific to the identified scope issue, not a proof of
absence of every possible normative ambiguity.

The correction makes the intended ordered reading explicit without
changing the frozen results. This record assesses the pinned wording;
it is not a GitHub approval.

## Reproduction

Use Python 3, standard library only. Place the nine exact pinned files
in a directory preserving their repository-relative paths, then run:

```
python -I reproduce.py INPUT_DIRECTORY > output.txt
```

The output is ASCII JSON with LF line endings. Exit 0 means every
compared pair agrees, exit 1 means a comparison differs, exit 2 means
input identity or fixture processing failed. The script is deliberately
restricted to the pinned inputs; it is not a general verifier.

## Not checked

No cryptography, artifact content-address recomputation, real anchor
proofs, statement admission, terminal or recovery history, chain
completeness, authenticated predecessor links, implementation execution,
Solidity or other vector suites. Fixture list order and companion flags
are stipulated. Actual key lengths and proof bytes are not validated.
The synthetic witnesses do not establish how any implementation handles
them. No assessment of as-of annotation correctness is made here.
