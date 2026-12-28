# ERC-8404 pointer fields, phase 1

Independent derivation for pipavlo82/recomputable-verification-receipts#22
at `1efb7b40c8283ca3810de03438df1db100c8700e`. The procedure is
ethereum/ERCs at `1325d22d77de61030c2a4b7fe26a7b74c286486a`.
All line references are to the supplied files. ERC denotes
`erc-8404-1325d22d.md`. The bootstrap schema is `trust/manifest.schema.json`.

## Scope and prior exposure

Before this request I had worked on the earlier ERC-8404 combined failures
and original-result cases at a479a7b and the merged delta at 1325d22d.
I knew the earlier C1 to C7 and A1 to A3 decisions and the subsequent N1,
N2 and V1 to V8 examples and comparisons. I was also aware of discussion
of the ordered procedure on ethereum/ERCs#2397. That prior work included
generic schema and digest precedence. I had not seen the expected reports
for these pointer cases. For this derivation I used the supplied archive
and the standards identified below. I did not consult the repository,
pull request, adapters, tests, expected reports or vector file. There was
no comparison with another derivation.

## Results

The two fields follow the same decision path for a given scalar and run.
Rows 1 to 4 are `canonicalResultContract.reasonCodeProjection`. Rows 5 to 8
are `evidenceSetContract.schemaPointer` (README L65-L84). All stops precede
the invocation at ERC L421.

| Rows | Scalar | Run | Step | Disposition | Reason | Calls |
| --- | --- | --- | --- | --- | --- | ---: |
| 1, 5 | U+2028 | A | 1 | GATE_REJECTED | PROFILE_SCHEMA_INVALID | 0 |
| 2, 6 | U+2028 | B | 1 | GATE_REJECTED | PROFILE_SCHEMA_INVALID | 0 |
| 3, 7 | U+0085 | A | 2 | GATE_REJECTED | SELECTED_PROFILE_DIGEST_MISMATCH | 0 |
| 4, 8 | U+0085 | B | 4 | CANNOT_RECOMPUTE | PROFILE_UNSUPPORTED | 0 |

## Byte identities

The 43,258 byte input ZIP has SHA-256
`2bfcfba722cdb1c592c6d67a0c71614b1c65be709b79693b53a066ff11d1ca98`.
All 12 internal digest entries matched before interpretation.

The pinned byte rules decide both insertions. ERC L89-L121 and L125-L138,
and `package/verification-profile.json` L43-L55, prescribe decoded scalar
order, exact escaping, no normalization, no insignificant whitespace,
preserved arrays and one UTF-8 encoding. U+2028 is explicitly literal
(L121). U+0085 is above U+001F and falls under L119. Both are legal within
JSON strings (RFC 8259, December 2017, section 7). The UTF-8 sequences
follow RFC 3629, November 2003, section 3. No ASCII escape is hashed.

The original canonical manifest is 3659 bytes with SHA-256
`5851d0dc41a18c5d6c570f79b5f95bdcfc7632883d65378a38fbac81a529fea1`,
matching README L46-L49 and `examples/alpha.json` L8. Each edited byte
sequence was also checked by inserting the indicated bytes into that
baseline at a zero-based offset. The receipt change in B is outside the
manifest. Computing these four hashes for the requested inventory does
not imply that step 2 was reached.

| Rows | Offset | Inserted hex | Bytes | Manifest SHA-256 |
| --- | ---: | --- | ---: | --- |
| 1, 2 | 516 | e2 80 a8 | 3662 | `bcd0566918af9e4db61eaf0cc54a01deb29502614f1501b51c2c7f9020ce1342` |
| 3, 4 | 516 | c2 85 | 3661 | `10dc590ecc52dac753451e8aafa1bbc78b49d98daeea3c910625006bb7e304f6` |
| 5, 6 | 1445 | e2 80 a8 | 3662 | `50d8c3209fb3fdd0b5928c55d269cf48480271e7539eacb4cbbd0ad4a7eaf1bb` |
| 7, 8 | 1445 | c2 85 | 3661 | `aad9d931f4c535e93a094f9dfb54cd6426d3e857fa008500c630737181a18763` |

