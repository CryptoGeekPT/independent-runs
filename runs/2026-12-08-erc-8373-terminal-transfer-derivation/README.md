# ERC-8373 terminal transfers: independent normative derivation (#2339)

## Target

Candidate record, 2026-12-08. PR #2339 at
`b135281f7e5e196be69ca6a29bda54108f34740f`, base
`26d98cf60817ded11bf7a2fe56b964071fca908d`. This head does not contain
PR #2338. Cross-reference #2338 at
`d49809feab495cefec2a4f4d8b2e10f4ec459290`. Unresolved normative issues
remain; this record is not an approval or freeze. The script verifies that
removing the added subsection, conformance row and security bullet
reconstructs the base exactly. The base and head asset README files
are context, not independent normative authorities. The delta from the
previous head is restricted to L270 (Known limit) and L278 (the OPEN
succession comment). The four current asset files match the previous
head byte for byte; the base files also match the previous export.
The custody file matches the published-head export; its description
alone differs from the earlier custody file, not its twelve cases.

## Pinned inputs and provenance

All repository paths are in ethereum/ERCs. Obtain the relevant pull
request heads from the corresponding refs/pull/<number>/head, then use
the fixed commits below, not the moving refs. The script checks byte
length, SHA-256 and Git blob ID. The supplied export identifies the
commit-tree membership; the commands below are the independent way to
check it in a repository with these commits. They were not executed as
part of this calculation. A matching blob digest alone does not prove
membership in a commit tree.

| Local input path | Bytes | SHA-256 |
|---|---:|---|
| `base/erc-8373.md` | 59669 | `2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c` |
| `base/README.md` | 12646 | `65b97fb67a46f2ea81b2c99adc22aeddffd4db0b9fde3b006419fe0f987d28e7` |
| `head/erc-8373.md` | 66209 | `abf88094f838afeba03e5894f1553e75b21e4d2392e705f4c56ccb48523a2a27` |
| `head/README.md` | 13329 | `6a6dbf15385a1fcfa2f516a759c34929c1ef8bf0fcbfd1ba8136358622468bf1` |
| `head/pq-key-binding-v1.terminal-transfer-vectors.json` | 9965 | `02c293c7298f5c74faa1568ae6b297367a83011b9192d98505561a2befd92c78` |
| `head/recovery-classes-vectors.json` | 24077 | `6f3edadd4c3dc6c55d053f335c1b44c8d18962ac52f51871c28865189b8b2fa3` |
| `head/recovery-d5-transition-vectors.json` | 62560 | `81e202b18323b4637fff97ca25f35eaee5eee0ae23aa0def9129401759f3d1dd` |
| `head-previous/erc-8373.md` | 65427 | `bef8bd0ee5053ea077fbb2ce06bf3f88d8cbc187c4172101ebfaca781764c280` |
| `cross-pr2338/pq-key-binding-v1.custody-vectors.json` | 21018 | `eae92f86d2200f3d2a5c5d61dfded929942ac4b7d9d50bd352a163c17048b695` |

```text
git rev-parse 26d98cf60817ded11bf7a2fe56b964071fca908d:ERCS/erc-8373.md
4304718a532b7a3f49077050f0dfef9c22b29db1
git rev-parse 26d98cf60817ded11bf7a2fe56b964071fca908d:assets/erc-8373/README.md
b626be3338da7e8f2f62e5cf805e7c6d281c1c23
git rev-parse b135281f7e5e196be69ca6a29bda54108f34740f:ERCS/erc-8373.md
388f3c64792e220799b78819830896a5bdfcf644
git rev-parse b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/README.md
4f26086bf36c1cb433b84d146d3b3c5878d0e37c
git rev-parse b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json
93d08aa8a032142dce27a86dde87096fdc638af5
git rev-parse b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/recovery-classes-vectors.json
b89114536e963cb9bf0c084297b847cba10e670f
git rev-parse b135281f7e5e196be69ca6a29bda54108f34740f:assets/erc-8373/recovery-d5-transition-vectors.json
03a20af6bfbdafe64def89f2eed12e8e97788f92
git rev-parse e89d4aa0cacea03134da02be5cf220c68f5cf254:ERCS/erc-8373.md
c0aa9a74551651280d30fe307ffe56a0081e0306
git rev-parse d49809feab495cefec2a4f4d8b2e10f4ec459290:assets/erc-8373/pq-key-binding-v1.custody-vectors.json
023b0a4e3b2da54f2aa666fa88f4cfd629a81532
```

