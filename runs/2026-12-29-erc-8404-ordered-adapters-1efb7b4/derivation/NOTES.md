# ERC-8404 ordered observations | Phase 1

Independent normative derivation of the first terminal check for 66 inputs.
These are predictions. No adapter output is part of this record.

## Scope and evidence

- Input archive: `ERC-8404-PR22-1EFB7B4-REVIEW-INPUTS-v1.zip`, 46039 bytes,
  SHA-256 `81c9912130a63837f418fee22ff4423052b7eb47472e1fd209edce23de23eaa3`.
  All 13 entries in the input SHA256SUMS matched before derivation.
- Package revision: `pipavlo82/recomputable-verification-receipts`
  `1efb7b40c8283ca3810de03438df1db100c8700e`, as identified in the input README.
- Procedure: `ethereum/ERCs` at `1325d22d77de61030c2a4b7fe26a7b74c286486a`.
  Text SHA-256 `a6f18d2dbbb54d6f6e66d3c4d4d28e820c35459e6b47edf8d9c0eee70322ce1f`.
- Report: `rvr.ordered.observation` version `1`, per P42 and T13.
  SHA-256 `4ab71003386571e9cdc5b1cdf2e9010f7fc63b5f6df68c4e6478643e3a5be05d`.

I had prior context about ERC-8404 ordering, original availability and
earlier combined failures. The supplied ERC also contains worked examples.
I had not seen the expected reports for this review. I used only the supplied
archive. I did not consult the repository, discussion, adapters, tests,
withheld vectors, other reviews or external sources. No comparison was made.

Citation keys in the notes and predictions refer to one-based lines:

| Key | File or rule |
| --- | --- |
| L | `erc-8404-1325d22d.md` |
| P | `package/specification.json`, especially order (13) and tieBreak (47) |
| V | `package/verification-profile.json` |
| C | `package/contracts.schema.json` |
| B | `trust/manifest.schema.json` |
| T | Source line numbers quoted in `trust/author-readme-excerpts.md` |

## Reading the procedure

L404 and L430 control every row. Stop at the first terminal check. For
each step and disposition I use the diagnostic vocabulary under
`diagnostics[step][disposition]` in `report-contract.json`. Its arrays
list allowed labels. I do not infer priorities from their order.
L438 and L445-L456 make invocation decisive for evaluationPerformed.
The entries for S01, S16-S19 and M34-M38 reach L421. There is no modeled
invocation failure or invalid candidate result. S18 and M35 reject after
invocation. None of the alternative readings changes invocation.

1. L406 checks receipt shape, acquisition and manifest admission in that
   order. T71 and L356 separate the trusted bootstrap from its package
   copy. L407 checks the canonical manifest identity before the trusted pin.
2. At L408, P13 orders the required package copy of the manifest schema,
   constraints, specification, then schema contracts in V56-V69 order.
   The optional vector member is stipulated present and matching and is
   skipped (V30-V42, L246). I use P13 as the order fixed for this exercise
   even when the specification file is removed by a case. No dependency
   needs to be interpreted during step 3 to apply this preselected order.
   L93 and L345-L354 require raw bytes. Only after these checks do usable
   IDs and statuses trigger the PRESENT payload check.
3. At L409 the installed capability is fixed by T11 and T71. For the
   installed profile, the unchanged constraints and contracts documents
   supply the two local schema roles (P14-P41, P45). Their IDs, dialects
   and local roots agree. The catalog has no discovery role. No case that
   reaches L411-L413 introduces a declaration or binding failure. The
   constraints schema fixes the profile ID. L415 checks the receipt under
   the profile, including the verification namespace.
4. L404, L325, L417 and P44-P47 distinguish absence from present empty,
   malformed or null inputs. No case imposes a delivery or raw pin
   obligation. For a supplied original, ingress precedes result validity,
   digest and projections. Either failed projection has one diagnostic.
   With no original, validation waits for a matching witness.
5. L419 and P13 put shape before exact closure. P47 gives both the same
   diagnostic. L420 computes identities without deciding equality. L421
   and L422 produce and validate the candidate. For absent originals only,
   L423-L426 compare the result digest and, on equality, both projections.
   L428 then compares claim, normalized evidence, profile and result.

## Byte calculations

