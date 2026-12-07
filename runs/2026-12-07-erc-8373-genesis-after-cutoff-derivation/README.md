# ERC-8373 genesis after consumer cutoff: D5 derivation

## Target

Four unfrozen D3 candidates for a genesis binding anchored after the
consumer cutoff, with delayed activation. The normative baseline is
ERC-8373 at `82c4965764958e97a2d8bcd67e347d8c964bd4f3`.
The candidate vector revision is `eb00621c24de47a8e714dcb5053cffb5d4c6b473`.
Both `pq_key_binding.v1` and `pq_key_binding.v2` are evaluated separately.
Case numbers are one-based positions in the candidate `cases` array.

| Repository | Commit | File | Bytes | SHA-256 | Git blob ID |
| --- | --- | --- | ---: | --- | --- |
| [ethereum/ERCs](https://github.com/ethereum/ERCs) | `82c4965764958e97a2d8bcd67e347d8c964bd4f3` | `ERCS/erc-8373.md` | 59171 | `827575113c0eb11ba9bed4838ee2f7fc11a134c9e5ba2aeb23651e65ac103fc5` | `94438e879c9a90dca6d3808c85cc6c92e9c476d8` |
| [babyblueviper1/invinoveritas](https://github.com/babyblueviper1/invinoveritas) | `eb00621c24de47a8e714dcb5053cffb5d4c6b473` | `examples/erc8373-d3-candidates/genesis-after-cutoff.candidates.json` | 3174 | `d690b8066ad084a31a0e17100445c0b278b82bb937c57a2d917caf3755e8547b` | `90c4dd55243496e57e34c7069cdd1bcc731c5552` |

Both files were supplied locally and their exact identities verified.
Commit-tree membership was checked separately using Git, with the
following commands run in the respective repositories:

```sh
git rev-parse eb00621c24de47a8e714dcb5053cffb5d4c6b473:examples/erc8373-d3-candidates/genesis-after-cutoff.candidates.json
git rev-parse 82c4965764958e97a2d8bcd67e347d8c964bd4f3:ERCS/erc-8373.md
```

The returned blob IDs were, respectively,
`90c4dd55243496e57e34c7069cdd1bcc731c5552` and
`94438e879c9a90dca6d3808c85cc6c92e9c476d8`, matching the table.
The script verifies local file identities, not commit-tree membership.

## Method

Derive from the pinned specification before comparing the proposed
candidate results. The reviewer had prior exposure to the reported
results. This is independence of calculation and implementation, not a
blind derivation. No reference enforcer is imported, called or executed.
All eight profile/case derivations are completed before accessing any
`current_rule_gives` values. Those values are reported implementation
outputs in the input, not frozen conformance expectations and not
normative authority.

The model is deliberately scoped to one admitted, anchored genesis with
well-formed delayed activation, no revocation, successor, terminal or
holder-cutoff declarations, a proven artifact anchor, and the genesis
anchored at or before the artifact. Classical verification, genesis
possession and companion validity where supplied are stipulated by the
abstract inputs; companion key equality is evaluated. The supplied
history is assumed sufficient for the calculation. Unsupported input
shapes fail explicitly rather than expanding the model silently.

Normative derivation, using one-based physical lines of the pinned ERC:

- L90: genesis proof of possession is required; the model stipulates
  successful admission and does not prove it from these abstract inputs.
- L181: activation boundary B = max(anchor time, activated_at). In these
  cases A = 2000, activated_at = 6000, B = 6000; R is absent.
- L183, L185, L187-L188: before B the artifact is pre_baseline; at or
  after B the genesis is in_force, absent revocation. No other binding
  can govern. The activation boundary is inclusive (L191).
- L146, L152 and L258: v1 uses C alone. L156 and L258: v2 has no
  applicable holder date in these inputs, so C_eff = C = 1000. L162:
  the genesis is already anchored by t, so v2 as-of resolution retains
  it. The L167 future-binding classification exception is not needed.
- L132-L140, L259-L261: resolve authority before cutoff. Both times
  are at or after C_eff. A pre_baseline artifact is refused regardless
  of a supplied companion because there is no governing key. At B,
  a valid companion under the in-force key is sufficient under the
  stated assumptions; absence of such a companion leads to refusal.
- L193: normative states are separate from implementation diagnostics.
  The candidate `rule` labels are diagnostic projections used for the
  comparison, not literal strings prescribed by the normative clauses.
  L267 requires the decision to identify its profile and C. These are
  recorded here but are not asserted by the candidate result fields.

The applicable text has no condition requiring the genesis anchor to
precede the consumer cutoff. L295 explains why pre_baseline artifacts
at or after cutoff are refused; it does not forbid a subsequently
activated genesis from governing artifacts at or after its B. Thus the
normative category is existing behavior for these four candidates. No
ambiguity affecting their scoped outcome was identified. The category
is a judgment from reading the clauses, not inferred from agreement
with implementation output.

Comparison is limited to the two fields in `current_rule_gives`:
`decision` and `rule`. IDENTICAL_RESULT means both fields match, not
that evidence, resolution or every other output field was compared.
The derived state, resolved binding, applicability and assumptions are
recorded separately.

## Run

With Python 3, from this run directory, using the two exact local files
specified above (POSIX shell or Git Bash):

```sh
python3 -I reproduce.py /path/to/erc-8373.md /path/to/genesis-after-cutoff.candidates.json > output.txt
sha256sum -c SHA256SUMS
```

The script uses only the Python standard library, reads local inputs and
writes JSON to stdout. It has no network operations. Input sizes,
SHA-256 digests and Git blob IDs are checked before derivation. The
script checks the location of key clauses against the pinned text. It
does not execute Git or establish commit-tree membership. A mismatch or
unsupported input exits 2. A completed comparison exits 0 even if a
reported outcome differs. Use byte-preserving stdout redirection, not
Windows PowerShell 5 text redirection.

## Result

A = 2000, B = 6000, C = C_eff = 1000 and R absent in every case.
No holder date applies. Both profiles yield the same scoped derivation.

| Case | t | Stipulated companion | Derived state | v1 | v2 | Compared rule |
| ---: | ---: | --- | --- | --- | --- | --- |
| 1 | 5999 | Absent | pre_baseline | REJECT | REJECT | post_cutoff_no_valid_companion |
| 2 | 5999 | Valid, matching genesis key | pre_baseline | REJECT | REJECT | post_cutoff_no_valid_companion |
| 3 | 6000 | Absent | in_force | REJECT | REJECT | post_cutoff_no_valid_companion |
| 4 | 6000 | Valid, matching genesis key | in_force | ADMIT | ADMIT | valid_pq_companion |

All four cases match both reported fields under each profile: 8/8
profile/case comparisons. Existing behavior, identical compared result,
no ambiguity identified within scope. The recorded execution exits 0.
Normal and optimized isolated Python produced byte-identical output.
Each separately modified input was rejected with exit 2.

**D4 routing.** Adding these cases with their current derived results
would cover existing behavior. This record does not freeze them: their
final disposition remains open. A rule denying authority to a genesis
anchored at or after C would instead change case 4 from ADMIT to REJECT
under either current profile. This is new normative behavior with a
different admission decision, and belongs in a new profile. That
counterfactual does not prescribe an evidence status or diagnostic for
the proposed new rule. No claim is made about other inputs, including
A = C, which these four cases do not exercise. A security-considerations
clarification that adds no enforcement condition is a different option.

## Not checked

Classical or PQ signatures, genesis proof of possession, binding member
formats or admission, content-address recomputation, anchor proofs,
completeness or authenticity of supplied history, actual reference
enforcer behavior, Solidity, other conformance suites, and output fields
not present in `current_rule_gives`. This run establishes a scoped
normative result, not the security or desirability of the current rule.
In particular, it does not establish that a late genesis belongs to the
original classical key holder rather than a party that obtained that key.

## Files

- `reproduce.py`: offline normative derivation and separate comparison.
- `output.txt`: deterministic machine-readable JSON, with pinned inputs,
  profile, clauses, scope, classification and counterfactual impact.
- `SHA256SUMS`: SHA-256 of README, script and output.
