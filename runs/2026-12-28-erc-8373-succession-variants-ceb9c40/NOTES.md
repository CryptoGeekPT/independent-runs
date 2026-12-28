# ERC-8373 | Three variants of ordinary successor admission

Independent normative derivation, phase 1. The source is the supplied
`erc-8373-ceb9c40e.md` at ethereum/ERCs commit
`ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff`. Line numbers below are in
that file unless labeled otherwise. This is a decision about admitting
one binding. There is no artifact decision.

## Inputs and exposure

The input ZIP is 34,431 bytes. Its SHA-256 is
`b730286918f79cf1fc60709c88fe9b6e7d4a5c331582a23b42cf1e1e40faa804`.
The size, digest and all four entries of its SHA256SUMS were verified
before reading the instructions. The package supplies the text, a
fixture description, instructions and a reduced `succession_cases[0]`.
The full vector file is absent. Its digest in the input README is a
source identifier only.

Prior work included the ERC-8373 text, custody and terminal-transfer
examples, and earlier revisions of the successor-paths file in the
terminal-resolution work at faf01463, 3308489 and d7dc61d. That work
included expected outcomes and reference comparisons. The earlier
custody work also exposed the seller and buyer scenarios, the same-block
sale, and the difference between binding times and transfer positions.
The merged text at ceb9c40e and the custody answers were already familiar.
I cannot claim first exposure to this family of examples or exclude
prior exposure to an earlier form of this base case.

For this derivation I used only the supplied package. I did not consult
the repository, the discussion, the other cases, the omitted fields or
any checker. The supplied description itself summarizes the route. I saw
the commitment in the input README, without its salt or the author's
answers. I made no comparison with anyone else's results.

## What the text decides

L409 identifies the successor-paths file as the conformance file for
this facet. I read the reduced case as a model of inputs to admission
(L436). L241 makes the first failure decisive. Each failure gives
`refuse` with that check's evidence. L310 orders the succession conditions
within (8)(b). Under the common premises below the text decides each
variant. The reduced data alone do not prove every common premise.

| Case | Decision | Evidence | Decisive check | Named reason |
|---|---|---|---|---|
| A | admit | verified | Ordinary path succeeds, L273 | None |
| B | refuse | refuted | (8)(b), succession (iii), L314 | None |
| C | refuse | unverifiable | (8)(b), succession (iv), L315 | `transfer_history_unverifiable` |

Case labels A, B and C are serialized as `a`, `b` and `c` in both
outputs to keep all three answer fields lowercase. Each line ends in LF.
An empty `reason` string means the text names no reason. Step `8`
denotes ordinary success. A suffix such as `8(b)(iii)` identifies a
condition incorporated by (8)(b). All three trials start from the same
base state. No decision is carried forward to the next trial.

## Shared path

1. **Anchor, L239, L243 and L307.** The conformance default makes anchors
   final. I take the modeled anchor as verified and the classical sender
   requirement as satisfied (L89, L317). Finality alone does not establish
   that proof. Only now use the binding time of 3000.
2. **Terminal history and holds, L215, L235 and L244.** The identity has a
   registry. I take the summary as an established terminal state through
   3000, with no pending authority check, unknown subtype or held rotation.
   This assumes an authenticated finalized checkpoint strictly later in
   time and a complete read of terminal records. The separate flag
   `transfers_complete` describes transfers. A missing transfer read
   does not itself imply a missing terminal read (L291, L315).
3. **Linear successor, L245.** One identity is in view. The predecessor
   label matches the tip identifier, `seller-genesis`. The two binding
   times are strictly ordered, 1000 < 3000. No transfer timestamp enters
   this comparison.
4. **Statement, L246.** Assume the underlying statement passes its form
   checks (L47-L66, L72-L81). The fixture uses a symbolic predecessor.
   The transfer reference has exactly the four non-negative integer
   members required by L66.
5. **Possession, L247.** The binding supplies `possession = verified`
   for the buyer's own PQ key. No signature was checked here.
6. **Terminal records, L248-L251.** No terminal owner or unlifted incident
   applies. Under the state premise in step 2 there is no intervening
   subtype failure. Continue at (8), skipping recovery.
7. **Ordinary route, L268-L271.** The recovery record is null, so (8)(a)
   passes. The transfer reference selects succession at (8)(b). It
   replaces predecessor continuity (L317). A null continuity signature
   therefore causes no failure. The rotation test (8)(c) does not apply.
   A failed succession cannot be reclassified as a rotation (L227, L310).
8. **Succession (i) and (ii), L312-L313.** In each trial the reference
   and the second transfer coincide at (1, 3000, 1, 1). Its evidence
   is verified. Its recipient equals the buyer's classical address.
   This establishes a transfer to the buyer. Condition (iii) separately
   asks whether it was early enough.