The previous-head equivalents for the four unchanged assets have the
same blob IDs; the following commands allow a separate membership
check. These were not executed here.

```text
git rev-parse e89d4aa0cacea03134da02be5cf220c68f5cf254:assets/erc-8373/README.md
4f26086bf36c1cb433b84d146d3b3c5878d0e37c
git rev-parse e89d4aa0cacea03134da02be5cf220c68f5cf254:assets/erc-8373/pq-key-binding-v1.terminal-transfer-vectors.json
93d08aa8a032142dce27a86dde87096fdc638af5
git rev-parse e89d4aa0cacea03134da02be5cf220c68f5cf254:assets/erc-8373/recovery-classes-vectors.json
b89114536e963cb9bf0c084297b847cba10e670f
git rev-parse e89d4aa0cacea03134da02be5cf220c68f5cf254:assets/erc-8373/recovery-d5-transition-vectors.json
03a20af6bfbdafe64def89f2eed12e8e97788f92
```

## Method and applicability

Standard-library calculation, separate from the custody calculation.
The same derivation functions are retained from the earlier pinned
record; the text delta and provenance checks are updated.
The proposed expected results and third-party reviews on these same
heads were seen before this calculation; it is not blind. No reference
checker or enforcer was imported, read for this calculation or executed.
All thirteen model results and counterfactual results are computed
before any comparison with expected fields. The recovery reference
labels are read only after the reference shapes are identified.

The fixture description expressly models only terminal steps 1, 6, 7.
It supplies authority as an abstract input, a verified transfer, block
numbers as proxy anchor times, an already-lifted flag, and in one case
an abstract valid fleet recovery. It does not supply raw records,
signatures, anchor proofs, predecessor continuity, subject, state tip,
complete history, recovery epoch or commitments. Steps 2-5 and 8 are
not exercised. Step 7(b)-(h) is stipulated in case 4, not derived. A
model admit means only that the exercised terminal steps do not block.
No case establishes full new-owner binding admission. A model refusal
at step 6 or 7 presupposes the earlier checks were passed; step 1 holds
before any successor or recovery check. This file alone cannot prove
record authentication, transfer finality, completeness, or actual
anchor times from positions.

The derivation uses L208-224 (identity state, inclusive anchor-time
application, evidence before content, step 1 and step 6), L225-248
(recovery, ordinary admission and state preservation), and L258-270
(new transfer, authority and position treatment). Position order is
lexicographic by block, transaction and log only within a chain. A
terminal with a stipulated verified authority is admitted to history;
refuted is excluded; unverifiable prevents establishing history.
The comparison to the binding uses the stipulated anchor-time proxy,
not its transaction or log order. The new authority predicate is
resolved only against the transfer. Authority proof itself remains
undefined. The model interpretation preserves given authentication
outcomes. A separate historical literal-reading comparison overrides
them to demonstrate the conflict in L270 of the previous head,
e89d4aa0. That reading is no longer present in the revised text.
The current text does not define a complete authority check.

## Sentence-level classification

E = existing behavior or scope explicitation; N = new normative
behavior if adopted; U = unresolved classification or scope. Impact
is a separate dimension: I = identical on the stated projection,
R = changed evidence with the same decision, D = changed decision,
? = no general comparison established. No assumption of identity of
old and new complete decisions is made: the old text does not define
historical authority or the new-owner admission route. The references
below identify the sentences by their sequence in each paragraph.