From the extracted input root, with the helper available in that directory:

```sh
python3 -I bytes_only.py .
```

The helper applies the listed edits to fresh copies and prints bytes,
lengths and hashes. Its compact JSON encoding covers these inputs only.
The printed arithmetic includes some values beyond a terminal check.
It does not implement admission, schema checks, evaluation or reporting.
The predictions and case notes were written from the rules.

L87-L121, L125-L138 and L177-L181 govern the canonical identities.
The following prefixes abbreviate SHA-256 in the case notes.

| Value | Bytes | SHA-256 |
| --- | ---: | --- |
| Profile, canonical | 3659 | 5851d0dc41a18c5d6c570f79b5f95bdcfc7632883d65378a38fbac81a529fea1 |
| Profile, replaced bootstrap pin | 3659 | c2330da8cedde80ffb2854d4e6a3eef1299ab29ff76162cef57dd10617e21021 |
| Profile, U+0085 edit | 3661 | 10dc590ecc52dac753451e8aafa1bbc78b49d98daeea3c910625006bb7e304f6 |
| Profile, U+2028 edit | 3662 | bcd0566918af9e4db61eaf0cc54a01deb29502614f1501b51c2c7f9020ce1342 |
| Claim expecting alpha | 178 | f78fe1440441acfecc29e43d807e3a3d4751fab83bb9df56cfbcfa787dcc7ebf |
| Claim expecting beta | 178 | 468b027d97216471dacf76a0ed30c932d7c00d0cab9e138b3df8b78ee6dc623b |
| Subject descriptor set | 212 | 595eb30c62c3a51abf017be75389eca0d3851b8cbe04ffc5535eb216127658db |
| Unavailable aux sorted before subject | 291 | 2291f7e00908d128e8c319ac5bee15c1410df2f22d00bfa406788625f99f320c |
| Raw alpha | 5 | 8ed3f6ad685b959ead7022518e1af76cd816f8e8ec7ccdda1ed4018e8f2223f8 |
| Raw beta | 4 | f44e64e75f3948e9f73f8dfa94721c4ce8cbb4f265c4790c702b2d41cfbf2753 |
| Raw alphb | 5 | a5901974c9d7f00eafc2d17dfc3faf81008cce9a23340d2ea9db5b5c853703c6 |
| Result expecting alpha, observing alpha | 330 | d666e5fd313adff2c87c80b6789c217dd127d47d1b0902cc79107b82de9ddb46 |
| Result expecting beta, observing alpha | 332 | 671b0a2150d4cdada7682e905423dd89719b481fdcbe38e4940a5c78ecc40958 |

For every invocation, P5-P12 and P48 select SHA256_EQUALS on subject.
C161-C215 require the evaluation to carry the operation, member, expected
digest and observed digest in a result with schema rvr.canonical-result.v0.
The observed digest is always the hash of alpha. Equality gives VERIFIED
and rvr.v0.digest_match. Inequality gives REFUTED and rvr.v0.digest_mismatch.
The resulting objects coincide field for field with the supplied original
in S01 and the edited original in M29 respectively. Their canonical bytes
therefore give the two result hashes above. M29 itself stops before evaluation.

## Undecided cases

S10, M20, M21, M22, M23, M24, M25, M26, M39 and M41.
The main fields in predictions.json give the preferred reading. Each
alternative describes a different first terminal report.

### S10, M24, M25, M26: choice of diagnostic only

L415 specifically requires verification namespace membership, so I prefer
4c / GATE_REJECTED / UNKNOWN_REASON for rvr.v0.not_listed. The same value
also fails the receipt contract's enum (C28-C30, C55-C61). Reporting that
constraint gives 4c / GATE_REJECTED / PROFILE_CONSTRAINT. Both describe an
established failure at the same check. Neither the 4c list nor P13 or P47
says which label wins this overlap (L430, L458). The stage and disposition
are certain. The generic string test at L406 passes in both readings.

### M20-M23 and M41: interpretation of the bootstrap pattern

B2 names the 2020-12 dialect. B107 and B145 apply `^/.*$` to the decoded
reasonCodeProjection. I use the conventional ECMA reading of dot without
dotAll as the preferred interpretation. The supplied files do not reproduce
a definition of the line terminators for dot. The alternatives below isolate
that assumption. They do not change the order of the ERC checks. No pattern
engine was run. L119-L121 govern byte spelling, not pattern acceptance.

