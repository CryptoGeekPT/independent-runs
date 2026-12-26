# ERC-8373 | Custody after a transfer

An independent normative derivation of the custody changes in ethereum/ERCs#2338,
merged on 26 December 2026. Version 1.0 extends the [8 December record][record]
from [d49809fe][earlier] to [ceb9c40e][merged]. The earlier record stands
at its own revision.

Case numbers are **one-based** throughout. Cases 8, 9 and 12 are array indices
7, 8 and 11. Line references refer to the merged ERC unless otherwise marked.

## Freeze and exposure

Phase 1 used only the first input archive. The five primary fields for each
changed case were computed from the merged text and the redacted inputs.
The SHA-256 of the 28,244-byte `derivation.json` was reported before release:

```text
9370e284ce7c8a4564324818749fe3ddf3bf27ab87a9f9301506b3cdeec95a5f
```

The phase 1 archive had SHA-256
`a10524292bcdaddc0eb705101507ff54f6e06e221b1a1199370c3cbaf18947aa`.
The release identifies both digests in `RELEASE.txt`. This record preserves
`derive.py` and `derivation.json` byte for byte. The release record documents
the sequence of events. The digests bind the bytes and cannot independently
establish chronology.

The earlier expected values of cases 8, 9 and 12 were seen on 8 December.
Their artifact objects are unchanged. Case 8 now includes the inbound
position. Cases 9 and 12 also identify a succession linked to the tip.
The redacted file exposed the description, case names apart from one
negative prefix, binding labels and nine other answers. The three updated answers,
notes and external authority values were withheld. The exercise was only
partially blind.

**Citation correction.** In the frozen `boundaries` entry for cases 9 and 12,
read L57 as [L56][formats] for the paragraph headed "Member formats".
L57 is blank. The specific predecessor format is at L65. The frozen file
retains the original reference.

## Comparison after release

All three primary predictions agree with the released answers in all five
fields (15/15). The nine visible cases agree in 45/45 fields. Together
that gives **12/12 cases and 60/60 fields**. The table below covers only
the three cases with withheld answers.

| Case | resolved | resolution_reason | rule | evidence | decision |
|---|---|---|---|---|---|
| 8 | seller-genesis | resolved_at_anchor_time | valid_pq_companion | verified | ADMIT |
| 9 | buyer-succession | resolved_at_anchor_time | valid_pq_companion | verified | ADMIT |
| 12 | buyer-succession | resolved_at_anchor_time | post_cutoff_no_valid_companion | refuted | REJECT |

The sale alone leaves the seller's binding in force in case 8. In cases
9 and 12 an admitted succession makes the buyer's binding govern. Case 12
has a companion valid only under the seller's key. L147 classifies that
failure as refuted.

`compare.py` replays the frozen derivation before reading the release.
For each field, `comparison.json` gives the prediction, reference value and
equality result. Each changed case is scored only on its frozen
`expected` object, for example `blindCases["8"].expected`. The two conditional histories are excluded from
the score. The comparison uses the extracted answers for 8, 9 and 12 and
the original merged file for the visible cases.

### Source and redaction checks

The [original vector file][vectors] has 25,693 bytes, SHA-256
`9260f2b7482156cbdbeacc9d3f0446bf3ff7441581c92a46b60a6082ce51462f`
and Git blob ID `1aece33d5fee55654bee1a8c063f13af197a5f3b`. The comparison
recomputes the Git object ID from the blob header and bytes. It checks both
ZIP pins and both internal manifests, then verifies the released extract
against the original, including the names and notes.

Reapplying only the transformations in `PINS.txt` reproduces the redacted
file byte for byte. For each changed case, three values became
`[withheld]` (the expected object, external authority flag and case note).
Two binding notes were masked, one each in 9 and 12. Only case 12 lost
the leading `NEGATIVE: ` label. All 12 edited paths are recorded as
zero-based JSON pointers. The external column is checked for file
integrity only.

## Observations for the authors

These limits concern what the custody fixtures can demonstrate. None changes
the five fields when the binding list is taken as an admitted chain.

1. **Anchor positions.** [L314-L315][positions] require the transfer to
   follow the tip's anchor and precede the buyer's anchor, with a complete
   transfer read. Cases 9 and 12 supply the transfer tuple and both binding
   times. Neither binding anchor has a position. Equal times permit distinct
   positions but cannot authenticate their order.
