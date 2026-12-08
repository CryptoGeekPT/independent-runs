# ERC-8373 ownership changes: independent normative derivation (#2338)

## Target and status

2026-12-08. ethereum/ERCs PR #2338, head
`d49809feab495cefec2a4f4d8b2e10f4ec459290`, base
`26d98cf60817ded11bf7a2fe56b964071fca908d`. Scope: the added Ownership
changes subsection, the conformance table entry and twelve v1 custody
fixtures. The separate ERC-8547 column is informative, not ERC-8373
conformance. Review of a proposed change, not approval or freeze.
The nine previous cases remain unchanged; three negative cases have
been added. The exact ERC-8547 reference is 2b2afea.

## Inputs and provenance

All paths are in ethereum/ERCs. Obtain the proposed heads from
`refs/pull/2338/head` and `refs/pull/2319/head` respectively, but use the
fixed commits for reproduction. The reproducer checks size, SHA-256 and
Git blob ID. It does not check commit-tree membership; the commands
below specify the separate check and the expected blob IDs. ERC-8547
is the draft in PR #2319, not a document merged into master in the
reference state examined here. The custody description cites #2319 and
an author confirmation dated 2026-12-08, not a commit; this record fixes
the exact reference text. The commands below state the pinned tree membership and expected blobs
from the supplied provenance. This record checks the exported bytes,
not the repository trees.

| Local input path | Bytes | SHA-256 |
|---|---:|---|
| `base/erc-8373.md` | 59669 | `2e02387adfc1a7882767d8e31fcb450db4d397b545c56dcb7da0d3cf1d204e4c` |
| `base/README.md` | 12646 | `65b97fb67a46f2ea81b2c99adc22aeddffd4db0b9fde3b006419fe0f987d28e7` |
| `head/erc-8373.md` | 60891 | `cabbdce369fdaf381bb6bb428077e49ef96a0e11a84950fe01f81de6adbcd606` |
| `head/README.md` | 13721 | `f999b4342e4c0f960e30df718183f45f46f2c379368c80f13590caf5c50dbb97` |
| `head/pq-key-binding-v1.custody-vectors.json` | 21018 | `eae92f86d2200f3d2a5c5d61dfded929942ac4b7d9d50bd352a163c17048b695` |
| `ref-erc8547/erc-8547.md` | 37295 | `b6d02124c263492f1dd2f246b847f4984fa43db0220fa5bc14a8c53d7b2857e2` |
| `head-previous/erc-8373.md` | 60867 | `b87fc374117e56a6c60b4539fe92d578a8be90af7dae451f8d07213b18ae676b` |
| `head-previous/README.md` | 13717 | `c581348d6abcefaa0759c13cdde0984fab97f28879b904f9196f245670507bf5` |
| `head-previous/pq-key-binding-v1.custody-vectors.json` | 21014 | `61496ccfbddd2866dc01ce93f060c75d87b318cbf9005e6c2af44b09b0f2be47` |
| `ref-erc8547-previous/erc-8547.md` | 35500 | `2dea1b784131090fe9a8746f90b122b697cf9886bbfd143efa9a11424583e841` |