- M20-M23: U+0085 inside the pointer matches dot on this reading. After
  L406, the updated receipt matches 10dc590e at L407. M21 stops on the
  missing payload at L408. The other three stop at L409 because T11 and
  T71 install only 5851d0dc. If the pattern instead excludes U+0085 as a
  line break, all four stop at 1 / GATE_REJECTED / PROFILE_SCHEMA_INVALID.
- M41: U+2028 inside the pointer does not match dot on the preferred
  reading. L406 rejects the manifest. If dot includes U+2028, the literal
  UTF-8 bytes give bcd05669 against unchanged 5851d0dc, hence
  2 / GATE_REJECTED / SELECTED_PROFILE_DIGEST_MISMATCH. Both paths precede
  payload availability and the namespace check.

### M39: which check establishes the contradiction

I read P7-P12 and P48 as rules for the result and its projections.
The receipt schema checks each enum separately (C25-C30, C48-C61).
It has no explicit joint predicate. I therefore prefer 4d / GATE_REJECTED /
ORIGINAL_PROJECTION_MISMATCH under L398-L400 and L417. The supplied
original is valid and its reason agrees, but its outcome is VERIFIED.
If the outcome-to-reason mapping in P8-P10 is also a receipt-only
constraint, REFUTED cannot accompany digest_match even without the
original. L415 then gives 4c / GATE_REJECTED / PROFILE_CONSTRAINT.
The profile does not expressly assign that pair check to the receipt.

## Case notes

The table shows the preferred step and reason. Each row inherits L404,
L430 and L445-L456. The JSON file gives the full disposition and invocation
flag. Each alternative retains the same invocation flag.

### S01-S24