| Head sentence | Category | Impact and basis |
|---|---|---|
| L256 S1: interaction of transfer and terminal records | E (scope) | I, descriptive |
| L256 S2: no lift/admission route; new owner's binding open | E for no new lift, U for succession | ?, L210, L225-244; admission cannot be derived |
| L258 S1: transfer defined by registry record at position | N (new input/authority boundary) | ?, no corresponding integrated transfer test |
| L258 S2: verified transfer evidences owner change only | E as limit on existing recovery authorization | I for terminal steps, no independent transfer authentication |
| L258 S3: not terminal/revocation/lift/recovery/continuity; MUST NOT substitute | E for existing requirements, N if applied as new transfer predicate | I for cases 1-2 under stipulated history; integrated step 7 requires independent recovery |
| L260 S1: inclusive anchor-time application to successor regardless of holder | E for same subject and authenticated history | I; L210, case 11 tests same-time application |
| L260 S2: earlier terminal survives transfer; absolute retirement and fleet lift only | E for successor of same identity | I, L210, cases 1-5; authority at prior position remains to be specified |
| L260 S3: MUST NOT use transfer to start chain avoiding terminals | N for a new genesis beyond existing successor admission | ?, candidate succession route open |
| L262 S1: terminal history authenticated only | E | I, L208 |
| L262 S2: authority at record position, not current owner | N historical predicate | ?, base has no complete historical authority rule; cases 8-10 model it |
| L262 S3: three reported authority outcomes | E vocabulary, N explicit record-level reporting | ?, L129 and L296 give evidence terms, not this new check |
| L264: verified enters terminal history | E if fully authenticated | I, L208; no cryptographic test here |
| L265 S1: refuted means failed entitlement or authenticating evidence | E for failed evidence, N for historical entitlement predicate | ?, cases 7/9 exclude the record |
| L265 S2: excluded and affects no decision | N explicit exclusion policy | ?, no prior complete record-authentication procedure |
| L265 S3: forged failing evidence holds nothing | N as explicit exclusion; consistent with L129 non-mutation | ?, model case 7 |
| L266 S1: unavailable or incomparable dependent authority is unverifiable | E for missing evidence, N for positional dependency | ?, cases 6/10; order cannot stand in for auth |
| L266 S2: step 1 stop, no state change | E conditional on history unestablished; N for new trigger | I for given unestablished history; otherwise R/D possible |
| L268 S1: on-chain position tuple | N | ?, new ordering data |
| L268 S2: same-chain lexicographic strict order | N | ?, cases 8-10 exercise before/after/incomparable |
| L268 S3: distinct records cannot share one log position | N model assumption | ?, no same-position fixture; assumes one record per identified log |
| L268 S4: different chain/no position incomparable | N | ?, case 10 |
| L268 S5: positions decide order against transfer only | N scope restriction | ?, application to successor stays L210 |
| L268 S6: no tie-break; dependent authority cannot run | N | R/D possible; case 10 has no resolving comparison |
| L270 S1: unverifiable holds all successor paths until determined | E for step 1, N for unresolved terminal trigger | ?, rotation/recovery/qualifying new-owner successor stop before step 7; no state mutation |
| L270 S2: check runs when no transfer bears on the record; integrated fixture results stand | E for fixture-backed behavior; U for complete authentication rule | I on modeled pairs; removes previous literal conflict, but the owner authentication route is evidenced by normative fixtures, not a normative signature-role clause |
| L270 S3: signer and entitlement at record position open; dependent authority cannot yet be checked | U for signer, N for historical predicate and dependent hold | ?, model supplies outcomes, not proofs; narrows previous universal prohibition |
| L270 S4: writing the authority rule does not end every hold | E, explicitation of L268 and L266 | I on modeled pairs; case 10 remains refuse/unverifiable |
| L270 S5: incomparable dependent authority produces a permanent hold under Positions | E as consequence of the proposed L268 rule, N relative to the integrated base for positional dependency | I on modeled pairs; permanence conditional on current Positions and absent a resolution route |
| L270 S6: hold not termination | E evidence/decision distinction with explicit new label | I on model pairs; no new decision enumeration |
| L270 S7: successor-only hold; current tip open | U scope | ?, artifact decisions not exercised |
| L272 comment: terminal authentication OPEN | U, preexisting omission | ?, no terminal signature role; no operative rule |
| L274 comment: finality and reorganizations OPEN | U | ?, not tested |
| L276 comment: current tip OPEN | U | ?, not tested |
| L278 comment: succession alternatives (a)/(b) OPEN | U | ?, cross-PR analysis below; explicit indices 8 and 11 now cited, neither alternative established |
| L280 S1: pre-incident compromise versus sale indistinguishable by this evidence | E as limit of the evidence | I, not an assertion about all external evidence |
| L280 S2: MUST NOT infer previous key uncompromised from transfer | E scope explicitation | I; no intent or key-health predicate in model |
| L353 table row: terminal transfer vector file | N as new coverage of new rules | ?, only model results, not full authentication or admission |
| L373 security S1: transfer cannot be recovery | E for existing fleet-only lift; N for general cross-owner path | I on stated model; full new-owner path open |
| L373 security S2: keeps both terminals in force | E for same subject successor | I conditional on authenticated history |
| L373 security S3: refuted holds nothing, unchecked holds every admission | N explicit trigger; U scope/duration | ?, L270 now explicitly describes persistence even after authentication rule exists; no change to this security bullet |

