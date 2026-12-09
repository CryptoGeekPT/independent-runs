# ERC-8373 terminal resolution: independent normative derivation

Date: 2026-12-09. Target: ethereum/ERCs PR #2361, a draft stacked on
PR #2339. The baseline for the change is the PR #2339 head, not master.
This record concerns the proposed text and model fixtures at the pins below.
It is not approval of the PR, a complete verifier, or a security audit.

## Result and scope

- 41/41 resolution fixtures, 68/68 expected scalar fields.
- 13/13 terminal-transfer fixtures, 26/26 decision/evidence fields.
- 13/13 baseline transfer fixtures, 26/26 fields, separately derived.
- 4/4 conditional signer admission cases and 4/4 conditional signer
  resolution cases, each under two stipulated signer rules (16 outcomes,
  27/27 scalar fields). These are informative, not normative.
- Of the thirteen transfer cases, only index 10 changes across the two
  draft heads: refuse/unverifiable becomes admit/verified. All thirteen
  modeled inputs are equal. The name and expected pair of case 10 change.

The 54 head model cases reproduce 94 expected fields under the explicit
resolution overlay and the fixture abstractions. The figures are not a
claim of full artifact verification, full successor admission, historical
signer authentication, or terminal-history completeness. In particular,
`in_force` is a resolution state, not an admission verdict. The fixture
`state` value `unverifiable` encodes failure to resolve, not a fourth
in-force state (L188-196, L198-200, L308-314). No cutoff, companion or
classical signature is checked in these resolution cases. No consensus or
state proof is checked. The terminal-transfer cases model steps (1), (6)
and (7) only; `admit` means those steps do not block.

All indices in this record and output are zero-based and local to their
respective case arrays. The resolution/transfer files are listed as
normative facets by the proposed table (L367-368); the signer-2b file is
not listed, and all other assets are informative (L374). These are draft
expectations, not a new frozen profile. The classification and findings
below are separate from the exact model matches.

## Pins and reproduction

Repository: https://github.com/ethereum/ERCs