```
git rev-parse 26d98cf60817ded11bf7a2fe56b964071fca908d:ERCS/erc-8373.md
4304718a532b7a3f49077050f0dfef9c22b29db1
git rev-parse 26d98cf60817ded11bf7a2fe56b964071fca908d:assets/erc-8373/README.md
b626be3338da7e8f2f62e5cf805e7c6d281c1c23
git rev-parse d49809feab495cefec2a4f4d8b2e10f4ec459290:ERCS/erc-8373.md
2e3c66a8fd49c11865f0c7b3d9239e2fb7fd3033
git rev-parse d49809feab495cefec2a4f4d8b2e10f4ec459290:assets/erc-8373/README.md
029ad1516eb5d08844d14789f177aca489532c40
git rev-parse d49809feab495cefec2a4f4d8b2e10f4ec459290:assets/erc-8373/pq-key-binding-v1.custody-vectors.json
023b0a4e3b2da54f2aa666fa88f4cfd629a81532
git rev-parse 2b2afea0c990c8adeba5e7ac2ec7d89215b8b60b:ERCS/erc-8547.md
c3da9a453b54269f285ba1c063c19daeec5d97f9
git rev-parse 44f18e30886c0dc4ad782aef4601c380fca5deb2:ERCS/erc-8373.md
7988ce0f0266d00701cca82ee8aa26a83497d82b
git rev-parse 44f18e30886c0dc4ad782aef4601c380fca5deb2:assets/erc-8373/README.md
8cfdc9cb2f9e339573b3e2495cc83e633d903c70
git rev-parse 44f18e30886c0dc4ad782aef4601c380fca5deb2:assets/erc-8373/pq-key-binding-v1.custody-vectors.json
ccb96c6f8c4402050361bd0d3a8503a8a139aeef
git rev-parse eec8b48ec6dec1a1b3219dcb2444deb1741d70ea:ERCS/erc-8547.md
1913c2218d30f0bf4a536fbcf2be16a574176fb3
```

## Text and vector changes

The delta from 44f18e3 to d49809f changes only ERC-8373 L202 and L204.
L202 aligns the informative example with the external authority rule:
the first transfer away from the bound key after its anchoring
transaction, not after activation. L204 limits the transaction-origin
claim to Ethereum-transaction anchoring and states that this ERC
specifies no proof-of-possession route for a contract address. The
previous blanket sentence about an identity held by such an account
is removed. Neither change alters the modeled cutoff rule.
Removing the Ownership changes subsection (L198-204) and table row
(L333) reconstructs the base ERC byte for byte. Removing the custody
row and two reproduction commands reconstructs the base asset README.
The asset README and vector description change only the cited external
rule; all twelve case objects and other vector metadata are identical.
The script checks these deltas and both reconstructions. This is not
an independent implementation comparison. The checker is not examined.

The ERC-8547 delta from eec8b48 to 2b2afea is confined to three wallet-set
hunks (around L311, L363 and L504). L83-97 and L232-243 are byte-identical
as lines. Ownership epochs now starts at L369; its history requirement
is at L375-376. No change to the informative derivation follows.

## Method and scope

ERC-8373 line references refer to d49809f. All cases use v1, C = 1800,
one classical identity per case, an anchored genesis, no revocations or
terminal records, and zero or one successor. All B equal their anchor
A. The ordered fixture bindings are stipulated admitted and
authenticated, and artifact anchoring and classical verification are
stipulated successful. Companion presence, key and validity are
fixture inputs, not verified signatures. No reference enforcer or
custody checker was imported or executed. Expected results and third-party reviews of the same heads were
visible before derivation: independent calculation, not blinded derivation.

L35-43 define keys and anchoring; L129 requires verified transitions
or an enforced pre-authenticated boundary. L184-194 establish
B = max(anchor, activated_at), selection of the last eligible binding,
and inclusive activation. L135-143 and L149 set the v1 cutoff. L267-276
require resolution before cutoff comparison and distinguish evidence
and decision. None of those rules takes token transfers as an input.
The script projects binding and artifact inputs through a whitelist
without reading the values of identity, expected,
erc8547_anchor_time_authority or note for ERC-8373. It completes all
twelve normative derivations before the separate ownership-dependent
calculations. Expected fields are read in the later comparison phase.

## Sentence-level normative assessment

Category and behavioral impact are separate dimensions. EXISTING_BEHAVIOR
means coverage or explicitation of an existing rule. IDENTICAL_ON_MODELED_INPUTS
means no change under that rule for these inputs, not a proof over all
inputs. OPEN identifies a scope issue whose impact is not established.