## What decides the first stop

### 1. Receipt and bootstrap

The pins decide the receipt check. Both variants satisfy ERC L46-L52,
L70-L81 and L406. Alpha L2-L9 has the exact six names, four lowercase
64-digit hex strings, VERIFIED and a string reason. B substitutes another
well-formed digest. Namespace membership waits until 4c.

ERC L356 and L406 require independent bootstrap authentication. I use
the trusted copy and digest in README L41-L43 and
`trust/author-readme-excerpts.md` L70-L73. The package copy is a separate
step 3 dependency. The trusted copy is available and authenticated before
parsing. The package provenance and local trust settings are given premises.

The pins supply the patterns but do not define the matching semantics.
The trusted schema L2 selects JSON Schema Draft 2020-12. Its L98-L108
and L145 give `^/.*$` for the reason projection. L97, L158-L166 and L146
give `^#(?:/.*)?$` for the evidence selector. The entire envelope was
checked, including the other fields. These references use the following
external rules.

- [JSON Schema Core, draft-bhutton-json-schema-01](https://json-schema.org/draft/2020-12/json-schema-core),
  sections 6.4, 8.1.1, 8.2.3.1, 10.3.1.2 and 10.3.2.1 to 10.3.2.3.
- [JSON Schema Validation, draft-bhutton-json-schema-validation-01](https://json-schema.org/draft/2020-12/json-schema-validation),
  sections 6.1, 6.3.3, 6.4.2 and 6.5.3. Pattern success is required.
  The two anchors here are explicit. The ECMA-262 dialect is recommended
  with SHOULD. Core recommends Unicode support. Neither schema adds flags.
- [ECMA-262, 11th edition, June 2020](https://262.ecma-international.org/11.0/),
  section 11.3 table 33 and sections 21.2.2.1, 21.2.2.2, 21.2.2.6 and
  21.2.2.8. I use Unicode matching with neither multiline nor dotAll.
  This follows the recommended dialect without adding mode switches.
  Both scalars occupy one UTF-16 code unit. Disabling Unicode mode alone
  would leave these eight results unchanged.

With these settings the dot excludes exactly U+000A, U+000D, U+2028 and
U+2029. It can consume U+0085. Each inserted character is internal, with
a nonempty suffix. For U+2028 the dot stops and the end assertion cannot
succeed there. The optional group in the second pattern cannot be omitted
because the input continues after the hash sign. For U+0085 the dot can
consume the entire tail in either field. Thus U+2028 fails the instance
check in both runs. U+0085 passes it. A failure at this point takes
precedence over a stale receipt digest (ERC L404, L406, L430).

### 2. Manifest and bootstrap identities

The pins decide this step once the envelope passes. ERC L407 first compares
the canonical manifest identity with the receipt. In A the old digest differs
from each edited digest. In B equality holds by construction, and the
manifest bootstrap pin at L4-L10 still equals the independently trusted
digest. The installed profile digest is not a third comparison at step 2.

### 3. Availability

The pins decide availability for B after step 2. Under ERC L246, L333-L356,
L362 and L408 the required files at manifest L4-L17, L24-L29 and L56-L69
all resolve and match their exact raw pins. This includes the package
bootstrap copy and integrity-only catalog. The optional member at L30-L42
is treated as present and matching per README L56-L60. Its bytes play no
part in the derivation. No package dependency needs interpretation here.

Alpha L17-L31 supplies a PRESENT member with usable ID `subject` and a
matching payload locator. `YWxwaGE=` supplies five bytes under RFC 4648,
October 2006, sections 3.2, 3.5 and 4, consistent with the supplied input
convention in `package/specification.json` L44. Availability suffices.
Closure, payload consistency and the original projections are later checks.

### 4. Installed capability

This conclusion uses the fixed local trust premise in addition to the ERC.
ERC L15, L131-L138, L196-L208 and L323 make the verified manifest digest
the profile identity. The excerpts L34-L49 and L70-L79 bind the only
installation to the original profile. Both edited identities reaching
this step are outside that installation. The same profileId string cannot
authorize a different procedure. B updates the receipt only. ERC L409
therefore stops at step `4`, before `4a`. The ERC alone cannot establish
a particular installation's capabilities.

### Dispositions, labels and counts

ERC L62-L66, L404-L409, L421, L430 and L445-L449 determine the arm and
zero invocations once the first failure is established. The labels come
from `report-contract.json` L16-L33 and L42-L46. Step 1 selects the
manifest defect because receipt shape passed. Step 2 selects the receipt
digest mismatch because it occurs before the bootstrap pin comparison.
Step 4 has only one listed capability reason. ERC L430 and L458 preserve
the winning check. No later pointer failure can supply its diagnostic.
The eight output objects are projections requested for this exercise.

## Alternative readings

The consequential choice is the treatment of the dot and anchors.
The recommended dialect is stronger evidence than any host default.
The following are sensitivity cases, with the local installation fixed.
All evaluations remain zero and no manifest digest changes.

| Reading | A for either affected field | B for either affected field |
| --- | --- | --- |
| Dot admits U+2028, for example dotAll, or multiline permits an end assertion before U+2028 | Rows 1, 5 become 2 / GATE_REJECTED / SELECTED_PROFILE_DIGEST_MISMATCH | Rows 2, 6 become 4 / CANNOT_RECOMPUTE / PROFILE_UNSUPPORTED |
| A broader newline set also excludes U+0085 from the dot, with strict end assertion | Rows 3, 7 become 1 / GATE_REJECTED / PROFILE_SCHEMA_INVALID | Rows 4, 8 become 1 / GATE_REJECTED / PROFILE_SCHEMA_INVALID |

Each row leaves the other scalar unchanged. The first reading adds an
unrequested mode. The second departs from ECMA-262 table 33. More
generally a failed pattern gives step 1 in A and B, and a passing pattern
gives step 2 in A and step 4 in B. An unavailable bootstrap implementation
would instead give 1 / CANNOT_RECOMPUTE / BOOTSTRAP_UNAVAILABLE / 0
(ERC L406, report L24-L27). That is a different capability premise.

A separate question is whether to enforce pointer meaning during generic
validation. ERC L296 requires the intended selections. L406 assigns the
generic check to the authenticated envelope schema. Neither pointer
definition supplies a target check or a URI format assertion. I therefore
do not promote selection or resolution into step 1.

- RFC 6901 (April 2013), sections 3 and 4, permits both scalars inside a
  reference token. The modified token differs from `reasonCode`. Requiring
  the literal projection at step 1 as an extra envelope check would give
  1 / GATE_REJECTED / PROFILE_SCHEMA_INVALID / 0 for rows 1 to 4, changing
  rows 3 and 4. Selecting the original result comes later (ERC L398-L400,
  L417).
- RFC 6901 section 6 and RFC 3986 (January 2005), sections 2.1, 3.3 and
  3.5, require percent encoding of these non-ASCII bytes in a URI fragment.
  The supplied schema pattern alone does not demand that encoding. Even
  as a decoded selector, the changed name differs from the original key.
  Requiring strict URI fragment syntax at step 1 would give
  1 / GATE_REJECTED / PROFILE_SCHEMA_INVALID / 0 for rows 5 to 8, changing
  rows 7 and 8. ERC L386 places fragment selection within an authenticated
  resource. No such selection is reached.

Treating an unchanged profileId as blanket support for arbitrary new
digests would remove the capability stop for rows 4 and 8. This would
change the stated installation and conflict with selection by verified
identity. A later terminal step under such an installation cannot be
deduced from these premises. No additional installation is assumed.

## Reproduction

Place the original input ZIP in the working directory alongside the four
extracted files. Python 3 uses only the standard library. The script also
accepts the ZIP path as its sole argument.

```sh
sha256sum -c SHA256SUMS
python3 -I derive.py > replay.json
python3 -I -O derive.py > optimized.json
cmp derivation.json replay.json
cmp derivation.json optimized.json
```

The script implements only the pinned bootstrap vocabulary and the reachable
procedure prefix. It uses a JSON parser for input, explicit domain checks,
its own scalar serializer and explicit predicates for all five patterns.
The standard JSON encoder only formats the outer derivation file.
