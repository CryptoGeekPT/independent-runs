# ERC-8373 genesis boundary candidates, revision 2: D5 derivation

## Target

Fourteen unfrozen D3 candidates covering a genesis anchored after the
consumer cutoff with delayed activation, genesis at C-1 / C / C+1,
and controls with genesis before C and artifact at C or C+1. Both
`pq_key_binding.v1` and `pq_key_binding.v2` are evaluated separately.
Case numbers are one-based positions in the candidate `cases` array.
This is a new record; the earlier four-case record at `abc3b83` is
not changed. The first four case objects were compared separately
against revision 1 (`eb00621`, SHA-256
`d690b8066ad084a31a0e17100445c0b278b82bb937c57a2d917caf3755e8547b`):
all four are identical as parsed JSON objects. This comparison is not
part of the two-input reproducer.

| Repository | Commit | File | Bytes | SHA-256 | Git blob ID |
| --- | --- | --- | ---: | --- | --- |
| [ethereum/ERCs](https://github.com/ethereum/ERCs) | `82c4965764958e97a2d8bcd67e347d8c964bd4f3` | `ERCS/erc-8373.md` | 59171 | `827575113c0eb11ba9bed4838ee2f7fc11a134c9e5ba2aeb23651e65ac103fc5` | `94438e879c9a90dca6d3808c85cc6c92e9c476d8` |
| [babyblueviper1/invinoveritas](https://github.com/babyblueviper1/invinoveritas) | `a41525c4459078c7b3816ef9fc31263ba1224e68` | `examples/erc8373-d3-candidates/genesis-after-cutoff.candidates.json` | 11482 | `5ecf2e56456886403ee39ba5778b1f758e1a58be2594d11e5dbf91547e34ab75` | `4159aebaaf04b6e9f3f31d5fa631e88fecebba37` |

Both local file identities were verified. Commit-tree membership was
checked separately using Git, with the following commands run in the
respective repositories:

```sh
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:ERCS/erc-8373.md
git rev-parse a41525c4459078c7b3816ef9fc31263ba1224e68:examples/erc8373-d3-candidates/genesis-after-cutoff.candidates.json
```

The returned blob IDs were, respectively,
`94438e879c9a90dca6d3808c85cc6c92e9c476d8` and
`4159aebaaf04b6e9f3f31d5fa631e88fecebba37`, matching the table.
The script verifies local file identities, not commit-tree membership.

## Method

Derive from the pinned specification before comparing the proposed
candidate results. Prior exposure to the reported results is declared.
This is independence of calculation and implementation, not a blind
derivation. No reference enforcer is imported, called or executed.
All 28 profile/case derivations and counterfactuals are completed before
accessing `current_rule_gives`. Those fields are reported implementation
outputs, not frozen expectations and not normative authority. Descriptive
source metadata is not copied into the derivation record.

The model is deliberately scoped to one admitted, anchored genesis,
well-formed activation, no revocation, successor, terminal or holder-date
records, and an artifact with a proven anchor at or after the genesis
anchor. Classical verification, genesis possession and companion
validity where supplied are stipulated by the abstract inputs; companion
key equality is evaluated. The supplied history is assumed sufficient.
Unsupported input shapes fail explicitly. The script does not purport
to implement general cutoff enforcement.

Normative derivation, using one-based physical lines of the pinned ERC:

- L90: genesis proof of possession is required; successful admission is
  stipulated, not established from these abstract inputs.
- L181: activation boundary B = max(A, activated_at); if activated_at is
  absent, B = A. Cases 1-4 have A = 2000, B = 6000. Cases 5-14 have
  no activated_at. R is absent in all cases.
- L183, L185, L187-L191: before B the artifact is pre_baseline and no
  binding governs. At or after B the genesis is in_force, absent
  revocation. Activation is inclusive. A governing binding may exist
  even when an artifact is refused for lacking a required companion.
- L146, L152 and L258: v1 uses C alone. L156 and L258: no holder date
  applies in v2, so C_eff = C = 1000. L162: v2 keeps bindings anchored
  at or before t, including A = t; all these cases satisfy A <= t.
  The strict A < t holder-date applicability test is not the binding
  resolution test. The L167 future-binding exception is not needed.
- L132-L140, L259-L261: resolve authority before cutoff. Before C_eff,
  classical verification suffices for these cases. At or after C_eff,
  pre_baseline is refused regardless of a supplied companion. In_force
  admits only with a valid companion under the governing key. A valid
  companion under a key not in force cannot count.
- L267: a decision must state its profile and C, and H under v2 where
  applicable. The record carries profile, C, H and C_eff; the reported
  candidate fields do not assert these values.

### Status of compared fields

| Field | Status |
| --- | --- |
| `decision` | Derived from normative rules (uppercase vector representation) |
| `resolved` | Derived governing binding, represented by the vector's binding name or null |
| `evidence` | Inferred under stipulated completed checks; not assigned explicitly for every cutoff outcome |
| `rule` | Diagnostic projection, not a string prescribed by the normative rule |
| `resolution_reason` | Diagnostic projection, not a normative state or prescribed string (L193) |

**Evidence.** L265 supplies the three evidence values. L263 requires
unverifiable where a verifier cannot complete a step. Under the declared
assumptions, the required checks can be completed in these cases. Before
cutoff, classical verification is stipulated successful; after cutoff,
a matching valid companion under the governing key satisfies the rule.
These support verified. When an artifact at or after cutoff lacks the
required companion, its absence is established, not an unavailable
verification capability. The acceptance predicate fails (L136, L261);
refuted is inferred by exclusion of verified and unverifiable. Likewise,
a post-cutoff pre_baseline artifact lacks a governing key (L134, L259).
L126's missing-evidence language is about admission of authenticated
transitions, not this artifact cutoff check. The text does not state the
per-case evidence mapping verbatim. This is a scoped interpretation, not
a general rule that every REJECT is refuted.

The frozen v1 convention corroborates the inference and supplies the
diagnostic vocabulary: `assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json`
at `b9ec1192453f5d18b9ad9b45b4e04824dac17de4`, SHA-256
`a09c65f22775c5bbd8cc06ae34bc5bb2dc07e8e3be3f6c1f6a5ef5f81f0d7275`.
Its cases 1, 3 and 4 (one-based) respectively show verified pre-cutoff,
verified with a valid post-cutoff companion, and refuted without one.
Case 28 shows refuted at the cutoff while pre_baseline. These are
corroborating published conventions, not a third runtime input or an
oracle for the derivation. L193 separates normative states from reason
strings. Matching diagnostic labels is not proof that those strings
are normatively mandated.

No applicable clause requires the genesis anchor to precede C. L295
explains refusal of post-cutoff pre_baseline artifacts; it does not
forbid an admitted genesis anchored after C from governing at or after
B. Existing behavior is the normative category. No ambiguity affecting
the scoped state or admission decision was identified; the evidence
inference and diagnostic conventions remain explicitly qualified.

## Run

With Python 3, from this run directory, using the exact local files
specified above (POSIX shell or Git Bash):

```sh
python3 -I reproduce.py /path/to/erc-8373.md /path/to/genesis-after-cutoff.candidates.json > output.txt
sha256sum -c SHA256SUMS
```

The script uses only the standard library, reads local inputs and writes
ASCII JSON with LF to stdout. It has no network operations. Input sizes,
SHA-256 digests and Git blob IDs are verified before derivation. Key
clause locations are checked. The script does not execute Git or verify
commit-tree membership. A mismatch or unsupported input exits 2. A
completed comparison exits 0 even if a reported result differs; consult
the comparison counts. Use byte-preserving stdout redirection, not
Windows PowerShell 5 text redirection.

## Result

C = C_eff = 1000 and R absent in every case. Both profiles yield the
same scoped derivation. The first four cases have two compared fields;
the ten new cases have five. The derived binding name for cases 3 and 4
is `late-genesis`, not `genesis` (that is the name in cases 5-14).

| Case | A | B | t | Valid matching companion supplied | State | Resolved | Decision (v1 and v2) | A >= C denial | A > C denial |
| ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | 2000 | 6000 | 5999 | No | pre_baseline | null | REJECT | REJECT | REJECT |
| 2 | 2000 | 6000 | 5999 | Yes | pre_baseline | null | REJECT | REJECT | REJECT |
| 3 | 2000 | 6000 | 6000 | No | in_force | late-genesis | REJECT | REJECT | REJECT |
| 4 | 2000 | 6000 | 6000 | Yes | in_force | late-genesis | ADMIT | REJECT | REJECT |
| 5 | 999 | 999 | 999 | No | in_force | genesis | ADMIT | ADMIT | ADMIT |
| 6 | 999 | 999 | 999 | Yes | in_force | genesis | ADMIT | ADMIT | ADMIT |
| 7 | 1000 | 1000 | 1000 | No | in_force | genesis | REJECT | REJECT | REJECT |
| 8 | 1000 | 1000 | 1000 | Yes | in_force | genesis | ADMIT | REJECT | ADMIT |
| 9 | 1001 | 1001 | 1001 | No | in_force | genesis | REJECT | REJECT | REJECT |
| 10 | 1001 | 1001 | 1001 | Yes | in_force | genesis | ADMIT | REJECT | REJECT |
| 11 | 999 | 999 | 1000 | No | in_force | genesis | REJECT | REJECT | REJECT |
| 12 | 999 | 999 | 1000 | Yes | in_force | genesis | ADMIT | ADMIT | ADMIT |
| 13 | 999 | 999 | 1001 | No | in_force | genesis | REJECT | REJECT | REJECT |
| 14 | 999 | 999 | 1001 | Yes | in_force | genesis | ADMIT | ADMIT | ADMIT |

| Compared field | Matches / comparisons |
| --- | ---: |
| decision | 28/28 |
| resolved | 20/20 |
| evidence | 20/20 |
| rule | 28/28 |
| resolution_reason | 20/20 |
| Total | 116/116 |

All 28 profile/case comparisons match every field supplied: 8/8 two-field
comparisons and 20/20 five-field comparisons. IDENTICAL_RESULT means
identity across supplied fields, not every possible decision output.
The unreported fields in cases 1-4 are derived but not compared. No
state or decision ambiguity was identified within scope. The recorded
execution exits 0. Normal and optimized isolated Python produced
byte-identical output. Each separately modified input was rejected
with exit 2.

**D4 routing and counterfactuals.** The current candidates cover existing
behavior. They remain unfrozen pending review and disposition. Two
hypothetical rules denying genesis authority are evaluated against C,
not the artifact time or B. Under the stated single-genesis assumptions:

- A >= C: changes cases 4, 8 and 10 from ADMIT to REJECT in both profiles.
- A > C: changes cases 4 and 10 from ADMIT to REJECT in both profiles.
- Case 8 (A = C = t, valid companion) distinguishes the two formulations.
- Controls 12 and 14 retain ADMIT: A = C-1 although t >= C, with a
  valid companion. Controls 11 and 13 remain REJECT without one.

Either change is new normative behavior with a different admission
decision and requires a new profile. Unchanged decisions in these
counterfactuals do not imply unchanged evidence, reason or resolution.
Those outputs are not specified for either hypothetical rule. This
record does not choose between them or define a general next-profile
algorithm. A security-considerations statement without a new enforcement
condition is a separate option.

## Not checked

Classical or PQ signatures, genesis proof of possession, binding member
formats or admission, content-address recomputation, anchor proofs,
completeness or authenticity of supplied history, actual reference
enforcer behavior, Solidity, other conformance suites, and output fields
not present in `current_rule_gives`. The inference for evidence is not a
proof of a normative mapping for arbitrary failures. This record does
not establish that a late genesis belongs to the original classical
key holder or that the rule is secure or desirable. It does not freeze
any candidate or modify a published run.

## Files

- `README.md`: target, method, result, scope and provenance.
- `reproduce.py`: standalone derivation and separate comparison.
- `output.txt`: deterministic machine-readable JSON record.
- `SHA256SUMS`: SHA-256 of the three files above.