| Sentence (head) | Normative category | Behavioral impact and basis |
|---|---|---|
| L200 S1: validity and resolution depend only on anchored chain | EXISTING_BEHAVIOR | Identical on modeled inputs. Anchored binding chain is existing terminology (L43, L135); admission and authentication still apply (L73-82, L88-90, L129, L272). A reminder of this prerequisite would be editorial, not a blocking finding. |
| L200 S2: transfer, sale or return is neither rotation nor revocation | EXISTING_BEHAVIOR | Identical. L180-181 and L129 require specific authenticated records, not changes in custody. |
| L200 S3: bytes/address/anchor unchanged; MUST NOT treat transfer as either | EXISTING_BEHAVIOR | Identical. L38-39, L71, L129, L180-186 establish the objects and events. Transfer alone cannot rewrite an anchored record or satisfy the rotation/revocation conditions. An actual independently authenticated transition in the same transaction is still a transition. |
| L200 S4: binding remains evidence of which key was chosen and when | EXISTING_BEHAVIOR, conditional on verified original binding | Identical. L88-90 and L129 require possession and authentication. This is not a claim of current authority or of in-force status after a separate revocation. |
| L202 S1: authority over identity after holder change outside ERC | EXISTING_BEHAVIOR (scope explicitation) | Identical. L15-17 and L151 distinguish cutoff/key resolution from other authorities; L180-194 do not consult token ownership. The ERC still determines authority within its own binding chain. |
| L202 S2: identity standard decides, e.g. first outgoing transfer after A | EXISTING_BEHAVIOR (informative scope example) | Identical on modeled inputs; aligned with 2b2afea L83-97. Not a new ERC-8373 rule. The former activation-boundary example could misdescribe external authority for A < T < B. |
| L202 S3: approval listing transfers nothing | EXISTING_BEHAVIOR as stipulated ownership fact | Identical. Approval-only listing, not a claim that approval cannot accompany a transfer. Case 6 supplies no Transfer. |
| L204 S1: when Ethereum transaction is the anchor substrate, transaction originates from bound address; contract account cannot originate one | EXISTING_BEHAVIOR (scope explicitation) | Identical on modeled inputs; conditional wording matches L88 and address-form proof at L60. No contract binding attempted. |
| L204 S2: no specified proof-of-possession route for a contract address | EXISTING_BEHAVIOR (scope explicitation) | Identical on modeled inputs. L35, L39, L60, L88, L92 and L108-115 do not define such a route. The previous blanket restriction on the identity is removed; no new restriction or route is introduced. |
| L333: normative custody file table entry | EXISTING_BEHAVIOR coverage for ERC-8373 projection | Twelve cases; no changed normative cutoff rule. The ERC-8547 field is expressly informative. |

F1 (L200 S1) is an editorial suggestion only. The term anchored binding
chain already carries the specification's context. F2 (L204) is closed:
the conditional substrate wording and explicit absence of a specified
contract-address possession route remove the former scope ambiguity.
This does not invalidate existing bindings or establish a new contract
binding mechanism. The fixtures do not attempt contract-address admission.

## Results: ERC-8373 v1

Case indices are zero-based. All states are in_force. Case 0 is before
C; cases 1-8 are at or after C and supply a valid companion under the
resolved key. Cases 9-11 are at or after C and respectively supply an
invalid companion, no companion, and a valid companion under the
wrong key. Cases 4 and 5 resolve the seller-rebind successor at or
after B = 3500. No clause requires the PQ key bytes to differ from
those of the predecessor. L180 and L129 nevertheless require the
predecessor link and dual authorization, absent from these fixtures.
Admission of the successor is assumed, not exercised. Case 8 resolves
a separately supplied buyer genesis, not a rotation from the seller.
Case 11 supplies the same buyer chain but a companion under the
seller key.