- head (#2361): `9430a5b263d7746ba8ea2d6ed73654ae81e87907`
- base (#2339): `b135281f7e5e196be69ca6a29bda54108f34740f`
- master (context only): `12421954397f6cc0c74f90d1d571bf9e6e2de8a4`

The export's checksum manifest matched all 17 entries. All ten blob IDs
listed in its pins matched the supplied bytes using SHA-1 over
`blob <length>\0` followed by the bytes. Four additional supplied
reference blobs were computed locally, not independently pinned by this
export. This verifies blob identity, not commit-tree membership: the
exported commit and path associations are reported provenance, not a
fresh remote Git query. The earlier candidate was rerun on its original
pinned export, not a fresh Git export (remote access was unavailable). The supplied specification patch was applied locally to the base
text and the result matched the head text byte for byte. No checker,
generator, or reference implementation was imported or executed. The
reference files were hashed as opaque bytes during bundle integrity
checking; the asset README was read only after the derivation for
comparison of its stated model conventions. The public reproducer does
not require or read any reference files or export-only metadata.

The following eight files are the required input directory. Their SHA-256
pins are enforced by `reproduce.py` before any derivation. Sizes, Git blob
IDs and SHA-256 values are recorded below. A ninth file is not needed to
establish the delta: the script reports line changes directly from the
pinned specification texts.

### `head/erc-8373.md`

- Git: `9430a5b2:ERCS/erc-8373.md`
- Blob: `972030e8133e084c462419fd5ca5d6a50442518a`
- Bytes: 74676
- SHA-256: `8c8f3b413bb2c754fdaad654d5fb596332a9f500a3711b900af3d6c1cebda140`

### `base/erc-8373.md`

- Git: `b135281f:ERCS/erc-8373.md`
- Blob: `388f3c64792e220799b78819830896a5bdfcf644`
- Bytes: 66209
- SHA-256: `abf88094f838afeba03e5894f1553e75b21e4d2392e705f4c56ccb48523a2a27`

### `master/erc-8373.md`

- Git: `12421954:ERCS/erc-8373.md`
- Blob: `4304718a532b7a3f49077050f0dfef9c22b29db1`
- Bytes: 59669
- SHA-256: `2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c`

### `vectors/head/pq-key-binding-v1.terminal-resolution-vectors.json`

- Git: `9430a5b2:assets/erc-8373/pq-key-binding-v1.terminal-resolution-vectors.json`
- Blob: `8c1253bdb4b062261b66623523113ddec313b7cb`
- Bytes: 27473
- SHA-256: `43ec5316d1f04f8b197f5a991f0275eac36eb73f9fdc7e858e99de9a9e578fae`

### `vectors/head/pq-key-binding-v1.terminal-signer-2b-conditional-vectors.json`

- Git: `9430a5b2:assets/erc-8373/pq-key-binding-v1.terminal-signer-2b-conditional-vectors.json`
- Blob: `fe7aed75f6e5c21a8f6554045a6c7358ef8bc6da`
- Bytes: 6600
- SHA-256: `26d895dfb5155ba2e388c0e7de113e569e0a304b3a2e8268362df965f41e7aad`

### `vectors/head/pq-key-binding-v1.terminal-transfer-vectors.json`

- Git: `9430a5b2:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json`
- Blob: `f8942545ac9f150ed032cf4cfe5b1ad708ab5def`
- Bytes: 8464
- SHA-256: `84be1a838428b3cad279805379129f0993f3682bc9e039fa2f45197b286a3a62`

### `vectors/base/pq-key-binding-v1.terminal-transfer-vectors.json`

- Git: `b135281f:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json`
- Blob: `93d08aa8a032142dce27a86dde87096fdc638af5`
- Bytes: 9965
- SHA-256: `02c293c7298f5c74faa1568ae6b297367a83011b9192d98505561a2befd92c78`

### `vectors/base/recovery-classes-vectors.json`

- Git: `b135281f:assets/erc-8373/recovery-classes-vectors.json`
- Blob: `b89114536e963cb9bf0c084297b847cba10e670f`
- Bytes: 24077
- SHA-256: `6f3edadd4c3dc6c55d053f335c1b44c8d18962ac52f51871c28865189b8b2fa3`

Other supplied Git blobs (not runtime inputs). The resolution checker and
asset README are listed in the current export pins. The remaining four
blob IDs are local computations, with path associations from the export
layout; three are unchanged from the earlier head and one (generator)
has changed. These do not independently establish tree membership:

- `9430a5b2:assets/erc-8373/terminal_resolution_check.py`
  blob `560e7e64d2ab48cc586dc0a3c5516bbe9213dfeb`, 7433 bytes,
  SHA-256 `bfde8c70d9fd25139cf517323669403e0fd35e2082e5b258d280531383437d2c`.
- `9430a5b2:assets/erc-8373/terminal_signer_2b_check.py`
  blob `e5dcbd1d9f663c1b36bea004408194096dff83c2`, 2825 bytes,
  SHA-256 `baead87cf125e30541bc297503baaa5f34c2de30b752e52f1eb006e0fef8a0e4`.
- `9430a5b2:assets/erc-8373/terminal_transfer_check.py`
  blob `0901cee32f9d8c62d182b448f71233f5ceaf719c`, 5767 bytes,
  SHA-256 `947858e37f625a03af58cb17e8cc6cc157073e9e0e9e108afa62932654ca4b7c`.
- `9430a5b2:assets/erc-8373/gen_terminal_resolution_vectors.py`
  blob `a2ea174a355b77aa7597158a9652e30acb684197`, 7739 bytes,
  SHA-256 `3d8410409145a4f4ec408d3ac1b49680bf3bff83c1d70442a5348966e80d7846`.
- `9430a5b2:assets/erc-8373/README.md`
  blob `7d6672ea46a53997539b957fba3735b29969c479`, 15315 bytes,
  SHA-256 `7d4d16cb4d0499f46980642fb7bf4eb87e1e130a314eb8187a90aad7c6f9ba0a`.
- `b135281f:assets/erc-8373/terminal_transfer_check.py`
  blob `3343762c404ffab1dcecc07663ad9440770ce0fc`, 5243 bytes,
  SHA-256 `89df924dd2739a2d29ff917ccc34771429011bda56478d4244cc5bf1d421fb0f`.

For an independent export, in a checkout with the three pinned commits
available, the following commands verify the path association and extract
the eight runtime inputs. Set `INPUT_ROOT` to a new directory outside the
checkout. The commands do not execute any repository code.

```sh
head=9430a5b263d7746ba8ea2d6ed73654ae81e87907
base=b135281f7e5e196be69ca6a29bda54108f34740f
master=12421954397f6cc0c74f90d1d571bf9e6e2de8a4
: "${INPUT_ROOT:?set INPUT_ROOT}"
mkdir -p "$INPUT_ROOT/head"
git rev-parse "$head:ERCS/erc-8373.md"
git show "$head:ERCS/erc-8373.md" > "$INPUT_ROOT/head/erc-8373.md"
mkdir -p "$INPUT_ROOT/base"
git rev-parse "$base:ERCS/erc-8373.md"
git show "$base:ERCS/erc-8373.md" > "$INPUT_ROOT/base/erc-8373.md"
mkdir -p "$INPUT_ROOT/master"
git rev-parse "$master:ERCS/erc-8373.md"
git show "$master:ERCS/erc-8373.md" > "$INPUT_ROOT/master/erc-8373.md"
mkdir -p "$INPUT_ROOT/vectors/head"
git rev-parse "$head:assets/erc-8373/pq-key-binding-v1.terminal-resolution-vectors.json"
git show "$head:assets/erc-8373/pq-key-binding-v1.terminal-resolution-vectors.json" > "$INPUT_ROOT/vectors/head/pq-key-binding-v1.terminal-resolution-vectors.json"
mkdir -p "$INPUT_ROOT/vectors/head"
git rev-parse "$head:assets/erc-8373/pq-key-binding-v1.terminal-signer-2b-conditional-vectors.json"
git show "$head:assets/erc-8373/pq-key-binding-v1.terminal-signer-2b-conditional-vectors.json" > "$INPUT_ROOT/vectors/head/pq-key-binding-v1.terminal-signer-2b-conditional-vectors.json"
mkdir -p "$INPUT_ROOT/vectors/head"
git rev-parse "$head:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json"
git show "$head:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json" > "$INPUT_ROOT/vectors/head/pq-key-binding-v1.terminal-transfer-vectors.json"
mkdir -p "$INPUT_ROOT/vectors/base"
git rev-parse "$base:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json"
git show "$base:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json" > "$INPUT_ROOT/vectors/base/pq-key-binding-v1.terminal-transfer-vectors.json"
mkdir -p "$INPUT_ROOT/vectors/base"
git rev-parse "$base:assets/erc-8373/recovery-classes-vectors.json"
git show "$base:assets/erc-8373/recovery-classes-vectors.json" > "$INPUT_ROOT/vectors/base/recovery-classes-vectors.json"
```

Compare the printed blob IDs with those above. The other six reference
associations can likewise be checked using `git rev-parse <commit>:<path>`
with the repository paths listed above.

From this record directory, run:

```sh
python3 -I reproduce.py "$INPUT_ROOT" > /tmp/terminal-resolution.txt
cmp output.txt /tmp/terminal-resolution.txt
python3 -I -O reproduce.py "$INPUT_ROOT" > /tmp/terminal-resolution-opt.txt
cmp output.txt /tmp/terminal-resolution-opt.txt
sha256sum -c SHA256SUMS
```

The script is standard-library only. It accepts exactly one input root.
All eight required files are pinned, and each individual alteration in a
copy was tested (append one LF; exit 2 with no standard output). It also
runs against an input root containing just the eight Git-exportable
files; the original export need not be distributed. The original bundle
and its manifest were checked separately. Both isolated executions
produced identical output. Output is structured JSON with individual
case comparisons, derivation details, counterfactual differences and
text deltas. The checks do not claim independent tree membership.

## Prior exposure and method

This is independent of the authors' executable implementation, not a
blind derivation. The reviewer had previously reviewed the #2339 text
and fixtures, was aware of the reported change to case 10 and of the
proposed resolution, checkpoint and signer alternatives, and had read
reports of third-party reviews and tests. The present derivation used
only the pinned specification and modeled input fields. The initial
algorithm was written from the text and input schema before inspecting
the expected fields of the supplied head fixtures; the expected-field
projection, additional counterfactuals, trace formatting and pinning
were then completed. At runtime every result and every counterfactual is
calculated before the comparison step accesses expected fields. Case
names and descriptions do not select a result. The JSON files are parsed
as a whole but only the whitelisted inputs are passed to derivation.
No author-generated verdict is a calculation input. The revision is
not blind: it preserves the prior derivation, and the expected
endpoint-equality discriminator (index 36) was disclosed before the
new counterfactual was implemented. The current model is compared
only after calculation. The preceding head at 62d702b has identical
ERC text; all 38 old resolution case objects are retained, with three
new objects inserted at 35-37, shifting the old 35-37 to 38-40.
The other two head vector files are byte-identical. The earlier case
results and derivation details are unchanged after index remapping.

Input conventions and scope:

- Ordinary chain entries contain already established activation `B`,
  optional ordinary revocation `R`, and fixture-local IDs. They stand
  for an admitted, well-formed linear chain; this is not a chain or
  binding validator. L184-196 determines the ordinary state. Binding IDs
  are model labels, not content-addresses or keys. The optional `key`
  labels in the three new cases model endpoint equality; they do not
  identify verified public-key bytes. The normative calculation does
  not use equality to reopen an incident window; the new mutant does.
  Absence of a key label never implies equality.
- `registry` is the stipulated result of determining whether the subject
  names a registry; it is not a proof of subject identity. The no-registry
  branch has no terminal records in the supplied cases. `monotonic_timestamps`
  stipulates the chain's consensus guarantee; it is not checked against
  any real chain. `history_through` is a modeled completeness boundary
  (exclusive for a finite value). Null stipulates sufficient established
  history for this artifact; it is not a literal missing checkpoint.
  The conditional signer resolution fixtures omit `registry` and the
  timestamp guarantee; the comparison assumes a registry with the
  required guarantee, as well as sufficient history. They do not model
  the proof of those facts. The fixture vocabulary is not a protocol API.
- Per-record `anchor` and `authority` are separate evidence outcomes.
  The resolution corpus contains only verified and refuted anchors;
  uncheckable proof bytes or a non-final position are not concrete inputs
  in this model. An anchor-refuted record is excluded before considering
  its asserted time or authority. The code does not derive times from
  unauthenticated fields. Recovery tuples stipulate admitted recoveries
  with lift marks and associated successors, not the proofs required
  by admission step (7). No fixture establishes a cryptographic signature.
- The transfer and conditional admission fixtures give a verified
  transfer and stipulated authority or the predicate `entitled_if:
  before_transfer`. The position tuple is used for that predicate, not
  for the inclusive application boundary. Block numbers stand in for
  anchor times in these particular models, including same-block ties.
  They cannot in general be used as time: distinct blocks can share a
  timestamp under L207. Same-chain ordering is lexicographic on block,
  transaction and log indices. All provided transfers/successors have
  the modeled temporal relationships; no registry query, finality or
  membership proof is supplied. The remaining admission steps are not
  exercised. `fleet_recovery: true` and `lifted: true` are stipulations.

## Text delta and normative classification

The supplied head differs from the base at the following passages. The
master-to-base delta consists of the transfer subsection, its normative
facet row and a security consideration. Master already has the recovery
rules and the instruction to apply terminality in step 3 (master L260,
base L288, head L302). The comparison of drafts must not be mistaken for
an amendment to a published frozen vector.

Categories: existing behavior, normative clarification, new normative
behavior. The first is a rule already determined by the text. A
clarification resolves a contradiction or an untreated invariant; new
behavior adds a rule or changes a determinate result. The classification
is a judgment with an explicit baseline, distinct from observed impact.

| Head lines | Classification and basis | Observed or modeled impact |
|---|---|---|
| 182, 198-205 | Normative clarification of the previous contradiction between terminality as future-path constraint (base L182) and step 3 applying it to resolution (base L288). Selecting the overlay, the precedence of unverified signer evidence, the inclusive artifact boundary, and the lift-window rules also makes previously unspecified behaviors explicit. The competing successors-only reading is recorded; no claim that the old text uniquely determined this overlay. | Different resolution states and failure outcomes under that alternative; see counterfactuals. |
| 207, no-registry subject branch | New normative behavior: explicit empty terminal history and inability to issue terminals without a registry; lack of supplied evidence does not establish a registry-free subject. | Cases 33-34 resolve normally; no prior artifact model for this branch. |
| 207, registry-chain anchor, off-chain/missing position exclusion | New normative behavior: formerly incomparable transfer-dependent record held admission; now an out-of-scope anchor is refuted. | Transfer index 10 decision and evidence differ. |
| 207, completeness (i)-(iii), indexing and non-decreasing timestamp MUSTs | New normative requirements; checkpoint and exhaustive read are distinct, strict time bound is now specified. Existing general failure-to-establish-history principle is retained. The accumulator/state proof is recommended, not mandated. The MUST to state the method is not itself a proof. | Resolution 24-32 and no-registry controls cover abstract consequences, not establishment of evidence. |
| 223 | Existing evidence-before-content rule, with an explicit reference to the new anchor route; the route itself is new. | Anchor-refuted cases 22-23 exclude the record; no unproven time is used. |
| 255 | Existing behavior, explanatory consequence of L241 and L39, conditioned on the anchor substrate. | No change to recovery ordering; not a new admission step. |
| 281 | New exclusion from terminal records (L207); ordering within a chain and no arbitrary tie-break are existing behavior. | Index 10 changes, others unchanged. |
| 283 | Clarification of the hold effect on artifacts (was OPEN), with new anchor exclusion eliminating that specific incomparable-position hold. | Index 10 no longer blocks admission; authority-unverifiable records still hold as modeled. |
| 287-289 | New position-finality rule and decision checkpoint; remaining anchor-time finality explicitly OPEN. | No concrete finality or reorganization witness in the supplied corpus. |
| 368 | Normative facet designation for new resolution vectors. | No additional rule; 41 model cases compared. |
| 384-394 | Evidence-boundary clarification, including the new completeness and position rules, and separation of the implementation's evidence-establishment responsibility from modeled consequences. | No independent implementation or completeness proof demonstrated. |

The old v1/v2 cutoff and rotation sets are not supplied for a rerun in
this package. L155 states v1 is frozen, and L336 distinguishes a change to
a published result from additional coverage. The changed transfer result
is a change to a draft candidate, not an overwrite of an established
published conformance expectation. This record cannot certify that all
frozen v1 results or all v2 behaviors are unaffected. Any change to a
published frozen expectation needs separate classification and version
review. The prior independent record at the base remains valid for that
base.

## Resolution rules and per-case derivation

First derive the ordinary state from L184-196: last admitted binding with
`B <= t`, no fallback after its revocation. Then apply L198-205, before
cutoff enforcement (L135-139, L302-306):

1. Establish terminal history through t under L207. If it is not
   established, stop as `unverifiable` / `terminal_history_unverifiable`.
   No registry named by the authenticated subject means empty history,
   not a missing registry lookup. On a registry chain, an authenticated
   finalized K, exhaustive history through block K and `t < ts(K)` are
   jointly required; the timestamp guarantee must hold. Previously
   established final history can be retained as input within its bound.
2. Exclude anchor-refuted records. Consider only anchor-verified records
   with `T <= t` (L198, L205, L207, L223). Use the explicit L200 branch
   for an applicable anchor-verified record with unverifiable signer
   authority, before verified terminal decisions. Refuted authority has
   no effect (L203). This is a distinction between the read set and the
   authority-verified history, discussed under findings below.
3. A verified applicable `terminal_owner` overrides every ordinary
   binding, permanently (L201), even a later binding or fleet recovery.
4. For each applicable verified `terminal_incident`, check whether an
   admitted recovery covers that incident with `lift_mark >= T_i` and
   its successor has `B_b <= t` (L202). Otherwise the artifact resolves
   `authority_revoked`. If every incident is lifted for this artifact,
   retain the ordinary result; subsequent rotations can govern. A later
   incident beyond the lift mark re-closes authority. No fallback to a
   binding before the incident is allowed by the stated recovery rule.
5. Otherwise retain the ordinary state (L203). `authority_revoked`
   rejects at any cutoff under L138, but this corpus does not supply
   complete artifact evidence, so only the resolution projection is
   compared, not an invented admission/evidence pair.

Each resolution case is derived in `output.txt` with effective modeled
inputs, ordinary state, terminal result and fixture comparison. The
following grouping identifies the governing clauses:

| Indices | Derivation |
|---|---|
| 0-4 | L201, L205: before T ordinary; at/after T owner terminal overrides the chain and any claimed recovery. |
| 5-6 | L202: incident before/after, no lift. |
| 7-11 | L202: incident at 300, lifted for artifacts only at/after successor B=500; [300,500) remains ended. |
| 12-13 | L202 and ordinary resolution: recovered b, then later rotation c. |
| 14-15 | L202: second incident at 700 exceeds lift mark 300, inclusive at 700. |
| 16-18 | L200/L205: anchor proven, signer unavailable; only t>=300 is unverifiable. |
| 19 | L203: refuted signer excluded. |
| 20-21 | L200 precedes L201: verified owner terminal at 200; later unresolved authority at 300 matters only from 300. |
| 22-23 | L207/L223: refuted anchor excluded, even if asserted signer outcome is unverifiable. |
| 24-25 | L198/L207: missing completeness; no resolution even with no supplied records. |
| 26-28 | L207: retained complete history covers 250 and 400, not 600 (bound 500). |
| 29-30 | L207(iii): t=499 covered, t=500 not covered at timestamp 500. |
| 31-32 | L207: lack of consensus timestamp guarantee prevents completeness regardless of t. |
| 33-34 | L207: authenticated no-registry subject means empty terminal history; ordinary binding resolution. |
| 35-37 | L202: same key label k1 on g1 and recovery successor b. At t=250 ordinary g1; at t=450 within [300,500) authority_revoked; at t=600 ordinary b. Equality does not change the interval. |
| 38-40 | L184-194/L201/L205: ordinary revocation at 250 remains effective before terminal at 300; terminal also ends authority afterwards. |

Of the 41 projected outputs, 18 are `in_force`, 14 `authority_revoked`,
and 9 `unverifiable` (6 history, 3 authority). The code makes no claim
of a real terminal or a proven identity. At fixed remaining evidence,
removing all verified-anchor records strictly later than t leaves the
result unchanged in all eleven scenarios containing such records (0, 5,
7, 14, 16, 20, 26, 31, 35, 38, 39). This verifies the non-retroactive effect
of the later record in these models, not that changes in evidence or a
new completeness obligation cannot change an earlier result. Case 31
already fails the timestamp guarantee, so it is a failure control, not
an independent positive demonstration. Recovery does not retroactively
admit the incident window (7-11).

## Registry and checkpoint boundary

L207 explicitly states that a registry-free identity is determined by
its subject, not by whether the consumer receives a registry proof.
For a subject naming a registry, failure to obtain an exhaustive history
is not an empty history; L198 and L207 give `terminal_history_unverifiable`.
The boolean fixtures distinguish the branch consequences but do not
verify how a subject is authenticated or how the association is read.
Nor does the phrase about issuing terminals when the subject names a
registry itself specify an identity migration or continuity route
(L229 requires the same subject for a successor).

Let K be the authenticated finalized checkpoint and t the proven artifact
time. Under non-decreasing consensus timestamps, any later block J has
`ts(J) >= ts(K) > t`. Therefore an exhaustive read through K covers all
terminal records that could apply at t. Strictly increasing timestamps
are not needed. If `t == ts(K)` is accepted, a later block J sharing the
same timestamp can contain an applicable terminal with `T == t`, not in
the read set. Case 30 discriminates the erroneous inclusive boundary.
It does not itself construct such a block, or authenticate K. A recent
artifact at or after the last usable finalized checkpoint timestamp is
unverifiable until the implementation can establish the required bound
(except the no-registry branch); this is a liveness cost of the new rule.

Completeness (ii) in L207 is not satisfied merely by a returned list, an
index query, or the existence of a final checkpoint. The new MUST
requires the implementation to state how it establishes exhaustiveness;
a state-proof-backed accumulator is an example, not the only permitted
mechanism. The evidence table at L384-394 makes this explicit. The
vectors consume the outcome as `history_through` and do not test how
condition (ii) is established. Conditions (i) and the registry consensus
guarantee are also stipulated, not proven. The finite scalar checks only
condition (iii) given those inputs. No proof of a negative or complete
history is produced by this record.

## Position finality and evidence before content

L287 specifies the off-chain finality rule in consumer configuration and
requires the checkpoint to be stated with decisions. A non-final record
has no established position; a position-dependent check is unverifiable
with `position_not_final`. A removed record has no position; reinclusion
uses the new position and timestamp. The on-chain decision is subject to
the chain's reorganization. Final position does not prove signer authority
(L275-279, L287, L390). The same checkpoint alone is not sufficient for
reproducibility; the text now requires the same evidence, including
established history. The prior consumer state is also input under L207.

The L223 change names the registry chain's own record as terminal anchor
proof, preserving evidence-before-content: do not compare a time or
recovery content until its applicable evidence is verified. Refuted
out-of-scope anchor is excluded by L207/L203, not confused with an
unverifiable signer on a verified anchor under L200. No unproven anchor
time is read for a temporal comparison in this derivation. L287-289
leaves other anchor-time finality OPEN; terminal completeness is now
specified, not a general finality rule for cutoff, holder date, ordinary
activation or revocation and recovery anchors. There is no vector here
with a non-final block, a reorganization, a re-included record or a real
finality proof. No behavioral count is claimed for those rules.

The recovery note L255 follows from L241, strictly `t_i < t_r < t_b`.
Three distinct anchor times are required. On chains where anchor time is
block timestamp, these are three distinct blocks/timestamps; another
substrate supplies its own time under L39. The rule does not govern
atomic asset transfers and does not prove safety during the gap.

## Transfer and cross-draft comparison

The position-based authority predicate is distinct from anchor-time
applicability. The base (#2339) explicitly cannot establish authority
when required positions are incomparable (base L268-270). The new L207
refutes a record off the registry chain or without position before
considering its authority. Given the transfer's registry chain and the
stipulated ordering, the model compares the authority status, stops at
step (1) on an unverifiable applicable history, and applies L221 and
steps (6)/(7) to verified records at or before the successor time.
Transfer consent is not a lift (L271-273). The fixture proxy admits only
when the modeled terminal steps do not block; full genesis/succession
and other mandatory steps remain outside the test.

| Indices | Head result and basis |
|---|---|
| 0 | admit/verified; no terminal. |
| 1-2 | refuse/refuted; step 7(a), consent or transfer is not recovery. |
| 3 | admit/verified; previous lift stipulated. |
| 4 | admit/verified; fleet recovery stipulated. |
| 5 | refuse/refuted; owner terminal, 6(a). |
| 6 | refuse/unverifiable; authority cannot be checked, step 1. |
| 7 | admit/verified; authority refuted, excluded. |
| 8 | refuse/refuted; before-transfer predicate true, owner terminal. |
| 9 | admit/verified; after-transfer predicate false. |
| 10 | admit/verified; wrong-chain anchor refuted, no authority ordering performed for it. |
| 11 | refuse/refuted; same block timestamp, terminal applies even after binding's transaction position. |
| 12 | admit/verified; terminal time later than binding, does not apply. |

At index 10 the registry transfer is chain 1, block 200, tx 4, log 0;
the terminal is chain 8453, block 150, tx 1, log 0, with authority
conditional on preceding the transfer. No block number comparison
across chains is justified. Under the base rule the required order is
incomparable, authority unverifiable, and step (1) refuses. Under the
head rule the anchor is refuted, the record excluded, and the modeled
steps do not block. No signer evidence or transfer authority is borrowed.
This is the only changed case object (name and expected pair); the
underlying modeled inputs in all 13 are equal, and the common transfer
is equal. The head has 7 admits, 5 refuted refusals, 1 unverifiable refusal.
The base has 6 admits, 5 refuted refusals, 2 unverifiable refusals.

## Conditional signer option 2b (informative only)

The proposed condition adds the in-force binding's PQ signature for
`terminal_owner` while retaining the stipulated incident rule. The
comparison models the extra predicate only and is not an authentication
implementation. The actual signer and historical entitlement are OPEN
(L285); the existing signature table has no terminal role. In both sets
there are four cases, each with a current-stipulation and 2b projection.
Only index 0 changes in each array: in admission, the classical owner
terminal before transfer changes refuse/refuted to admit/verified;
in resolution, the corresponding terminal changes authority_revoked to
in_force/g1. The PQ owner terminal still ends authority, after-transfer
classical owner remains excluded, and classical incident remains effective
under both stipulations. Resolution index 2 (S4) ends artifact authority
with no recovery; index 3, an earlier artifact, remains in_force/g1.
For a single owner without fleet recovery, this effect is permanent
under the modeled current recovery mechanisms, not a claim about all
possible external recovery mechanisms. These sixteen projections are
not included in the normative case count.

The supplied older recovery reference contains 25 fixtures, 16 with a
terminal `siwe_owner` input (classify indices 4-7, bind_gate 13-24).
This confirms the input convention behind L283, not an independent
signer rule or proof of historical entitlement. Its abstract fields do
not provide registry checkpoint/position proofs; the head says the
fixture results stand, but their evidence-establishment boundary remains
stipulated. The older recovery cases are not reexecuted by this record.
The relationship to the already published custody review and the new
owner's genesis/succession is still OPEN in L292. No rederivation of
custody or recovery-class expectations is claimed here.

## Counterfactuals

These are independently specified changes to the model, not the authors'
mutant executions. They are applied to the same inputs and compared to
the independently calculated head result, not used to calculate it.

| Counterfactual | Changed indices |
|---|---|
| Transfer: restore base incomparable-position rule | 10 only; admit/verified -> refuse/unverifiable. |
| Resolution: successor-only terminality, remove artifact terminal step including completeness | 1,2,3,4,6,8,9,15,17,18,20,21,24,25,27,28,29,30,31,32,36 (21). |
| Resolution: isolate removal of rules 1-4 but retain completeness gate | 1,2,3,4,6,8,9,15,17,18,20,21,27,29,36 (15). |
| Resolution: exclusive T<t instead of inclusive T<=t | 1,8,15,17 (4). |
| Resolution: allow t==ts(K) | 30 only, terminal_history_unverifiable -> authority_revoked. |
| Resolution: read only authority-verified records as history, keeping completeness gate | 17,18,21 (3); see finding below. |
| Resolution: equal explicit endpoint key labels close the incident window | 36 only; authority_revoked -> in_force/g1. |

The two successors-only variants are deliberately separated: a full
successor-only interpretation would have no artifact terminal-history
gate, whereas removing just the terminal overlay isolates the effect of
rules 1-4. Neither is offered as a complete alternate specification. For
case 30 the inclusive mutation produces a state, not a fully verified
artifact decision. For the tie mutation, case 17 changes an evidence
outcome, not a termination state; the equality rule applies to
unverifiable authority at a verified anchor as well as a verified
terminal. Non-retroactivity is tested separately as described above. The new
equality counterfactual identifies the ordinary binding at incident
time and a stipulated recovery successor whose lift mark covers the
incident. If both carry the same explicit key label, it incorrectly
allows a lift before the successor activation boundary. In these
fixtures g1 and b have key label k1; T_i=300 and B_b=500. Case 36
(t=450) discriminates, while 35 (t=250) and 37 (t=600) are controls.
This mutant is not a proposed recovery admission rule or an assertion
that the two bindings are the same binding.

## Findings and open questions

The model comparison is exact under the specific new rules. It does not
establish that every surrounding normative sentence is reconciled.
The following text observations are additional to the case-count result.

**F1 - Ordinary resolution wording.** L188-196 defines the three states
and says the state MUST be derived from `t`, `B` and `R`. L198 expressly
applies the terminal rules to the state resolved above. Reading the
first passage as ordinary binding resolution and the second as the
mandatory overlay is the basis of the derivation, supported by L182,
L198 and step 3. Reading L196 as an exhaustive state rule instead would
miss terminals (for example resolution 1 has t=300, g1 B=200, no R, but
an owner terminal at 300). The scope of L196 and the state descriptions
should be aligned with the overlay. This is a textual reconciliation,
not a claim that the explicit new L201 result is wrong.

**F2 - Backwards Compatibility wording.** L349 remains unchanged and
says pre-cutoff artifacts remain verifiable classical-only permanently
unless the governing binding was revoked at or before the artifact,
and describes revocation as the single signal reaching back across the
cutoff. L182/L201/L202 now expressly provide a terminal overlay which can
end authority even without an ordinary revocation R. As a conditional
witness, take resolution index 2 (t=400, verified owner terminal T=300,
g1 B=200, no ordinary R), assume verified classical artifact evidence
and a consumer cutoff C>400. L201 and L138 require rejection irrespective
of C; a literal reading of L349 limited to ordinary revocations gives
the contrary compatibility guarantee. If L349 means authority-ending
signals generally rather than the separately defined revocation of L181,
that wording should be made explicit. This witness is analytical, not a
new artifact admission vector or a cryptographic test.

**F3 - Read set versus authenticated terminal history.** L198 calls the
input terminal history "authenticated records only"; L275/L277 put
only authority-verified records in that history, while L279 says an
unverifiable signer leaves history unestablished for successor admission.
L200 nevertheless must inspect applicable anchor-verified records whose
signer authority is unverifiable. L207 and L384-394 explicitly separate
completeness, anchor evidence and signer authority. The derivation uses
the exhaustive read set of anchor-verified records with separate signer
outcomes for L200, without adding an unverifiable record to authoritative
history. This is supported by the explicit rule and fixtures 17,18,21.
A literal authority-verified-only filter before L200 instead produces
in_force/g1 for 17 and 18 and authority_revoked for 21; this counterfactual
is reproduced separately. A reading that treats signer uncertainty as
failure of the completeness gate could instead conflate the two reason
codes. The two sets/checks should be clearly distinguished in text. The
new rule is not a license to promote unverified authority to state.

**F4 - Position uncertainty wording.** L279 retains "position cannot
be ordered against a transfer" from the prior incomparable-position
rule. L207 and L281 now exclude a wrong-chain or absent-position
terminal as anchor-refuted, before authority; distinct established
positions on the registry chain are ordered. For an otherwise eligible
record whose needed position is not yet established because its block
is not final, L287 prescribes `position_not_final` and `unverifiable`.
The wording should distinguish that pending-position outcome from
anchor refutation. Unavailable transfer or authority evidence can
still prevent the authority check independently. This is not a claim
that every unverifiable check is caused by finality, and the abstract
fixtures do not test non-final blocks or reorganisation.

**F5 - Reuse of the incident binding's key after fleet recovery.** The
new same-key cases 35-37 stipulate a previously admitted fleet recovery
and its successor b with the key label of g1, the binding in force at
the incident. L202 unambiguously preserves the incident window; ordinary
resolution after B_b resolves b, not g1. L182 explains why a per-agent
path cannot lift an incident (the compromised key could resurrect
itself). The fleet path at L236-248 requires a new fleet epoch and exact
commitment to the successor's key, but contains no explicit inequality
with the incident binding's key. This raises an open design question:
should reuse of the incident key be allowed on the fleet path, and if
so what security assumption justifies it? These fixtures stipulate
admission and do not establish that a real recovery with the same key
is admissible or secure. No normative error in the three resolution
expectations is inferred and no additional rejection rule is imposed.

Remaining explicit OPENs: terminal signer and historical entitlement
(L285), finality of other anchor times (L289), succession/new-owner
binding admission and reconciliation with custody (L292). The hold
scope is specified by L200/L283, and the former permanent hold due solely
to an incomparable off-registry position is removed. This does not
establish availability of all registry evidence or a bound on the time
to finality, nor does writing a signer rule guarantee that every future
proof can be obtained or checked. The completeness mechanism is an
implementation obligation, not established by these fixtures.

The proposed resolution and transfer results match as conditional model
results. The textual reconciliation items above and the explicit OPENs
remain visible. This record does not freeze the fixtures, resolve the
normative design questions, approve a merge, or claim security beyond the
modeled inputs.