| Case | Step | Diagnostic | First decisive check | Basis |
| --- | --- | --- | --- | --- |
| S01 | 10 | `IDENTICAL` | The supplied original passes 4d. Matching alpha yields VERIFIED and digest_match. All four identities agree. | L417, L419-L422, L428, P5-P12, P48 |
| S02 | 1 | `RECEIPT_SHAPE` | PASSED is outside the three permitted outcomes. The generic receipt check stops here. | L46-L52, L81, L406 |
| S03 | 1 | `MANIFEST_UNAVAILABLE` | The package lacks verification-profile.json. The trusted schema cannot supply the missing manifest. | L356, L406 |
| S04 | 1 | `PROFILE_SCHEMA_INVALID` | The manifest is available, but a lone opening brace fails strict parsing. This is the contract's manifest rejection at step 1. | L91, L406 |
| S05 | 2 | `SELECTED_PROFILE_DIGEST_MISMATCH` | The 64 zeros pass syntax. They differ from the canonical profile identity 5851d0dc. | L81, L131-L138, L406-L407 |
| S06 | 2 | `BOOTSTRAP_PIN_MISMATCH` | The updated receipt matches c2330da8. The next comparison fails because the all-ones pin differs from trusted 148afeb4. | L131-L132, L356, L407, V5-V9 |
| S07 | 3 | `DEPENDENCY_UNAVAILABLE` | The required specification.json cannot be resolved. | L246, L345-L354, L408, V24-V29, P13 |
| S08 | 3 | `DEPENDENCY_DIGEST_MISMATCH` | The appended space changes the required raw catalog hash. Integrity-only status exempts the catalog from schema ingress only. | L345-L354, L362, L408, V63-V68, P41 |
| S09 | 3 | `PRESENT_PAYLOAD_UNAVAILABLE` | The usable PRESENT subject has no payload entry. Availability stops the procedure before exact closure. | L163, L408, P44 |
| S10 | 4c | `UNKNOWN_REASON` | The string rvr.v0.not_listed passes step 1 but fails namespace membership and the receipt enum. I prefer the specific diagnostic. | L81, L308, L406, L415, L430, V89-V94, C28-C30, C55-C61, P47 |
| S11 | 4d | `ORIGINAL_INGRESS_INVALID` | The supplied opening brace is incomplete JSON. Ingress precedes validation of shape or digest. | L91, L404, L417, P13 |
| S12 | 4d | `ORIGINAL_RESULT_INVALID` | Parsing succeeds. The original omits required evaluation, so shape fails before its changed digest matters. | L417, C192-C200, P13, P48 |
| S13 | 4d | `ORIGINAL_RESULT_DIGEST_MISMATCH` | The valid supplied result hashes to d666e5fd, different from the all-ones commitment. Projections come later. | L134-L138, L417, P13, P47 |
| S14 | 4d | `ORIGINAL_PROJECTION_MISMATCH` | The digest matches. REFUTED and digest_mismatch both contradict the supplied result. Either projection gives the same reason. | L398-L400, L417, L430, P47 |
| S15 | 5 | `CLOSURE_INVALID` | Subject is present. The descriptor declares six bytes for a five-byte payload, which fails exact closure. | L163, L408, L419, P13, P47 |
| S16 | 10 | `IDENTICAL` | With no original, the alpha result supplies a matching witness. Both projections and all four identities agree. | L325, L417, L421-L423, L426, L428, P5-P12, P46 |
| S17 | 9 | `RESULT_DIGEST_DIVERGED_ORIGINAL_UNVALIDATED` | No original. Expecting beta but observing alpha gives REFUTED and 671b0a21, different from d666e5fd. No witness exists to check projections. | L417, L421-L425, P5-P12, P46 |
| S18 | 9 | `ORIGINAL_PROJECTION_MISMATCH` | No original. The result digest matches, but the reconstructed VERIFIED and digest_match disagree with both receipt fields. The shared reason applies after invocation. | L417, L421-L423, L426, L430, P46, P47 |
| S19 | 10 | `IDENTITY_DIVERGED` | The supplied original passes. Step 6 computes the claim hash without stopping. At step 10 f78fe144 differs from the all-ones receipt value. | L417, L420-L423, L428, P5-P12 |
| S20 | 4d | `ORIGINAL_INGRESS_INVALID` | Zero supplied bytes count as present and contain no JSON value. Reconstruction cannot replace them. | L91, L404, L417, P44 |
| S21 | 4d | `ORIGINAL_RESULT_INVALID` | The supplied JSON null parses as a value but fails the result object requirement. | L89, L404, L417, C192-C200, P13 |
| S22 | 5 | `CLOSURE_INVALID` | Step 3 asks for PRESENT payloads only. At closure the beta payload is forbidden for UNAVAILABLE aux. | L175, L408, L419, P13, P47 |
| S23 | 3 | `DEPENDENCY_UNAVAILABLE` | Independent bootstrap succeeds. The separately required package copy of manifest.schema.json is missing. | L356, L406-L408, V5-V9, T71 |
| S24 | 3 | `DEPENDENCY_DIGEST_MISMATCH` | The trusted schema is intact. Appending a space changes the raw identity of its required package copy. | L93, L356, L408, V5-V9, T71 |

### M01-M19