| Index | t | B | Resolved | Decision | Evidence | Informative 8547 |
|---:|---:|---:|---|---|---|---|
| 0 | 1500 | 1000 | seller-genesis | ADMIT | verified | true |
| 1 | 2000 | 1000 | seller-genesis | ADMIT | verified | false |
| 2 | 2500 | 1000 | seller-genesis | ADMIT | verified | false |
| 3 | 3200 | 1000 | seller-genesis | ADMIT | verified | false |
| 4 | 3500 | 3500 | seller-rebind | ADMIT | verified | true |
| 5 | 4000 | 3500 | seller-rebind | ADMIT | verified | true |
| 6 | 2500 | 1000 | seller-genesis | ADMIT | verified | true |
| 7 | 3200 | 1000 | seller-genesis | ADMIT | verified | false |
| 8 | 3200 | 3000 | buyer-genesis | ADMIT | verified | true |
| 9 | 2500 | 1000 | seller-genesis | REJECT | refuted | false |
| 10 | 2500 | 1000 | seller-genesis | REJECT | refuted | false |
| 11 | 3200 | 3000 | buyer-genesis | REJECT | refuted | true |

12/12 cases and 60/60 fields match. Field status is not uniform: decision
and governing binding are normative derivations under the assumptions
(resolved is a fixture name, not an authenticated content-address).
Evidence verified is a reasoned projection of stipulated successful
checks under L265-276. Refuted is a reasoned projection when the required companion
condition fails, rather than a check being impossible to complete
(L139-143, L271-275); the text does not assign that label expressly
to each of these failures. Exact rule and resolution_reason labels are
implementation diagnostics, not normative state names (L196). Their
comparison does not establish that the text mandates their spelling.

This file alone previously allowed an enforcer that never checks the
companion to pass all 45 fields of the nine positive cases. The new
negative cases 9 (invalid), 10 (absent), and 11 (valid under a wrong
key) reject. In a separate non-normative counterfactual, forcing the
companion condition true changes decisions 9-11 to ADMIT, while all
45 fields of the original nine cases still match. Accepting any valid
companion irrespective of its key changes only case 11. The script
calculates both hypotheses without executing an implementation mutant.
The specific companion-bypass coverage limitation is resolved at this
head; this is not a claim of exhaustive coverage or of coverage by
other files.

## Discriminating power: non-normative counterfactual

Inject a synthetic revocation at each transfer against the last binding
eligible at that transaction position, retaining the earliest revocation
for its target. Do not restore an earlier binding on return. A later
stipulated admitted successor still becomes eligible at its B. This
is not an authenticated revocation or execution of the supplied checker.
Cases 1, 2, 3 and 7 change ADMIT to REJECT, state to authority_revoked
and resolved to none. Controls 0, 4, 5, 6 and 8 stay ADMIT. Case 1 checks
inclusive revocation; case 4 inclusive activation. Case 8 is a control
for this particular counterfactual because the buyer's inbound transfer
precedes its binding at the same timestamp: there is no eligible buyer
binding to revoke at that position. A different timestamp-only mutant
that includes an as-yet-unanchored binding would reject case 8; the
4/5 split among positive cases is conditional on the specified
ordering model. Cases 9-11 are already REJECT and are not positive
controls. Their unchanged decision does not imply unchanged state or
resolved binding; the output retains those fields. Case 11, like
case 8, excludes the buyer inbound transfer from revoking the new
binding. Case 7 is
anchored at 3200, after the sale at 3000, not historical before sale.

## Separate informative ERC-8547 derivation

Reference 2b2afea, L83-97 and L232-243: verify the owner at the binding's
anchoring transaction position. The key's authority begins at B and
ends permanently at the first transfer away from that key after the
anchoring transaction. If an outgoing transfer occurs between A and a
delayed B, the authority interval is empty: no authority starts at B.
The former question about delayed activation is thus answered by the
new text, not by these vectors (all B = A). The reference distinguishes
integrity, action-time, anchor-time and current authority. The optional
ownership epochs profile requires complete canonical history (L369-376).
The fixtures supply ordered transfers; neither that history nor the
transaction positions are independently authenticated here.