2. **Predecessor label.** In the original JSON [L401-L410][link9] and
   [L560-L569][link12], `seller-genesis` links two summaries. It cannot
   serve as the literal 64-digit lowercase hexadecimal content address
   required by [L65][formats]. These rows test resolution with a symbolic
   link, without testing the statement encoding or its digest.
3. **Classical signer.** The names describe a seller-key artifact in
   [case 8][artifact8] and a buyer-key artifact in [case 9][artifact9]
   and [case 12][artifact12]. The only artifact fields are `anchor_time`,
   `anchored` and `pq_companion`. In fact, 8 and 12 have identical
   artifact objects (original JSON L377-L385 and L605-L613). Their
   different decisions follow from the governing binding. The companion
   identifies a PQ key, and the binding identifies a classical key.
   Neither identifies who signed the artifact classically. The labels
   therefore describe a scenario the data cannot independently check.
   At t = 3200, after C = 1800, the modeled check uses the in-force
   PQ key ([L339-L340][procedure]).

## What the inputs establish

**Primary reading.** This is the ownership facet of the [conformance
table][conformance] (L391, L393, L410). Resolve each supplied binding list
as an admitted chain. L133 identifies the trust boundary for authenticated
transitions. The fixture supplies binding summaries and companion outcomes,
not raw signed statements or admission proofs. This reading also accounts
for the shorthand rebind in the unchanged rows. It permits a single
resolution rule for all twelve cases.

The model assumes the stipulated anchors, classical checks where required,
and an established history with no effective revocation, terminal record
or held rotation. L307 defaults vector anchors to final. It does not prove
completeness. L204-L215 govern the overlay on ordinary resolution. If a
registry history is required and cannot be established, the artifact is
unverifiable with reason `terminal_history_unverifiable` (L204, L215,
L342-L348). A registry-free subject has an empty terminal history by L215.
Silence about registry evidence alone does not establish that branch.

### From text to the five fields

| Field | Derivation at the merged revision |
|---|---|
| `resolved` | L139, L161, L184, L190, L192, L197, L200 and L336 select the last eligible entry of the whole v1 chain. Activation is inclusive. Without a delay, B is the binding anchor time. L211 leaves ordinary resolution standing here. L219 and L291 exclude transfer alone. L317 gives an admitted succession effect from B. The emitted value is the selected entry's name. |
| `resolution_reason` | L184 and L192 give successful resolution at artifact anchor time. L202 distinguishes the diagnostic from the normative state. The visible vocabulary renders this path as `resolved_at_anchor_time`. The state is `in_force`. |
| `rule` | L151, L155, L161 and L337 give a fixed v1 cutoff of 1800 from the input. L143-L145 and L339-L340 divide at t < C. At or after C, L120, L128, L147 and L149 require validity under the governing key. |
| `evidence` | A completed successful check gives `verified` (L339-L340, L344). L147 assigns `refuted` for absent, checked-invalid or wrong-key companions when required. An uncheckable companion would be `unverifiable` (L147, L342). |
| `decision` | Apply L143, L339-L340 and L344 to the resolved state and evidence. The custody file renders acceptance and refusal as `ADMIT` and `REJECT`. |

`fieldSources` records the line basis per field per case. The resolution
path and cutoff branch determine the meaning. The literal diagnostic
strings, binding labels and capitalization follow the visible fixture
convention. L202 does not prescribe those spellings. Neither diagnostic
drives the state or decision.

### Changed cases and the admission boundary

**8 (redacted JSON L344-L386).** The seller's B is 1000. Escrow at 2000
and settlement at 3000 add no binding or revocation (L219, L221, L291).
At t = 3200 the one-entry rule (L184) still selects the seller. The
required companion matches and is valid (L128, L143, L340). Reading sale
as automatic revocation would contradict L219. No second ERC-8373 rule
for this artifact follows from the buyer's ownership.

**9 and 12 (redacted JSON L391-L449 and L544-L602).** Both chains link
the buyer to `seller-genesis`. The four non-negative integers in
`succession_transfer` identify the inbound transfer at (1, 3000, 0, 0),
whose recipient matches the buyer (L66, L219, L310, L312-L313). The
seller's anchor at 1000 precedes the buyer's at 3000 (L245). Neither
transfer nor signature by the previous owner substitutes for succession
evidence (L270, L291, L317). At 3200 the buyer governs. Case 9 supplies
the buyer's companion. Case 12 changes the companion key to the seller's,
while retaining `valid: true`. L147 and L149 make key equality decisive.
L192 permits no fallback to the seller.