| Case | Step | Diagnostic | First decisive check | Basis |
| --- | --- | --- | --- | --- |
| M01 | 1 | `RECEIPT_SHAPE` | PASSED fails the receipt enumeration before step 2 can compare the zero profile digest. | L46-L52, L81, L406-L407, L430 |
| M02 | 1 | `RECEIPT_SHAPE` | The extra note violates the exact member set. Within step 1 receipt validation precedes acquisition of the missing manifest. | L70-L81, L406, L430 |
| M03 | 1 | `MANIFEST_UNAVAILABLE` | The absent manifest blocks acquisition before the well-formed zero digest can be compared. | L406-L407, L430 |
| M04 | 1 | `PROFILE_SCHEMA_INVALID` | The lone brace fails manifest ingress before the missing specification dependency is sought. | L91, L406, L408, L430 |
| M05 | 1 | `RECEIPT_SHAPE` | A null reason fails the generic string check before namespace membership or malformed original ingress. | L81, L406, L415, L417, L430 |
| M06 | 2 | `SELECTED_PROFILE_DIGEST_MISMATCH` | The zero profile digest differs from 5851d0dc before resolution of the missing constraints file. | L131-L132, L407-L408, L430 |
| M07 | 2 | `SELECTED_PROFILE_DIGEST_MISMATCH` | The zero profile digest differs from 5851d0dc before the missing subject payload is checked. | L131-L132, L407-L408, L430 |
| M08 | 2 | `BOOTSTRAP_PIN_MISMATCH` | The receipt matches c2330da8. The altered bootstrap pin fails the second check before the contracts file is hashed. | L356, L407-L408, L430, V5-V9 |
| M09 | 2 | `SELECTED_PROFILE_DIGEST_MISMATCH` | The modified profile hashes to c2330da8 against the old 5851d0dc. L407 explicitly places this comparison before the wrong bootstrap pin. | L131-L132, L356, L407, L430 |
| M10 | 3 | `DEPENDENCY_UNAVAILABLE` | The missing specification blocks the dependency pass. Step 3 reaches the missing payload only after dependencies succeed. | L408, L430, V24-V29, P13 |
| M11 | 3 | `DEPENDENCY_DIGEST_MISMATCH` | The required catalog fails its raw pin before step 4c can reject the unknown receipt reason. | L362, L408, L415, L430, V63-V68 |
| M12 | 3 | `DEPENDENCY_DIGEST_MISMATCH` | Constraints precede schema contracts in the profile order. Their extra space breaks the pin before the missing contracts file. | L345-L354, L408, L430, P13, V11-V16, V56-V62 |
| M13 | 3 | `DEPENDENCY_UNAVAILABLE` | The specification is missing. Its slot precedes the changed catalog in the schema contracts group. | L362, L408, L430, P13, V24-V29, V56-V69 |
| M14 | 3 | `DEPENDENCY_UNAVAILABLE` | The missing package manifest schema is the first required dependency. It precedes the altered constraints file. | L356, L408, L430, P13, V4-V17 |
| M15 | 3 | `PRESENT_PAYLOAD_UNAVAILABLE` | The reason is a string. The missing PRESENT payload stops step 3 before namespace validation. | L406, L408, L415, L430 |
| M16 | 3 | `PRESENT_PAYLOAD_UNAVAILABLE` | Subject is locatable but its payload is absent. This blocks step 3 before original ingress. | L408, L417, L430 |
| M17 | 4d | `ORIGINAL_INGRESS_INVALID` | MAYBE defers the entire sequence, including the missing subject. The lone brace fails original ingress before deferred closure. | L91, L408, L417, L419, L430 |
| M18 | 3 | `PRESENT_PAYLOAD_UNAVAILABLE` | Both IDs and statuses work. Missing digest on aux does not trigger deferral. Its payload cannot supply the absent subject. | L408, L419, L430 |
| M19 | 5 | `CLOSURE_INVALID` | The empty ID defers all payload checks. The original passes. At step 5 the bad locator fails shape before exact closure for missing payloads. | L408, L417, L419, P13, P47 |

### M20-M42