Case 1 is false at the inclusive outgoing transfer (t = 2000). Case 4
is true at the new inclusive activation (t = B = 3500). Case 3 stays
false on return until a new binding takes effect. Case 6 has no Transfer.
Cases 8 and 11 have A = B = 3000 and the transfer into the buyer at 3000. The
fixture stipulates that the inbound transfer precedes anchoring. Its
position cannot be inferred from timestamps alone; the reproducer
accepts the stipulated inbound ordering, not a general equal-timestamp
rule. The owner at anchor is the buyer, no outgoing transfer follows,
and t = 3200 lies in its authority interval. Thus cases 8 and 11 are true.
The separate column matches 12/12 (six true and six false). Case 11
remains true for the binding key despite rejecting its wrong-key
companion under ERC-8373. It is a
conditional key-authority calculation, not a log integrity check or
a determination of action authorization. In case 0 there is no PQ
companion, so true is not evidence that a PQ signature was verified.

## Reference wording alignment

The former reference mismatch is closed at d49809f. ERC-8373 L202,
the custody JSON description and the asset README all now refer to the
first transfer away from the bound key after its anchoring transaction.
The reference 2b2afea L89-93 agrees. The previous example used B instead
of A, which matters when a transfer occurs between A and a delayed B.
All twelve cases have A = B, and the same-time inbound order remains
stipulated. The correction does not change any of their results. The
separate external draft's smart-account wording at L95-97 is unchanged;
this record closes the ERC-8373 wording reservation, not a review of
all ERC-8547 account-authority rules.

## Open: identity continuity and terminality

In the pinned head, `agent_terminal` appears once (L216), as an
"authenticated" record. The signature role table L119-125 lists five
roles and none for terminal records. L206-262 (recovery/admission) is
byte-identical to base L198-254 after removing the ownership insertion.
L218 and L222 onward address successors, not a second genesis for an
identity with an existing chain. The recovery transition fixtures
supply terminal records as pre-authenticated state (`kind`, `anchor`,
`history`); this was checked separately, not by this custody script.
No rule for who signs or anchors a terminal or for a second genesis
is established here. This is an open issue in the existing model, not
a defect introduced by the ownership PR alone.

The separate proposal #2339 at e89d4aa0 leaves new-owner admission
open between (a) a succession predicate referencing the previous tip
with inherited state and (b) new-owner genesis. Custody indices 8 and
11 already model (b): a single buyer-genesis, resolved buyer-genesis,
respectively ADMIT and REJECT. The latter rejects the wrong-key
companion, not genesis admission. Neither proves admission of that
genesis. No predecessor or continuity evidence for (a) is supplied.
The open cross-PR issue is not resolved by these twelve matches. The
custody derivation does not incorporate the other PR or change any
result to follow an unmerged rule.

## Reproduction

Export the ten pinned files to the local input paths above. From the
record directory, using Python 3 and only its standard library:

```
python -I reproduce.py INPUT_DIRECTORY > replay.txt
```

Compare replay.txt byte for byte with output.txt. Use a shell preserving
stdout bytes (for example cmd.exe or a POSIX shell); older PowerShell
redirection may transcode output. Exit 0 means all compared fields
match; 1 means a comparison failed; 2 means invalid input or unsupported
shape. Output is ASCII JSON with LF. This is a scoped derivation, not
a general verifier or mutation engine.

## Limits and disposition

No cryptographic checks, raw JCS/content-address reconstruction, anchor
proof, transition authorization, historical completeness, terminality,
contract behavior, implementation replay or Solidity checks were
performed. No claim is made about actual transaction ordering or real
agent action authorization. The ownership noninterference rule is
existing behavior with identical impact on the modeled inputs. F1 is
editorial; F2 scope and the stale external reference are closed at this head.
Identity continuity and cross-PR reconciliation remain open. The specific companion-bypass
coverage issue is resolved in this head. The delayed activation issue
is answered by the pinned ERC-8547 text; cases 8 and 11 ordering is
stipulated. This record does not authorize freeze or PR approval.