**Timing.** The transfer and buyer anchor share a timestamp. L314 requires
the transfer's position to precede the buyer anchor, while L245 compares
the two binding anchor times. L301's position order uses block number,
transaction index and log index on one chain. Within the sale block, any
distinct log follows (0, 0), the first possible index pair. The equal
times do not refute succession. They do not authenticate the positions
either (L39, L239, L301, L307). The fixtures give the transfer position,
not the two binding positions. L301 describes a narrower use of positions
for terminal authority. L314 expressly requires them for succession too.

**Conditional reading only.** If the buyer entry is a candidate awaiting
admission, the supplied summaries alone cannot prove the ordered checks
at L241-L248, L268-L271 and L310-L317. The symbolic predecessor label is
a placeholder for the digest required of an actual statement (L56, L65, L72).
A literal malformed member fails its format check if reached. A missing
proof cannot be treated as a failed comparison (L239, L342, L426).
The inputs do not establish an exhaustive transfer read (L315).
An unproved admission does not automatically give a seller verdict.

If a separate admission has refused the succession and an otherwise
established seller tip remains, L281 leaves that tip unchanged. The
following conditional outcomes apply to this different chain. They are
not additional predictions. Both use `resolved_at_anchor_time`.

| Case | Governing entry | Rule | Evidence | Decision |
|---|---|---|---|---|
| 9 | seller-genesis | post_cutoff_no_valid_companion | refuted | REJECT |
| 12 | seller-genesis | valid_pq_companion | verified | ADMIT |

## Continuity with 8 December

All nine complete case objects are equal after JSON parsing. The new
calculation agrees with each earlier and each visible merged answer.
Continuity is assessed against the earlier pinned vector objects.
All nine use the successful resolution path above. The comparison reads
the visible expected fields only after computing the results. The earlier
run's output and README are outside the supplied packages. The sentence
comparison below is reconstructed from the two ERC texts.

| Case | t | Governing entry | Deciding fact | Evidence / decision | Merged lines |
|---|---:|---|---|---|---|
| 1 | 1500 | seller-genesis | Before cutoff, classical check suffices | verified / ADMIT | L184, L192, L143, L339 |
| 2 | 2000 | seller-genesis | Escrow at t leaves the binding intact, valid companion | verified / ADMIT | L219, L291, L143, L340 |
| 3 | 2500 | seller-genesis | Escrow holds the token, valid companion | verified / ADMIT | L219, L221, L143, L340 |
| 4 | 3200 | seller-genesis | Return creates no successor, valid companion | verified / ADMIT | L184, L219, L143, L340 |
| 5 | 3500 | seller-rebind | Exactly B, valid companion | verified / ADMIT | L190, L192, L200, L340 |
| 6 | 4000 | seller-rebind | After B, valid companion | verified / ADMIT | L190, L192, L197, L340 |
| 7 | 2500 | seller-genesis | Approval only, valid companion | verified / ADMIT | L221, L143, L340 |
| 10 | 2500 | seller-genesis | Checked invalid | refuted / REJECT | L143, L147, L219, L340 |
| 11 | 2500 | seller-genesis | Absent after cutoff | refuted / REJECT | L143, L147, L219, L340 |

Cases 5 and 6 supply a second seller entry with the same PQ key. Its
admission is stipulated. The rows do not prove predecessor linkage,
rotation signatures or ownership at the rotation position (L133, L186,
L245, L270-L271, L319-L323). The changed binding name at equality
distinguishes resolution even though the same key can verify either way.

## Ownership changes, sentence by sentence

[Old L198-L205][earlier] and [merged L217-L224][merged]. A suffix such as
.2 means the second sentence on that line. Seven sentences are unchanged,
two revised and one added.

| Old | Merged | Sentence | Classification | Change and effect |
|---|---|---|---|---|
| L200.1 | L219.1 | Binding validity and resolution | Governing rule | Unchanged. Use the anchored chain. |
| L200.2 | L219.2 | Escrow, sale and return | Classification | Unchanged. None is a rotation or revocation. |
| L200.3 | L219.3 | Bytes, identity and anchor | Explicit prohibition | Unchanged. No reclassification of the transfer by the consumer. |
| L200.4 | L219.4 | Prior key choice and time | Evidentiary consequence | Unchanged. The historical choice remains evidenced. |
| None | L219.5 | New owner continuing an existing chain | Succession requirement | Added. Link to the tip with the canonical transfer position. Preserve terminal and recovery state. Refuse non-tip linkage or a malformed position (L245, L293, L310-L317). |
| L202.1 | L221.1 | Post-transfer authority | Scope and normative cross-reference | Revised. External authority is scoped to artifacts. Rotation ownership is checked separately (L319-L323). |
| L202.2 | L221.2 | Authority decided by another standard | External rule and illustrative example | Revised. The referent is now expressly artifact authority. The transfer example is unchanged. |
| L202.3 | L221.3 | Approval-only listing | Factual clarification | Unchanged. No transfer occurs. |
| L204.1 | L223.1 | Ethereum anchor sender | Existing requirement and substrate constraint | Unchanged. L89 requires the bound address to originate the transaction. |
| L204.2 | L223.2 | Contract address possession | Scope clarification | Unchanged. No such proof-of-possession route is specified here. |