| Case | Step | Diagnostic | First decisive check | Basis |
| --- | --- | --- | --- | --- |
| M20 | 4 | `PROFILE_UNSUPPORTED` | On the preferred U+0085 reading the receipt matches 10dc590e. This profile is uninstalled, so step 4 precedes the unknown reason. | L119, L323, L406-L409, L415, B2, B107, B145, T11, T71 |
| M21 | 3 | `PRESENT_PAYLOAD_UNAVAILABLE` | On the preferred U+0085 reading both pins pass. The missing subject blocks step 3 before capability for the modified profile. | L119, L406-L409, L430, B2, B107, B145, T71 |
| M22 | 4 | `PROFILE_UNSUPPORTED` | The updated U+0085 identity passes the preferred bootstrap reading. Missing profile capability stops before malformed original ingress. | L119, L323, L406-L409, L417, B2, B107, B145, T11, T71 |
| M23 | 4 | `PROFILE_UNSUPPORTED` | The U+0085 edit passes the preferred reading. Subject exists, so the unsupported profile stops step 4 before the six-byte declaration is checked. | L119, L323, L406-L409, L419, B2, B107, B145, T11, T71 |
| M24 | 4c | `UNKNOWN_REASON` | The unlisted string fails the verification namespace and enum at 4c before the malformed original at 4d. | L308, L406, L415, L417, L430, V89-V94, C55-C61, P47 |
| M25 | 4c | `UNKNOWN_REASON` | Subject is present. The unlisted string fails namespace and enum before step 5 checks the payload length. | L308, L408, L415, L419, L430, V89-V94, C55-C61, P47 |
| M26 | 4c | `UNKNOWN_REASON` | The reason fails namespace and enum without needing original bytes. Permitted reconstruction cannot bypass 4c. | L308, L415, L417, L430, V89-V94, C55-C61, P46, P47 |
| M27 | 4d | `ORIGINAL_INGRESS_INVALID` | The payload exists. Malformed original bytes fail ingress before step 5 checks the wrong length. | L91, L408, L417, L419, L430 |
| M28 | 4d | `ORIGINAL_RESULT_INVALID` | Missing evaluation fails original shape before comparison with the all-ones result digest. | L417, L430, C192-C200, P13, P47 |
| M29 | 4d | `ORIGINAL_RESULT_DIGEST_MISMATCH` | The REFUTED original is internally consistent. Its 671b0a21 differs from d666e5fd before either conflicting projection is checked. | L134-L138, L398, L417, L430, C161-C215, P13, P47, P48 |
| M30 | 4d | `ORIGINAL_PROJECTION_MISMATCH` | The original digest matches. Both receipt projections fail with the shared reason before step 5 tests byte length. | L398-L400, L417, L419, L430, P47 |
| M31 | 5 | `CLOSURE_INVALID` | Six declared bytes versus five actual bytes fail closure before claim recomputation or the final identity comparison. | L163, L419-L420, L428, L430, P47 |
| M32 | 5 | `CLOSURE_INVALID` | One entry satisfies availability for both subject locators. Duplicate IDs fail closure before any witness comparison with the wrong result digest. | L408, L417, L419, L423-L425, P13, P46, P47 |
| M33 | 5 | `CLOSURE_INVALID` | The five bytes alphb are available but hash to a5901974 instead of 8ed3f6ad. This prevents evaluation of the beta claim and reconstruction. | L163, L408, L417, L419-L421, P13, P46, P47 |
| M34 | 9 | `RESULT_DIGEST_DIVERGED_ORIGINAL_UNVALIDATED` | No original. The beta claim yields 671b0a21 against d666e5fd. Agreement with the candidate projections does not create a witness or reach step 10. | L417, L421-L426, L428, P5-P12, P46 |
| M35 | 9 | `ORIGINAL_PROJECTION_MISMATCH` | No original. The alpha witness matches the result digest but fails both projections. This rejection precedes the different claim identity. | L417, L420-L423, L426, L428, L430, P46, P47 |
| M36 | 10 | `IDENTITY_DIVERGED` | No original. Payload-free UNAVAILABLE aux changes the normalized evidence but leaves subject and the matching witness intact. Claim and evidence identities differ. | L175-L181, L417, L419-L423, L426, L428, P5-P12, P43, P46 |
| M37 | 10 | `IDENTITY_DIVERGED` | The supplied original passes. Unavailable aux needs no payload and leaves the subject result unchanged. Both claim and evidence differ at step 10. | L175-L181, L417, L419-L423, L428, P5-P12, P43 |
| M38 | 10 | `IDENTITY_DIVERGED` | The supplied alpha original matches the receipt. Expecting beta changes the claim and result. Step 9 applies only to absent originals, so step 10 decides. | L417, L420-L423, L428, P5-P12, P48 |
| M39 | 4d | `ORIGINAL_PROJECTION_MISMATCH` | REFUTED and digest_match each pass their own enum. On the preferred reading the supplied result passes its digest and only the outcome projection fails. | L398-L400, L415, L417, L430, C25-C30, C48-C61, P7-P12, P47, P48 |
| M40 | 4d | `ORIGINAL_RESULT_INVALID` | Present null passes JSON ingress but fails the result object type before the all-ones digest can matter. | L89, L404, L417, C192-C200, P13, P47 |
| M41 | 1 | `PROFILE_SCHEMA_INVALID` | The preferred dot reading excludes U+2028 inside the pointer. The bootstrap pattern fails before profile comparison, missing payload or unknown reason. | L91, L119-L121, L406-L408, L415, L430, B2, B107, B145 |
| M42 | 2 | `SELECTED_PROFILE_DIGEST_MISMATCH` | The zero receipt digest differs from c2330da8. The first comparison ends step 2 before the conflicting bootstrap pin. | L131-L132, L356, L407, L430 |