The new table row sits in a list of normative conformance files, but
this fixture expressly declares MODEL-ONLY. It can cover the abstract
steps without being a complete test of authentication or new-owner
admission. State that scope explicitly if retaining the normative row.
The earlier `pass` vocabulary issue is no longer present in the new
subsection or expected fields. L296 uses admit/refuse and the existing
evidence vocabulary; hold describes refuse/unverifiable here, not a
new enum. A reason is still required for unverifiable (L300); the
fixtures compare only two fields, not reason codes or state patches.

## Case-by-case derivation

Zero-based. Every row below is derivable only for the abstract terminal
steps, assuming the fixture's authentication and other boundary
conditions. Full admission is not derivable for any row. In particular
case 4 does not prove a valid fleet recovery. Cases 6 and 8 now have a
binding position; case 11 explicitly tests same-block ordering.

| Index | Model result | Evidence | Earliest modeled disposition |
|---:|---|---|---|
| 0 | admit | verified | terminal steps clear; step 8 not exercised |
| 1 | refuse | refuted | 7a |
| 2 | refuse | refuted | 7a |
| 3 | admit | verified | terminal steps clear; step 8 not exercised |
| 4 | admit | verified | 7 stipulated recovery |
| 5 | refuse | refuted | 6a |
| 6 | refuse | unverifiable | 1 |
| 7 | admit | verified | terminal steps clear; step 8 not exercised |
| 8 | refuse | refuted | 6a |
| 9 | admit | verified | terminal steps clear; step 8 not exercised |
| 10 | refuse | unverifiable | 1 |
| 11 | refuse | refuted | 6a |
| 12 | admit | verified | terminal steps clear; step 8 not exercised |

13/13 pairs, 26/26 fields match. No independent authority or transfer
proof is asserted. The integrated steps are used with stipulated inputs;
new L264-268 supply the authority-history treatment and the historical
position predicate in cases 8-10. Cases 6-7 distinguish unavailable
versus failed checks. Cases 11-12 depend on integrated L210 application,
not an ordering of terminal and successor positions.

## Discriminating controls

Counterfactuals are independent semantic projections, not execution of
authors' mutants. Forcing the conditional authority predicate true
while ignoring transfer order changes pairs 9 and 10; only case 9
changes decision. Case 10 changes refuse/unverifiable to refuse/refuted
if the mutant additionally treats the cross-chain block proxy as
comparable to the binding. That additional assumption is deliberately
invalid and is not a normative cross-chain time comparison. Without
it, applicability would be undetermined, not a derivable refusal on
that ground. Case 8 is the before-transfer control. Forcing every
record's authority verified changes pairs 6, 7, 9 and 10 under the
same explicit proxy assumption; decisions change 7 and 9. Applying
by log position instead of anchor-time changes case 11 only; case 12
is the later-anchor control. Case 0 controls absence of terminals.
Cases 1-4 distinguish unlifted, already lifted and stipulated fleet
recovery. Case 5 checks absolute owner terminal. These results are not
an exhaustive mutation campaign.

## Closed wording conflict: historical literal authority-check prohibition

At the previous head e89d4aa0, L270 S2 said no terminal record's
authority check could run while the rule was open. Applied literally
to every record, it conflicted with the model's stipulated verified and refuted outcomes and with the already
integrated recovery-class fixtures. For the new model cases, forcing
all present terminal records to unverifiable changes pairs 1, 2, 3, 4,
5, 7, 8, 9, 11, 12; decisions change 3, 4, 7, 9, 12. Cases 6 and 10
are already holds; case 0 has no record. This counterfactual is retained
solely as historical evidence, not an alternative reading of the
current head. The output key is historical_literal_no_authority_check.