## What this record does not establish

The results are conditional on the supplied chain and modeled signature
outcomes. They establish neither full admission nor an independent proof
of anchor finality, complete history, ownership, the identity of a signer
or any signature. The informative ERC-8547 authority result, the custody
checker and the successor-paths vectors are outside scope. No repository
fetch or author code was used. The supplied pins identify the revisions.
A matching blob ID alone does not establish membership in a commit.

## Reproduction and tests

Use Python 3.9 or later with the standard library. Run from this directory.
Both archives are included unchanged in `inputs/`. Phase 1 can be replayed
without the release. The earlier phase 1 ZIP is unnecessary.

```sh
set -eu
sha256sum -c SHA256SUMS
input=inputs/ERC-8373-MASTER-CEB9C40-CUSTODY-DELTA-INPUTS-v1.zip
release=inputs/ERC-8373-MASTER-CEB9C40-CUSTODY-DELTA-PHASE2-WITHHELD-v1.zip
python3 -I derive.py "$input" > replay.json
cmp derivation.json replay.json
python3 -I compare.py "$input" "$release" replay.json > checked.json
cmp comparison.json checked.json
python3 -I -O derive.py "$input" > optimized.json
cmp derivation.json optimized.json
python3 -I -O compare.py > optimized-comparison.json
cmp comparison.json optimized-comparison.json
python3 -I test.py
python3 -I -O test.py
```

Both modes reproduce both JSON files byte for byte. Invalid pinned inputs
give exit 2 with empty stdout. Each test run tries an appended byte, a
truncation and a bit flip on the derivation input, then the same mutations
on each of the three comparison inputs. The tests also reject an undeclared
redaction and an inconsistent release extract after archive validation.

In memory, replacing every expected object, case name, case note, binding
note, external flag, identity and the description leaves the primary
calculation unchanged. The separate succession observations do use transfer
data. Changing each of the 60 reference values individually in the scoring
function produces exactly one mismatch. Removing the conditional results
from scoring inputs does not affect the score.

Five input variations exercise the calculation after pin validation:

| Variation | Effect on primary outputs |
|---|---|
| Remove the buyer entry in 9 and 12 | Both decisions reverse, reproducing the conditional histories. |
| Exchange the two companion keys in 9 and 12 | Both decisions reverse. |
| Substitute the governing key for every present companion key | Only 12 changes. |
| Supply a valid matching companion everywhere after cutoff | 10, 11 and 12 change. |
| Delay every activation by one second | Only the resolved name in 5 changes. |

The last variation models exclusive activation at integer timestamps.
These are sensitivity checks, separate from the 12 scored cases.

[record]: https://github.com/CryptoGeekPT/independent-runs/tree/62df04d7ff7daf58b34cbc2f26ff102fa2c6bc8f/runs/2026-12-08-erc-8373-custody-derivation
[merged]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L217-L224
[earlier]: https://github.com/ethereum/ERCs/blob/d49809feab495cefec2a4f4d8b2e10f4ec459290/ERCS/erc-8373.md?plain=1#L198-L205
[conformance]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L391-L410
[formats]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L56-L66
[positions]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L314-L315
[procedure]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L339-L340
[vectors]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/assets/erc-8373/pq-key-binding-v1.custody-vectors.json?plain=1#L1-L625
[link9]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/assets/erc-8373/pq-key-binding-v1.custody-vectors.json?plain=1#L401-L410
[link12]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/assets/erc-8373/pq-key-binding-v1.custody-vectors.json?plain=1#L560-L569
[artifact8]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/assets/erc-8373/pq-key-binding-v1.custody-vectors.json?plain=1#L344-L385
[artifact9]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/assets/erc-8373/pq-key-binding-v1.custody-vectors.json?plain=1#L397-L454
[artifact12]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/assets/erc-8373/pq-key-binding-v1.custody-vectors.json?plain=1#L556-L613
