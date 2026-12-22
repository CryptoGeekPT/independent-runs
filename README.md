# Independent runs

Independent readings of test vectors and reference material published
with IETF drafts and related specifications, by Tiago Pinto.

Each run pins its target (repository, commit, file, size, SHA-256),
uses a reader written separately from the target, and says what was
checked and what was not. Nothing from the target is executed unless a
run says so.

| Date | Run | Target | Result |
|---|---|---|---|
| 2026-12-04 | [common-layer cti vector](runs/2026-12-04-common-layer-cti-vector/) | titan-capital-forensics/scitt-common-layer-interop @ b39f802 | 16 of 16 checks pass |
| 2026-12-05 | [ERC-8373 recovery vectors](runs/2026-12-05-erc-8373-recovery-vectors/) | ethereum/ERCs @ b9ec119 | 3 of 3 observations reproduced; [reported](https://ethereum-magicians.org/t/29225/44) |
| 2026-12-05 | [ERC-8373 revocation boundaries](runs/2026-12-05-erc-8373-revocation-boundaries/) | ethereum/ERCs @ b9ec119 | 75 cases: 24 R>B, 0 R=B, 0 R<B; [reported](https://ethereum-magicians.org/t/29225/45) |
| 2026-12-06 | [joint set anchor at 977578](runs/2026-12-06-joint-set-anchor-977578/) | sebbi.pro/scitt-vectors/set, anchor-proofs.json 0f5711aa...19ee | 39 of 39 checks pass, header from own node |
| 2026-12-06 | [ERC-8373 v1 cutoff derivation](runs/2026-12-06-erc-8373-v1-cutoff-derivation/) | ethereum/ERCs @ b9ec119 / cdffe6a | 12 added cases: 6 matches, 3 same decision with changed reason/evidence, 3 changed decisions under literal L151; [PR #2317](https://github.com/ethereum/ERCs/pull/2317) |
| 2026-12-07 | [ERC-8373 genesis after cutoff derivation](runs/2026-12-07-erc-8373-genesis-after-cutoff-derivation/) | ethereum/ERCs @ 82c4965; babyblueviper1/invinoveritas @ eb00621 | Four unfrozen D3 candidates, both v1 and v2: 8/8 decision/rule matches; denying late-genesis authority changes case 4 |
| 2026-12-07 | [ERC-8373 genesis boundary derivation (revision 2)](runs/2026-12-07-erc-8373-genesis-boundary-derivation/) | ethereum/ERCs @ 82c4965; babyblueviper1/invinoveritas @ a41525c | 14 unfrozen D3 candidates, v1/v2: 28/28 profile/case matches (116/116 fields); case 8 distinguishes A >= C from A > C |
| 2026-12-07 | [ERC-8373 cutoff evidence derivation (#2330)](runs/2026-12-07-erc-8373-cutoff-evidence-derivation/) | ethereum/ERCs @ 7118dea / 82c4965 | 134/134 decision/evidence pairs; 30 in scope, 42 rejected outside scope; wording scope closed |
| 2026-12-08 | [ERC-8373 custody derivation (#2338)](runs/2026-12-08-erc-8373-custody-derivation/) | ethereum/ERCs @ d49809f / 26d98cf; ERC-8547 draft @ 2b2afea | 12/12 v1 cases, 60/60 fields; 12/12 informative authority; identity and cross-PR reconciliation open |
| 2026-12-08 | [ERC-8373 terminal transfers (#2339)](runs/2026-12-08-erc-8373-terminal-transfer-derivation/) | ethereum/ERCs @ b135281f / 26d98cf; #2338 @ d49809f | 13/13 modeled pairs; succession, signer, finality and hold scope open |
| 2026-12-09 | [common-layer Section 6 exclusive-carriage follow-up](runs/2026-12-09-common-layer-exclusive-followup/) | titan-capital-forensics/scitt-common-layer-interop @ 883263d, carrier_placement_exclusive_followup.json 8ab90aa7...65ef | 97 of 97 checks pass, six signatures verify; two observations, on one result name and on a rule the profile block does not state; one check wrong, see the corrected run |
| 2026-12-09 | [common-layer Section 6 exclusive-carriage follow-up, revised file](runs/2026-12-09-common-layer-exclusive-followup-revised/) | titan-capital-forensics/scitt-common-layer-interop @ 4f47d29, carrier_placement_exclusive_followup.json b2fc0e69...8716 | 104 of 104 checks pass; three changes since 883263d and no others, six statements byte-identical; both earlier observations answered; one check wrong, see the corrected run |
| 2026-12-09 | [DFR correction vector against the live register](runs/2026-12-09-dfr-correction-vector/) | data-fidelity-register/spec @ 389024d, correction-vectors.json b75181ec...528f; releases 74FFA2 and A747A5 as served on 9 December | 35 of 35 checks pass: both roots over 642 seals, four memberships, 91 resealed entries; signatures and Rekor anchors not checked |
| 2026-12-09 | [common-layer Section 6 exclusive-carriage follow-up, corrected](runs/2026-12-09-common-layer-exclusive-followup-corrected/) | titan-capital-forensics/scitt-common-layer-interop @ 4f47d29, carrier_placement_exclusive_followup.json b2fc0e69...8716 | 104 of 104 checks pass; corrects the two runs above, which reported the outer encoding of the non-canonical case as deterministic (its tag 18 is written d8 12) |
| 2026-12-09 | [ERC-8373 terminal resolution (#2361)](runs/2026-12-09-erc-8373-terminal-resolution-derivation/) | ethereum/ERCs @ 9430a5b2 / b135281f | 41/41 resolution; 13/13 transfer; conditional signer and open text findings |
| 2026-12-11 | [Receipt Gate evidence pack verification](runs/2026-12-11-receipt-gate-evidence-verification/) | verticecriativo/receipt-gate-evidence release 2026-12-10 @ 571a90fd, receipt-gate-evidence-pack-2026-12-10.zip 8937c1bd...7e142 | 30476/30476 signatures; 25148/25148 inclusion proofs; 1107 anchors linked to the chain and confirmed on the operator's own node; fingerprint matches separate-channel confirmation; attestations and policies not recomputed |
| 2026-12-12 | [ERC-8373 terminal resolution and successor paths](runs/2026-12-12-erc-8373-terminal-resolution-faf0146/) | ethereum/ERCs#2361 @ faf01463e31d5b9174f61fb0e491384856d90e91 (base 26d98cf6) | 149/149 cases, 280/280 fields, 17 discriminating counterfactuals; held-rotation admission gap, Abstract and Rationale still say only revocation ends authority, same-key recovery fixtures not admissible; scoped review, not approval |
| 2026-12-13 | [TMIF anchor vectors at 980018](runs/2026-12-13-tmif-anchor-vectors-980018/) | sebbi.pro anchor vectors v1.1 (SCITT list, 13 December 2026), anchor-vectors-v1.1.json b3a512cf...be54 | 61 of 61 checks pass, header from own node; AV-4 delay is +1435 s to the header time and -730 s to the median time past |
| 2026-12-16 | [ERC-8373 terminal resolution and successor paths](runs/2026-12-16-erc-8373-terminal-resolution-3308489/) | ethereum/ERCs#2361 @ 3308489354dfdb6ba305ca12db3ff5aad1d2549d (base 26d98cf6) | 166/166 cases, 315/315 fields, 20 discriminating counterfactuals; A6, A3, A1, A2, A4 and A7 addressed; A5 open design question; scoped review, not approval |
| 2026-12-16 | [ERC-8373 as-of annotation errata](runs/2026-12-16-erc-8373-asof-annotation-errata-376b992/) | ethereum/ERCs#2337 @ 376b992551f8cf7f03a2d9099e2c61fc41573fb4 (base b336f7b5) | 18 annotation values and description only; 30/30 v1 annotations, 24/24 literal alternatives, 9 exact frozen input twins; annotations not read by the author consumers; scoped review, not approval |
| 2026-12-17 | [ERC-8373 terminal resolution delta](runs/2026-12-17-erc-8373-terminal-resolution-d7dc61d-delta/) | ethereum/ERCs #2361, 3308489 to d7dc61d, merged as 6c3989e | Independent normative derivation of H and T. 166 previous rows unchanged, 168/168 cases, 320/320 fields. Four counterfactuals distinguish anchor time from block number and position. |
| 2026-12-18 | [ERC-8281 observation commitment vectors](runs/2026-12-18-erc-8281-ocp-derivation-0986f3a/) | ethereum/ERCs @ 0986f3adf0f888f07df8d5be05e8a44c5bc38558, ERC-8281 text and test-vectors.json | Independent normative derivation. The text decides 32 of 33 cases, all in agreement. Vector 31 depends on the receipt fixture model: 33/33 indexed by tx_hash, 32/33 as a direct endpoint response |
| 2026-12-18 | [ERC-8404 combined failures](runs/2026-12-18-erc-8404-combined-failures-a479a7b/) | ethereum/ERCs#2397 @ a479a7b01dc640bc09c4b74d0cca7acd4ec6984c, ERC-8404 text | Independent normative derivation, frozen before the ten example reports were released. 10/10 dispositions and evaluation flags, 10/10 deciding checks after name mapping. C7 depends on whether the original result was supplied. The L479 control pair leaves the restored route open. |
| 2026-12-19 | [ERC-8281 receipt hash check, delta](runs/2026-12-19-erc-8281-pr2402-delta-3e39794/) | ethereum/ERCs#2402 @ 3e3979472064f2135593fea18b2e458fe08d0a4a (base 0986f3a) | Independent normative derivation of 34 vectors. 34/34 verdicts under three fixture readings; step 1 now decides vector 31. Rejection reasons for 31 and 34 depend on the fixture provider reading, which the text does not define: 26/27, 26/27 and 27/27. |
| 2026-12-20 | [ERC-8404 merged text, delta](runs/2026-12-20-erc-8404-merged-delta-1325d22/) | ethereum/ERCs @ 1325d22d77de61030c2a4b7fe26a7b74c286486a, merge of ethereum/ERCs#2397, ERC-8404 text | Independent normative derivation, frozen before the new example cells were released. 18/18 new decisions agree on the comparable fields, including two diagnostics after name mapping. All ten earlier cases keep their decisions. V5 has a conditional reading, recorded separately |
| 2026-12-21 | [as of T for one sebbi.pro entry](runs/2026-12-21-as-of-t-sebbi-entry-0e84311f/) | sebbi.pro point-in-time exercise (SCITT list, 20 December 2026), entry 0e84311f...3665, answers 5920379a...64a7 | 32 of 32 checks pass, headers from own node; one observation wrong (the link from the entry to the anchor is public in the service's anchored receipt), see the corrected run |
| 2026-12-21 | [as of T for one sebbi.pro entry, corrected](runs/2026-12-21-as-of-t-sebbi-entry-0e84311f-corrected/) | same entry; sebbi.pro anchored receipt 659fcec4...a57f (stafordtituss/amep @ 0902312), receipt as served 21 December 59df26cd...e165 | 42 of 42 checks pass, headers from own node: statement hashes to the entry_id, both receipts reach the same leaf, the registration block recomputes and reaches block 979731; corrects the run above |
| 2026-12-22 | [depth of block 979731, own node](runs/2026-12-22-block-979731-depth/) | Bitcoin block 979731, the anchor block of the as-of-T run of 21 December | 1486 confirmations at tip 981216 (19:54 UTC) and 1488 at tip 981218 (20:02 UTC), read from own node; header bytes equal to the 21 December run |

Each run folder has a `SHA256SUMS` file for its contents.

## Contributions

Vectors and text written for other repositories and checked there by their
maintainers. These are not independent runs: the reading belongs to
the maintainer.

| Date | Contribution | Where | Checked by |
|---|---|---|---|
| 2026-12-05 | cti_collision triad (s1, s2, s3) for Open Issue 9 of draft-mih-scitt-common-layer-00 | [titan-capital-forensics/scitt-common-layer-interop#2](https://github.com/titan-capital-forensics/scitt-common-layer-interop/pull/2), merged as b139a34 | maintainer's Python and Rust verifiers at d547db9 |
| 2026-12-07 | Signed carrier-placement pair for Section 6 of draft-mih-scitt-common-layer-00 (two COSE_Sign1 statements for two cases of a list fixture) | [titan-capital-forensics/scitt-common-layer-interop#3](https://github.com/titan-capital-forensics/scitt-common-layer-interop/pull/3), merged as eaadc40 | maintainer's Python and Rust verifiers at 4d938cc |
| 2026-12-07 | Signed carrier-placement vectors for the remaining six cases of the same fixture (six COSE_Sign1 statements, one of them a COSE Hash Envelope) | [titan-capital-forensics/scitt-common-layer-interop#4](https://github.com/titan-capital-forensics/scitt-common-layer-interop/pull/4), merged as 8c57902 | maintainer's Python and Rust verifiers at 2f48127 |
| 2026-12-21 | Implementation status of sebbi.pro in draft-ietf-scitt-receipts-mmr-profile: its receipts now use the leaf values of the current text (from the corrected as-of-T run of 21 December) | [ietf-wg-scitt/draft-ietf-scitt-receipts-mmr-profile#91](https://github.com/ietf-wg-scitt/draft-ietf-scitt-receipts-mmr-profile/pull/91), open | not yet reviewed |

License: MIT, see `LICENSE`.

https://donttrustverify.pt