The reference file recovery-classes-vectors.json is listed as normative
at L354. It carries two owner-authenticated classify cases with
`terminated`: `kill_valid_terminated (owner)` and
`kill_valid_terminated (incident)`. Neither can establish termination
under the universal literal prohibition. Two other classify cases
carry the same authentication path but are rejected for other reasons;
we do not invent a replacement classify vocabulary. Twelve bind_gate
cases carry a prior owner-authenticated terminal; they are enumerated
in output.txt. If these gates are treated as successor admission with
unestablished history, all stop at step 1. In particular
`bind_after_terminal_incident_LIFTED_by_seed_rotation__admit` changes
from admission to refusal/unverifiable, before the fleet path can run.
The other eleven already reject; their reference file has no evidence
field, so a change of evidence is not measured. This was a literal
scope conflict, not a claim that the source checker was executed or that owner-at-position authorization is established by
these fixtures. The current L270 S2 explicitly preserves their results
when no transfer bears on the record. The no-transfer authentication
route is supported by the integrated normative recovery-class fixtures
(L354), not by an operative normative sentence assigning a signature
role. Signature verification (L98 onward) still specifies five PQ
roles and none for a terminal record. Historical authority at a position remains open. The reference
list and literal_* fields in output.txt describe the previous reading,
not current fixture failures.

The integrated transition model likewise stipulates `history` and
`terminals` for `subject`, not a new independent authentication. Its
valid incident recovery and normal rotation after recovery have a
verified history containing a terminal. If a new implementation were
required to reclassify those stipulated histories as unverifiable, both
would stop at step 1 (the sequence would stop before its first lift).
The reference states need not be discarded under a reading preserving
already authenticated history. The revised wording removes the
universal prohibition; these histories need not be reclassified merely because the positional authority rule
is open. L129 already requires an enforced boundary for
pre-authenticated transitions.

## Documented limit: incomparable position and duration

Case 10: chainId 8453 versus chainId 1. Its historical authority depends
on before-transfer order, which L268 cannot establish. L266 and step 1
therefore give refuse/unverifiable without changing state, not a
terminal_owner termination. Merely specifying which key authenticates
an agent_terminal does not make these positions comparable. Under the
current position rule, and absent independent evidence or a specified
resolution route, the hold has no defined end. It stops rotation and
fleet recovery before step 7, and any buyer path that uses successor
admission. A new genesis route is not yet defined, and this record
cannot extend the hold to that route or to current-tip artifacts.
L270 S4-S5 now explicitly distinguish the persistent incomparability
limit from the open authentication rule. The unchanged security
consideration (L373) is read together with this explicit limit.
The duration finding is closed as a documentation correction, not a
resolution of the hold itself. "Permanent" is conditional on the
current Positions rule and the authority dependency; it is not a
proof that every cross-chain record must block under any future rule.

## Cross-PR consistency: indices 8 and 11 of #2338

The exact custody fixture at d49809f is a separately pinned input.
It matches the published custody derivation input. L278 now expressly
cites indices 8 and 11, both resolving buyer-genesis; the citation
correction is closed but the succession choice is not. Index
7 is the seller-key artifact after sale, not the buyer-genesis witness.
Indices 8 and 11 each supply only the buyer's own genesis, no previous
tip, predecessor link, continuity signature, identity-wide terminal
history or recovery state. They expect resolved buyer-genesis in both
cases, respectively ADMIT with buyer companion and REJECT with seller
companion. That is a model of candidate (b), not (a) in L278. The
separate custody calculation verifies both outputs given the admitted
chain, not genesis admission. Candidate (a) cannot be evaluated using
these inputs: integrated step 3 requires the same subject and previous
tip, and step 8 or step 7 requires authority. The integrated transition
reference uses subject registry:8 and verified history, with persistent
tip, lift mark and consumed epoch. A new owner's genesis is not an
independent reset of that state under an already specified rule; no
such rule is defined here. Candidate (b) would require a decision on
preservation of identity-wide history as well. This record identifies
the split, without choosing a design or claiming the independent
reconciliation package was inspected.

## Remaining open issues

Succession, the terminal-record signer and authority at its position,
finality/reorganizations and the scope of the hold on the current tip
remain open (L272-278). The three wording/citation findings are
addressed; no full admission or authentication result follows.

## Reproduction

Export the nine pinned files into one directory with the local paths
shown above, including the previous ERC text and the cross-PR file.

```text
python -I reproduce.py <input-root> > output.txt
```

Compare the stdout bytes with the recorded output.txt. Exit 0 means the
13 model pairs match, not that open issues are resolved. Exit 2 means
an identity or modeled input check failed; exit 1 denotes mismatches.
This record contains no executed implementation, real signatures,
proofs of membership in the anchored history, finality or proof that
an alternative admission route is secure. No full conformance claim.
