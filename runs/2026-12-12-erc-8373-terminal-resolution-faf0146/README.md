# ERC-8373: terminal resolution and successor paths at faf01463

Independent normative derivation, 2026-12-12. This is a scoped review of
PR 2361, not an approval, security certification or full verifier.

Head: `faf01463e31d5b9174f61fb0e491384856d90e91`.
Merge base: `26d98cf60817ded11bf7a2fe56b964071fca908d`.
Previous reviewed head: `9430a5b263d7746ba8ea2d6ed73654ae81e87907`.
Master context only: `5e3b94f9487900962002d7daa7b3310e799a78e3`.

[Specification at the reviewed head](https://github.com/ethereum/ERCs/blob/faf01463e31d5b9174f61fb0e491384856d90e91/ERCS/erc-8373.md).
[Assets at the reviewed head](https://github.com/ethereum/ERCs/tree/faf01463e31d5b9174f61fb0e491384856d90e91/assets/erc-8373).

This record supersedes the earlier derivation for the previous head for
purposes of reviewing the current proposal. It does not alter that historical
record or its timestamp. All line numbers below refer to the pinned head.
The review is fixed to the supplied export and the time of head confirmation.

## Result and scope

| Facet / section | Cases matched | Expected scalar fields matched |
|---|---:|---:|
| Terminal resolution / cases | 55/55 | 91/91 |
| Terminal signer / cases | 14/14 | 28/28 |
| Terminal signer / resolution_cases | 9/9 | 15/15 |
| Terminal message / cases | 7/7 | 14/14 |
| Terminal transfer / cases | 13/13 | 26/26 |
| Successor paths / succession_cases | 32/32 | 71/71 |
| Successor paths / recovery_distinct_key_cases | 5/5 | 10/10 |
| Successor paths / anchor_finality_cases | 9/9 | 15/15 |
| Successor paths / rotation_resolution_cases | 5/5 | 10/10 |
| Total | 149/149 | 280/280 |

All 149 modeled results match the current `expected` objects, including
the two `expected_artifact` projections in succession. A separate comparison
with the five author checkers yields 149/149 matching projections, after the
independent calculation and the expected-value comparison. Seventeen
independently selected counterfactuals each change at least one result.

**Important qualification:** this is exact agreement on the conditional
models, not 149 unconditional admissible histories or closure of all text
findings. The held-rotation admission gap (A6) is the principal normative
issue, followed by the residual Abstract and Rationale conflict (A3).
Three resolution cases
retain an input recovery to the same PQ key as its predecessor, contrary to
new admission step (7)(i). Their conditional results are reproduced, but
one result changes if the inadmissible recovery is removed. See A1 below.
The result counts must not be used to dismiss these observations.

## Input identity and reproduction

The supplied export archive is 192103 bytes, SHA-256
`89db68cbb41c3f987a8d46a522268beaf04a242712757d0d62313e285171022a`.
Its internal manifest has 24 entries, all verified before reading the
specification or fixtures. All 19 Git blob IDs stated in the export pins were
recomputed from the Git blob header and bytes and matched. Applying the
supplied specification diff to the previous specification yielded the exact
new specification bytes. This establishes consistency of the supplied export.
The exported files were taken by git from commit faf01463, and the PR head was confirmed with git as faf01463 at 12:40 UTC on 12 December 2026.

The normative calculation reads exactly six pinned files. The comparison-only
stage uses five additional pinned checker files. Their SHA-256 values are in
`reproduce.py`, and the following Git blob IDs identify the exported files.

| Export path | Git blob ID |
|---|---|
| head/erc-8373.md | fb0bd462262783e1875c307e08814c90a0c2d9d7 |
| vectors/head/pq-key-binding-v1.terminal-resolution-vectors.json | 555309387e5a65fea943cda3f366aef69102a470 |
| vectors/head/pq-key-binding-v1.terminal-signer-vectors.json | 3b2f93850386cb09e86a0fb9fc66f3590a45db00 |
| vectors/head/pq-key-binding-v1.terminal-message-vectors.json | 796564f6a65d41a3122b2e1c8102ddd3c23d8ad7 |
| vectors/head/pq-key-binding-v1.terminal-transfer-vectors.json | 57546f7e4ff15996cd8711c07bc36f191b8b8631 |
| vectors/head/pq-key-binding-v1.successor-paths-vectors.json | 87b711858024e80baf408094647f01fe1ef8ad46 |
| reference/head/terminal_resolution_check.py | 18f23caf45403ada1dac4d3d00fb42cc8db349f7 |
| reference/head/terminal_signer_check.py | 95322add32ad3d042a52a2318686b91a089cc75f |
| reference/head/terminal_message_check.py | 63c6eeb3b7e8fada00a7a6acc2499da93d612029 |
| reference/head/terminal_transfer_check.py | 4be6b5eff7b80f05ad26d5a586e9e383b27c85ca |
| reference/head/successor_paths_check.py | 47c1c665fb3d6f707985f97c93a83833c7bdf055 |

The other recovery assets, generator, asset README and historical text files
were not used to compute the 149 verdicts. The supplied historical text and
specification diff were used for the textual change review.

A reader can reproduce from a Git export of the exact reviewed commit. With
the commit present in a local ERCs clone, from the clone root, use a fresh
export directory (shell example):

```sh
head=faf01463e31d5b9174f61fb0e491384856d90e91
export_root=$(mktemp -d)
mkdir -p "$export_root/head" "$export_root/vectors/head" "$export_root/reference/head"
git show "$head:ERCS/erc-8373.md" > "$export_root/head/erc-8373.md"
for f in terminal-resolution terminal-signer terminal-message terminal-transfer successor-paths; do
    n="pq-key-binding-v1.$f-vectors.json"
    git show "$head:assets/erc-8373/$n" > "$export_root/vectors/head/$n"
done
for f in terminal_resolution terminal_signer terminal_message terminal_transfer successor_paths; do
    n="${f}_check.py"
    git show "$head:assets/erc-8373/$n" > "$export_root/reference/head/$n"
done
```

From the record directory, with `export_root` set as above (or to the root of
the supplied extracted export):

```sh
python3 -I reproduce.py "$export_root" > reproduced.txt
cmp output.txt reproduced.txt
python3 -I -O reproduce.py "$export_root" > optimized.txt
cmp output.txt optimized.txt
sha256sum -c SHA256SUMS
```

For normative derivation and expected comparison without any author code:

```sh
python3 -I reproduce.py "$export_root" --normative-only > normative.json
```

This produces the same structured result except for the omitted
`reference_comparison` member. The normative-only run needs only the six
specification/fixture pins. The default run computes all normative results,
counterfactuals and reachability observations, then compares with current
expected objects, then copies the eleven pinned files to a fresh temporary
directory and calls the comparison adapter in a separate Python process.
The adapter imports only the five specified checkers; it does not run the
vector generator. `-I` and `-B` are Python import and bytecode controls, not
an OS security sandbox. No author code is invoked in normative-only mode.

`output.txt` is deterministic JSON. Each case includes its zero-based index
within its own section, name, stripped model input, derived result, expected
object, equality result and line-bearing derivation trace. The shared transfer
input is stored separately. Counterfactual entries give the changed indices
and both projections. Reachability observations are separate. The reference
stage returns per-case projections and equality to both the derivation and
the expected object. There is no case-name-driven verdict table. Names and
notes are not inputs to the computation. The source text is pinned; the
Python predicates are a manual translation of the cited rules, not a parser
that interprets arbitrary future versions of the specification. A successful
exit indicates completion of the calculation, not approval or a claim that
all modeled histories are reachable; compare the recorded equality flags.

## Independence and exposure

Before the calculation, the prior record and its results were known. Reports
that all author checkers passed at this head, a review closeout reporting
23/23 signer cases, and a review-ready recommendation had been seen. This
is independence of implementation, not a blind prediction of outcomes.
Fixture names, descriptions and some notes were visible during input-schema
inspection and can themselves disclose the intended result. They were not
passed to the derivation functions.

The first implementation and calculation of the 149 stripped model inputs
were completed before inspecting the current expected fields or opening the
reference checker source. The first implementation and its raw derivation
output had SHA-256 values, respectively:

- `955eb7403cd4548443d1505f08d121ed5d7609c8825bca443e9a6ae662e12fab`
- `017faf9326c5fd8f62200c7e8fc5177aa29dd2bb7dacf5d41ec26573a1085e1e`

Those are development-stage digests, not separate published artifacts or
proof of independent custody. Subsequent changes after exposure adapted
output fields, retained the full derived reasons, mapped the finality pass
to the fixture's `base` label, added explicit terminal-message format checks,
case-insensitive address equality, the comparison adapter and supplemental
counterfactuals. The final script is the reproducible artifact. No claim is
made that the final version was written without seeing the expected fields
or reference implementation. The computational paths do not consume them.

The historical `expected_current` and `expected_2b` fields still present
in the nine signer-resolution fixtures are not current expected verdicts.
They are excluded from derivation and from the 280 current expected fields.
The current `expected` is the comparison target. The author checkers use
that current target too.

## Normative translation and boundaries

### Resolution

L188-198: given the stipulated linear admitted chain, select the last
binding with activation B <= t; if its R <= t, authority is revoked without
falling back; if there is no eligible binding, the result is pre_baseline.
The fixtures supply B/R, not a complete binding and revocation history from
which to authenticate or recompute them. In particular, they do not model
all malformed-chain cases of L188.

L202-213: for a registry identity require terminal-history completeness at t.
`history_through = null` stipulates coverage; a finite value is the exclusive
upper time bound. No timestamp guarantee means completeness fails even for
a numerically smaller t. A registry-free identity has empty terminal history
by construction. This code does not establish checkpoint authenticity,
finality, exhaustive reading or consensus timestamp guarantees.

Only verified anchor times are used. Refuted anchors or refuted authority
are set aside. A record applies at or before t, including equality. Rule 1
(unverifiable authority, L204) precedes rule 2 (verified owner, L205), which
precedes rule 3 (unknown verified subtype, L206), then rule 4 (unlifted
incident, L207), then rule 5 (held rotation, L208), then ordinary resolution
(L209). A lift is effective for an artifact only if its mark covers the
incident and the admitted successor has B <= t. A later binding may govern;
recovery is not retroactive. The `recoveries` input stipulates admissions;
this is not independently established by resolution. Held-rotation inputs
stipulate their anchor times and unresolved ownership. The failure label
`unverifiable` is an outcome, not a fourth in-force state (L192-202, L332).

### Signer and terminal transfer

L213, L225-241, L285-295: compare positions only within the registry chain;
a different-chain record is refuted rather than tie-broken. Block numbers
are the stated time proxies in the transfer and signer-admission models.
The `entitled_if` predicate is an input specifying when the author is
entitled; it is not evidence that the author owns the registry identity.
A string authority outcome is also a stipulation. For signer cases, `tip`
and `other` identify the modeled authority binding, not recomputed hashes.
A PQ signature from the tip and the separately required entitlement must
both pass. A classical-only owner record is refuted. A classical-only
incident requires a tip reference, a fleet route with the stipulated
independent designation, and ownership at the record's position. A route
cannot substitute for ownership, and a failing PQ signature is not retried
as classical-only. This models the combined entitlement and signature
checks; it does not perform PQ signature verification or prove the route.

Admission first checks terminal history (including any unverifiable
authority in that history), then applicable owner, unknown subtype and
unlifted incident. Fleet recovery, where presented in these models, is
stipulated otherwise admissible. L281 and L283 exclude transfer or seller
consent as lift evidence. `admit` here means these terminal checks do not
block. Other binding admission steps are outside the transfer and signer
admission models; neither claims full successor admission.

### Terminal message

L107, L129, L131 and L273: recompute the SHA-256 of JCS(record) and the
32-byte message SHA-256(UTF-8(domain) || 0x00 || content-address), with
domain `erc8373.agent_terminal.v1`. Check required fields, schema, registry
and agent-id forms and authority binding against the stipulated tip. The
records in these fixtures contain only flat ASCII string dictionaries;
sorted compact JSON is JCS for this restricted subset. The model compares
the message bytes supplied as `signed_message_hex`. It does not verify a
FIPS 204/205 signature, retrieve a tip, or establish entitlement. The three
negative diagnostic spellings used in the fixtures are implementation labels;
L107 specifies the rejection conditions, not those exact strings.

### Successor paths

L231-263, L297, L300-315: the supplied `anchor_final` input is checked first.
Other anchor authentication and terminal-history checks are stipulated; the
fixture provides neither raw statements nor terminal records for them. The
predecessor must name the tip, with later anchor time; the pinned models
have increasing block numbers for eligible successors, used only as time
proxies, not as a general substitute for authenticated timestamps. Member
format L66 requires four non-negative integer position fields with chainId;
a malformed succession member is refuted at the binding-member check, not
coerced or reinterpreted as rotation. Proof of possession and the applicable
terminal flags are given as inputs. `recovery.valid` abstracts (7)(b)-(h)
except the explicit successor key comparison. No recovery record is
accepted on the ordinary path. Step (7)(i) compares the new PQ key to the
predecessor's key. On succession, the transfer must be verified, name the
recipient, be strictly between tip and b on the registry chain (chainId 1
in this family), and be followed by a complete transfer read with no
transfer away. This is distinct from predecessor continuity. The possession
and continuity fields are modeled outcomes. For rotations or recoveries
without succession, derive ownership from the stipulated tip owner and
ordered transfers in that interval, requiring a complete read. An
established non-owner is refuted; unestablished ownership is unverifiable.
The registry-free branch skips the ownership check. No real chain is queried.

The two companion projections stipulate an artifact after activation whose
companion is required. They compare the modeled key against the admitted
binding, not real signature bytes. `admit` on the recovery path entails the
atomic transition of L269; refusal leaves the tip, lift mark and epoch as
before under L271. The actual transition state is not a field in these
fixtures. Finality-only vectors use `base` for no additional finality block,
not `verified` as a complete evidence result. Only decision-bearing anchors
count (L297). The rotation-resolution vectors use the rotation's B as the
modeled anchor boundary; no separately delayed activation is modeled there.
A non-owner rotation is excluded; a held rotation prevents resolution at
and after its anchor, subject to the precedence in L204-209.

## Counterfactuals

All indices are zero-based, local to the indicated array. The changes were
computed from the same stripped inputs before expected-value comparison.
The table is not a reproduction of the author mutant selection.

| Removed or altered predicate | Changed cases | Normative location |
|---|---|---|
| Classical incident route replaces owner-at-position check | signer admission 10, 11 | L295 |
| Do not compare authority_binding to tip | signer admission 8, 9; signer resolution 7; message 2 | L107, L129, L295 |
| Retry invalid PQ signature as classical-only | signer admission 12; signer resolution 8 | L131, L295 |
| Omit recovery ownership (7)(k) | recovery distinct key 3, 4 | L253, L309-315 |
| Omit rotation ownership (8)(c) | succession 20, 22 | L261, L309-315 |
| Ignore chainId and permit missing chainId | succession 25, 26, 27; transfer 10 | L66, L213, L291, L302-304 |
| Ignore successor anchor finality | succession 28, 29, 31 | L233, L297 |
| Allow recovery to predecessor's PQ key | recovery distinct key 1, 2 | L251 |
| Omit succession transfer completeness | succession 16, 17 | L305 |
| Sign bare content-address rather than domain-separated message | message 0, 1, 5 | L107 |
| Ignore verified unknown subtype | resolution 23, 24, 29 | L206 |
| Ignore held rotation | resolution 50, 51; rotation resolution 2, 3 | L208, L313 |
| Use exclusive terminal tie | resolution 1, 8, 15, 17, 23 | L211 |
| Include checkpoint timestamp | resolution 38 | L213 |
| Filter by verified authority before rule 1 | resolution 17, 18, 21 | L202, L204 |
| Equal endpoint keys erase incident window | resolution 44 | L207; conditional only, see A1 |
| Remove artifact terminal gate including completeness and held rotations | resolution 1, 2, 3, 4, 6, 8, 9, 15, 17, 18, 20, 21, 23, 24, 26, 27, 28, 29, 32, 33, 35, 36, 37, 38, 39, 40, 44, 50, 51, 53, 54 | L202-213 |

The owner-at-position mutant distinguishes an established former owner
(index 10, admit -> refuse/refuted) and missing ownership evidence (11,
refuse/unverifiable -> refuse/refuted when the check is removed). In the
first case the direction from normative to mutant is admit/verified to
refuse/refuted: incorrectly authenticating the former owner's incident
blocks the successor. This is why a fleet route alone is insufficient.
The failed-PQ mutant similarly lets an invalid incident hold the successor.
The finality mutant changes index 29 from refuse/unverifiable at step 1 to
refuse/refuted at step 3: the decision alone would miss this precedence bug.
The other two nonfinal successor cases become admit/verified. Positive
controls such as signer admission 5 and 6, succession 21 and 23, recovery
key case 0, and succession 30 remain consistent with the named predicates.

For reference comparison only, the original checker CLIs were also run
with their own mutant switches after the independent calculation:
resolution 55/55 and 23/23 mutants killed; signer 23/23 and 7/7; message
7/7 and 3/3; transfer 13/13 and 8/8; successor paths 51/51 and 23/23.
These 64 author mutants are not the 17 independent counterfactuals.

## Review-point closeout against this head

The identifiers below refer to earlier review findings, with their historical
definitions restored. G1 is the held-rotation resolution/admission issue.
Line numbers are in the specification unless the assets README is named.

| Point | Current lines and finding | Disposition |
|---|---|---|
| F1: ordinary state derivation versus terminal overlay | L192 explicitly qualifies ordinary resolution; L202-209 supplies overlay. L200 still says derive the state from t, B and R without repeating the qualification. | Substantively addressed; residual wording A2. |
| F2: pre-cutoff compatibility and terminality | L375 adds terminality and unknown subtype. L15 and L368 still say only revocation ends authority; L375 does not qualify lifted incidents. | Partial; residual wording A3. |
| F3: exhaustive read versus authenticated authority history | L202, L213, L225, L234, L285-289 keep anchor-verified authority-unverifiable records and separate completeness; cases 17, 18, 21 discriminate. | Resolved in the modeled scope. |
| F4: ordering against transfer and nonfinal positions | L213, L289, L291, L297 distinguish refuted off-chain/no-position evidence from pending finality, and require both blocks final for comparison. | Resolved in text; actual finality not tested. |
| F5: reuse of incident/predecessor PQ key | L251 explicitly requires a different predecessor key; cases recovery distinct key 1 and 2 discriminate. L269 prohibits a separate lift. | Rule resolved; remaining fixture inconsistency A1 and key-scope qualification A5. |
| F6 (raised at b86196e): unverifiable record authority passed step 1, then step 6(a) gave refuted instead of refuse/unverifiable in transfer case 6 | L234 step 2(b), L289 and L293 stop admission on unverifiable authority; transfer case 6 gives refuse/unverifiable. | Resolved. |
| N1: unknown terminal subtype | L186, L206, L240 add explicit unverifiable outcome; L205 precedes L206. Resolution 22-29 includes before/at/after and precedence controls. | Core gap resolved; summary wording A4. |
| N2: admission completeness time before anchor evidence | L229, L231-234: successor anchor verified first, then completeness for t_b. L297 and succession 28-31 confirm finality precedence. | Resolved. |
| R1 (raised at f09461f): stale reference to steps (2) to (5) after successor anchor became step 1 | L267 now reads (1) to (5). | Resolved. |
| R2: any verified terminal record said to end authority, despite unknown subtype being unverifiable | L186 and L375 name terminal_owner and terminal_incident; L206 handles other subtypes. | Resolved; separate summary-precedence qualification A4. |
| R3: assets README incorrectly identified transfer steps as (1, 6, 7) | Assets README L116 now says (2, 6, 7). | Resolved. |
| G1: held rotations | L208 resolves artifacts at or after the hold; L313 prohibits successor admission after a hold, but L225 does not store holds and steps 1 to 8 do not check them. | Artifact rule resolved; normative admission gap remains (A6). |

The earlier open design questions about signer, ownership succession and
finality of other anchor times have explicit rules at L295, L300-315 and L297.
The new route is not conditional on the earlier proposed signer alternative;
its PQ and classical-only branches are normative in this head.

## Observations requiring attention

### A6. Held rotation admission sequencing and reason (L208, L225, L231-263, L313)

This is the principal remaining normative gap, the admission side of G1.
Rule 5 and the supplied rotation-resolution controls settle the artifact
result. L313 prohibits admitting any successor after an ownership-unresolved
rotation, but Identity state (L225) does not store rotation holds, and none
of admission steps 1 to 8 (L231-263) checks a prior hold. The ordered
procedure therefore does not implement that prohibition. Specify the state
used for the hold, its check in the ordered admission procedure, and the
first-failure reason for a later successor. L313 also distinguishes position_not_final when the dependency is
a position, while L208 names only rotation_ownership_unverifiable. If such a
position-finality dependency is reachable under the stated checkpoint rule,
state which reason is retained in artifact resolution. The pinned hold
fixtures supply unresolved ownership without differentiating that cause, and
no fixture exercises a later successor under an existing rotation hold.
This is a normative admission gap, not a mismatch in the 149 current
projected results.

### A3. Back-catalogue wording still needs qualification (L15, L368, L375)

This is the residual F2 conflict. The compatibility paragraph has been
updated, but the Abstract (L15) and Rationale (L368) still describe
revocation as the only way authority ends, contrary to L186 and L205. L375 also names any earlier verified incident as an exception and says
it overrides back-catalogue admission; rule 4 only ends authority for an
artifact for which the incident is not lifted. Resolution 10 and 11 resolve
to b once B=500 is reached. If the artifact is pre-cutoff and classically
verified, L143 and L329 admit it. State the unlifted/activation condition
and distinguish evidence failures (including rule 5 holds) from permanent
termination. The specific rule is not ambiguous for these fixtures.

### A1. Same-key recovery fixtures are not admission-consistent (L207, L251, L269)

Resolution indices 43, 44 and 45 provide g0 at B=100 with key k0, g1 at
B=200 with key k1, a verified incident at 300 and a recovery successor b
at B=500 with key k1, lift mark 300. Their expected conditional projections
at t=250, 450 and 600 are respectively in_force/g1, authority_revoked and
in_force/b. The conditional resolution rule reproduces all three, and the
window remains closed regardless of endpoint equality (counterfactual 44).

However, L251 now requires b's key to differ from its predecessor g1's key.
Under L269 no lift is established without an admitted successor. Removing
that refused recovery and its successor from the admitted chain yields:

| Index | Conditional vector result | Admission-consistent alternative |
|---:|---|---|
| 43 | in_force/g1 | in_force/g1 |
| 44 | authority_revoked | authority_revoked |
| 45 | in_force/b | authority_revoked |

This is the residual F5 fixture inconsistency, not a gap in the new
distinct-key admission rule. It is an input-reachability mismatch, not a
failure of the conditional
resolution projection or a claim that the author checker executed the wrong
predicate. The admitted-history alternative differs from the current vector
at 45. Either mark 43-45 as hypothetical resolution-only controls with an
unreachable admission premise, or move the same-key recovery to a negative
admission/integration control and use a distinct key for the normative
successful recovery. Do not silently interpret an invalid recovery as
admitted. The earlier conditional equal-endpoint witness remains useful as
an explicitly hypothetical test of temporal resolution.

Similarly, resolution 3/4 provide a later binding and, in 4, a lift-shaped
input after absolute owner terminality. These are negative precedence
controls; L239 forbids their admission. They are useful for testing the
owner overlay, not evidence that such a history is reachable. No result
is changed by excluding the disallowed successor in these cases. No complete
admission-reachability analysis is claimed for the other stipulated histories.

### A2. Ordinary state versus final resolution (L192, L200, L202-209)

The explicit qualification in L192 repairs the main conflict, but the
unqualified MUST in L200 still describes state derivation solely from t,
B and R. Resolution 2 is a witness: ordinary resolution gives g1 in_force,
where rule 2 gives authority_revoked. The intended specific overlay is clear
and used here. Qualify L200 as ordinary resolution rather than treat it as
an independent final-state equation. This is residual wording, not a vector
mismatch under the specific rules.

### A4. Unknown subtype summary and precedence (L186, L205-206, L227, L239-240)

The new rule 3 closes the core unknown-subtype gap. But L186 says an other
subtype makes artifacts at or after it unverifiable without qualifying the
precedence of rule 2. Resolution 27, with verified owner and other subtype,
properly gives authority_revoked. L227 likewise says a terminal record ends
identity authority generically, while unknown subtype and unverifiable
signer are fail-closed holds, not established termination. Qualify the
summary by the ordered rules. No expected result was changed.

### A5. Scope of the different-key condition (L188, L225, L251, L295)

The rule closes reuse of the immediate predecessor key. It is not a global
ban on reinstating all earlier PQ keys. For example, a previously anchored
tip may have delayed activation while another binding is still in force at
the incident. The record names the tip at its position under L295, and
(7)(i) compares the new key to the predecessor, not to every previously
governing key. If the intent is to exclude the compromised key in every
such case, clarify the exact key set. This is a design-scope question,
not a claim that the five distinct-key fixtures are wrong.

### A7. Stale fixture descriptions (L295, L300-315)

The resolution description says the signer rule is OPEN; the transfer
description says new-owner admission is OPEN; the signer description still
refers to the binding in force at the position rather than explicitly the
tip. The current text supplies those rules and uses the tip. Historical
expected fields in signer-resolution remain present. Update descriptions or
mark historical material as such. This affects the fixture interpretation,
not the current expected values or the calculated comparisons.

## Change classification and limits

The unknown-subtype rule covers a previously unhandled case. Successor
anchor finality order, separate completeness/authority checks and clearer
ordinary/terminal state language resolve ambiguities. The explicit signer
routes, domain-separated terminal message, distinct recovery key, succession
conditions, registry ownership checks, held-rotation rule and finality of
all decision-bearing anchors specify new or newly explicit requirements.
The counterfactuals show changes in modeled decisions/evidence, not merely
new descriptions. This review is of a proposed head and does not establish
that changing a published profile in place is permissible. L358 and L360
explain the existing policy for frozen decisions; the frozen cutoff/rotation/
revocation sets and other omitted facets were not rerun here. Do not infer
that every earlier published vector or profile is unchanged. The table in
L385-403 identifies the conformance facets; omitted assets are out of scope.

No real PQ signature, classical signature, registry transfer, identity
entitlement, anchoring transaction, checkpoint or reorganisation was
verified. Neither completeness nor monotonicity is proved from evidence.
The fleet designation, recovery commitment, epoch, leaf uniqueness and
complete admission predicates are not independently evaluated in these
models. The artifacts provide modeled companion-key equality, not actual
companion verification. There is no proof of implementation conformance
beyond the specific projections and tested counterfactuals. The finality
and ownership outcomes are inputs, not evidence derived from a live chain.
No live-chain verification was performed by the reproducer. The Git export
and timed PR-head confirmation are as stated in Input identity and reproduction.

## Local controls

- Input archive SHA-256 and length match the supplied pins; internal manifest
  24/24; stated Git blobs 19/19; specification diff application exact.
- Full reproduction with `python3 -I` and `python3 -I -O` yielded identical
  output bytes.
- Each of the eleven required full-run files was independently changed by
  appending one byte, restored between tests. In both modes all eleven
  failed with exit 2 and empty stdout.
- Normative-only output equals the full output with the comparison member
  removed, including when the reference directory is absent.
- The 17 independent counterfactuals each change a projection.
- All five comparison checkers returned the current expected projections;
  their CLI mutant runs passed after the normative calculation.

This is a scoped review of the pinned head, not an approval of the PR.
The timed head confirmation does not establish that the PR head cannot change.