## Where the paths separate

All positions are on registry chain 1. L301 orders the remaining fields
by block number, then transaction index, then log index. The tip is at
(1000, 0, 0), the seller-to-escrow transfer at (2000, 0, 0), and the
inbound sale at (3000, 1, 1). The input README L43-L56 changes positions
and a completeness flag only. Each buyer anchor is in block 3000.
Transaction index decides every within-block comparison here. No trial
isolates the log-index tie-break.

### A

1. At (iii), (1000, 0, 0) < (3000, 1, 1) < (3000, 2, 2). The sale
   falls strictly inside the required interval (L314).
2. At (iv), the read is complete. The escrow transfer preceded the sale.
   No transfer away from the buyer intervenes before its anchor (L315).
3. The last applicable test in (8)(b) passes. With (8)(c) inapplicable,
   L273 gives `admit,verified`. The buyer becomes the tip (L317).
   The text decides A on the stated premises.

### B

1. At (iii), the transfer follows the tip but (3000, 1, 1) follows
   the buyer anchor (3000, 0, 0). The strict upper bound fails (L314).
2. The positions are comparable and verified. They demonstrate the
   opposite order. L314 supplies `refuted`, and L241 gives `refuse`.
   Stop before (iv), regardless of the complete read. No named reason
   attaches to this failure. The text decides B on the stated premises.

### C

1. At (iii), the same strict inequalities as in A hold (L314).
2. At (iv), the transfer read is explicitly incomplete. Stop before
   testing for a transfer away. A verified inbound transfer does not
   prove that no intervening transfer was omitted (L291, L315).
3. L315 gives `unverifiable` and `transfer_history_unverifiable`. L241
   gives `refuse`. The text decides C on the stated premises. The reason
   is specific to the transfer read, even though step 2 passed.

Both refusals leave the tip unchanged (L281). Neither is a held rotation.

## Readings and limits

- **Position versus time.** L301 contains a restrictive sentence about
  positions deciding only terminal authority. I read that sentence in
  the context of terminal authority. Applying it globally would contradict
  the express position tests in L310-L315. That global reading leaves
  (iii) without a consistent test for any of the three variants. It
  supplies no replacement verdict. Using a strict timestamp test in its
  place would give `refuse,refuted` for all three at (iii), since both
  events are in block 3000. L314 supplies no such timestamp test.
- **Endpoints.** The description says "at or before" the new binding.
  L314 says "before". I use strict order. All positions are distinct,
  so either endpoint convention gives the same three results. Reading
  "between the two" in L315 as tip to binding or sale to binding also
  leaves the results unchanged. A has no transfer away from the buyer
  in either interval, B stops earlier and C supplies no complete read.
- **Scope of the completeness flag.** I apply it only to L315. If a
  false flag were taken to deny terminal completeness too, A and B
  would be unchanged and C would still be `refuse,unverifiable`, but
  at (2)(a) with `terminal_history_unverifiable` (L244). Nothing in the
  transfer flag asserts that second failure.
- **Evidence instead of modeled state.** With only these summaries as
  the entire proof package, none of A, B or C can establish the successor
  anchor. All three would give `refuse,unverifiable` at (1) for missing
  proof (L239, L243, L426), without a named finality failure. Granting
  the anchor alone still leaves the terminal checkpoint and exhaustive
  read unproved. All three would then give `refuse,unverifiable` at
  (2)(a), reason `terminal_history_unverifiable` (L215, L244).
- **Statement representation.** The fixture's `predecessor` is an alias
  for a relationship. If the binding summary were literally the submitted
  statement, it would not name the tip in `predecessor_content_address`
  (L65, L219, L245, L310). Given steps 1 and 2, all three would be
  `refuse,refuted` at step 3. Even granting that link, the literal JSON
  has a null continuity field, which fails the shape check at step 4
  (L77, L81, L246). The statement also lacks the required schema and
  algorithm (L47-L54). These readings change the input assumptions.
  Only the modeled results above are predictions.

## Reproduction

Use Python 3.9 or later and the standard library. Run from the directory
containing these five files, with the supplied ZIP alongside them.

```sh
set -eu
input=ERC-8373-PR2338-SUCCESSION-VARIANTS-INPUTS-v1.zip
sha256sum -c SHA256SUMS
python3 -I derive.py "$input" replay
python3 -I -O derive.py "$input" optimized
cmp answers.txt replay/answers.txt
cmp derivation.json replay/derivation.json
cmp answers.txt optimized/answers.txt
cmp derivation.json optimized/derivation.json
```

The first argument can instead be the extracted `base-case.json` or
its directory. This shorter route checks the base digest only. The ZIP
route verifies the entire package before reading the base. The script
constructs each trial independently and implements only the modeled
ordinary path. The default output directory is the current directory.
Existing different output bytes are never overwritten.
