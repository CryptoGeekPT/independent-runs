# Checked Payments v1 | Independent expectations

CLAIMS.md supplies the rules. The README defines the inputs and requested
outputs. No contract, chain data, reviewer program or external source was
consulted. Case results below are readings of the text. The script computes
bytes and transcribes the tables. It does not evaluate payment logic.

## Worked examples checked first

Both match. For the signed bytes (L85-111), the seed produced a 1952-byte
ML-DSA-65 public key with the stated 32-byte prefix. Its SHA-256 is
`0xd666806e11cee19a7c989f7445f90dd419cf4d2d51db8c0fdb4c0f0a542238c9`.
The order file without a final newline, the example verdict text and the
domain label gave the expected hashes. All eleven words match in order.
Keccak-256 of the 352 bytes gives
`0x72a390da6e1abc72059f725fa7532e040d9510d4546cb5c787a5c111cb19e562`.

For the refusal (L113-125), re-encoding the record reproduced all 1144 bytes.
SHA-256 gives
`0x723f7d296c6300c8520ee40cbf75ca2a693714fad7526ff4e4331843caab5f5f`.
The 25 literal ASCII bytes followed by that raw digest match all 57 bytes
at L125. The two examples deliberately use different verdicts.

## Reading the results

C numbers refer to numbered claims. In citations, L numbers count lines
of CLAIMS.md from the title, including blank lines. In the ID column and
the grouped list, L identifies a release case. Each row cites the preferred reading.
A nonempty alternative marks an undecided case. It applies only to the
fields it discusses. A dash means no alternative. In predictions.json,
`alternative` is null or an object with a cited reading. For ambiguous
record encodings it also gives a second complete byte result.

I read the ordinary success paths together with their stated guards, with
enough funds and gas and no unstated failures. Distinct inputs described
as different are taken to have distinct hashes. A damaged signature is
treated as invalid. No concrete verification result was measured.
Error names and their ABI encodings are separate questions.

## Digests

The signed message (L17-21, L95-111) fixes the word order. Integers and
addresses are left-padded to 32 bytes. Each bytes32 fills its word. The
calculation uses the supplied fields even for an implausible payment.

| ID | Basis | Reason | Alternative |
|---|---|---|---|
| D01 | L17-21, L95-111 | All words reproduce the signed example. | - |
| D02 | L19, L98 | Chain 1 replaces 196 in word 2. | - |
| D03 | L19, L99 | Word 3 takes the new contract address. | - |
| D04 | L19, L100 | Payment id 2 goes in word 4. | - |
| D05 | L19, L101-102 | Swapping payer and recipient exchanges words 5 and 6. | - |
| D06 | L19, L103 | The extra wei changes word 7. | - |
| D07 | L19-21, L104 | The new purpose replaces word 8 directly. | - |
| D08 | L19-21, L105 | Word 9 is the supplied reviewerKey, already 32 bytes. | - |
| D09 | L19, L106 | The extra second changes word 10. | - |
| D10 | L19, L107, L121 | Word 11 takes the record digest. This still computes the approval message. | - |
| D11 | L11-15, L19, L100-106 | Id and amount fill their words with ones. Expiry has 24 zero bytes and eight all-one bytes. | - |
| D12 | L19, L97-107 | Domain, chain and amount remain nonzero. Hold validation is outside this calculation. | - |
| D13 | L19, L99-102 | Hex case leaves all address bytes unchanged, so D01 and D13 agree. | - |

## Canonical signatures

Hash ASCII name and parenthesized input types with Keccak-256. Use four
leading bytes for functions and errors and all 32 for event topics.
L11-15 and L25-27 give typed declarations. Each cited error occurrence
gives only a name. I use zero arguments as the minimal assumption for
every error. A nonempty parameter list is also compatible with each name.
Its types and hence its selector cannot be recovered from this text.

| ID | Signature | Basis | Reason | Alternative |
|---|---|---|---|---|
| S01 | hold(address,bytes32,bytes32,uint64) | Functions L11 | Four arguments. Value and return id are excluded. | - |
| S02 | approvalDigest(uint256,bytes32) | Functions L12 | Only id and verdict are inputs. | - |
| S03 | release(uint256,bytes32,bytes,bytes) | Functions L13 | The key and signature each have dynamic bytes type. | - |
| S04 | refund(uint256) | Functions L14 | The only argument is the id. | - |
| S05 | payments(uint256) | Functions L15 | The seven output fields do not enter the selector. | - |
| S06 | Held(uint256,address,address,uint256,bytes32,bytes32,uint64) | Events L25 | Keep all seven types and omit indexed. | - |
| S07 | Paid(uint256,bytes32) | Events L26 | Both indexed types enter the topic signature. | - |
| S08 | Refunded(uint256) | Events L27 | The indexed id supplies one type. | - |
| S09 | BadInput() | C9 L52 | C9 names BadInput for four defects. | C9 L52 gives no parameter types. Arguments would leave the selector open. |
| S10 | BadSignature() | C2 L45 | C2 names BadSignature for changed fields. | C2 L45 gives no parameter types. Arguments would leave the selector open. |
| S11 | WrongReviewer() | C3 L46 | C3 names WrongReviewer for another key. | C3 L46 gives no parameter types. Arguments would leave the selector open. |
| S12 | NotHeld() | C4 L47 | C4 names NotHeld for repeat release. | C4 L47 gives no parameter types. Arguments would leave the selector open. |
| S13 | TooLate() | C6 L49, Time L36 | The release row names TooLate. | L36 and C6 L49 give no parameter types. Arguments would leave the selector open. |
| S14 | TooEarly() | C7 L50, Time L37 | The refund row names TooEarly. | L37 and C7 L50 give no parameter types. Arguments would leave the selector open. |
| S15 | NotPayer() | C7 L50 | C7 names NotPayer for caller identity. | C7 L50 gives no parameter types. Arguments would leave the selector open. |
| S16 | TransferFailed() | C10 L53 | C10 names TransferFailed for rejected delivery. | C10 L53 gives no parameter types. Arguments would leave the selector open. |

## Record values

I test the value format at L65-67. A small object can fit that format
without being a complete reviewer report under C13. The example at L118
does not declare a mandatory key set. For allowed values I prefer ascending
code point order, minimal JSON escapes, short escapes for line feed, and
literal UTF-8 beyond ASCII. The output contains hex even for non-ASCII
input. For rejected values all three byte fields are null.

| ID | Fits | Basis | Reason | Alternative |
|---|---|---|---|---|
| J01 | yes | L65-67, L115-125 | The supplied text already equals the canonical example. | - |
| J02 | yes | L67, L118 | Sorting and removing formatting restore J01, including the original check order. | - |
| J03 | yes | L67 | The accented letter and check mark remain literal UTF-8. | - |
| J04 | yes | L67 | Parsing the two Unicode escapes restores J03 before encoding. | - |
| J05 | yes | L67 | Quotes and backslash need JSON escapes. Prefer their short forms. | L67 fixes non-ASCII handling but leaves ASCII escape spelling open. Hex escapes for both characters also preserve the value. |
| J06 | yes | L67 | Sort both objects, retaining y before x in the array. | - |
| J07 | no | L67 | The value 1 violates the explicit number exclusion. | - |
| J08 | yes | L67 | The embedded line feed is string data. Prefer the short escape. | L67 excludes a final newline but gives no escape table. A Unicode escape for the embedded line feed also fits. |
| J09 | yes | L67 | Parsing yields a slash, which needs no escape. | L67 does not require minimal escaping. Escaping the slash also preserves the string. |
| J10 | yes | L67 | Code point order puts B before a. | L67 says names are sorted without defining collation. Case-insensitive sorting puts a before B. |
| J11 | no | L67 | Null is outside the exhaustive list of four value types. | - |
| J12 | yes | L65-67 | An empty object has an allowed type and no forbidden children. | - |

## Holds, releases and refunds

Each outcome lists result, error, event, state after the call and receiver,
in that order. A dash in an outcome becomes null. A successful hold funds
the contract. A successful payout moves the full amount. A revert leaves the
starting state and no net transfer. For a failed hold, none means no payment
was created. L15 defines the state names. L23-27 govern every event below.
Outcomes describe the outer call. A caught inner revert contributes no
surviving log or transfer. The receiver in case L41 is also the payer.

### Hold

C9 lists the invalid inputs. I apply its list as written. C12 is a reviewer
rule. It does not impose a separate restriction on creating a payment.

| ID | Outcome | Basis | Reason | Alternative |
|---|---|---|---|---|
| H01 | success - Held held contract | C9, L11, L35 | One wei, nonzero recipient and reviewer, and one second ahead pass. | - |
| H02 | revert BadInput - none - | C9 L52 | The amount is zero. | - |
| H03 | revert BadInput - none - | C9 L52 | The recipient is zero. | - |
| H04 | revert BadInput - none - | C9 L52 | The reviewer key digest is zero. | - |
| H05 | revert BadInput - none - | C9, Time L35 | Equality fails the strict future test. | - |
| H06 | revert BadInput - none - | C9 L52, L35 | The expiry has already passed. | - |
| H07 | success - Held held contract | C9 L52, L11, L21 | C9 has no nonzero-purpose test. The bytes32 input carries a digest. | - |
| H08 | success - Held held contract | C9 L52, C12 L58 | The recipient is nonzero. Payer equality matters at review. | - |
| H09 | success - Held held contract | L11, L35, C9 | The uint64 maximum fits and is future for the stated setting. No shorter limit is given. | - |
| H10 | revert BadInput - none - | C9 L52 | Both zero amount and zero recipient give the same error in either order. | - |

### Release

C2 explicitly names the error for a different signed field. For other
invalid signatures I prefer the same error by analogy. C3 names the
wrong-key error for a different public key. An invalid key length need
not be classified as another key. An unspecified error below means the
name cannot be inferred. It does not imply empty revert data.

For overlapping failures I prefer payment state, then time, then key,
then signature as a way to report one reading. L40 discusses held
payments first and separates the clock from other checks. C1 ties
verification to the named key. Neither passage prescribes execution order.
An unused id has no real expiry or valid payment message to reconstruct.
For such ids I read the relative time and signature labels as nominal
inputs only.

| ID | Outcome | Basis | Reason | Alternative |
|---|---|---|---|---|
| L01 | success - Paid paid recipient | C1, C5-6, L36 | A third party delivers the correct approval before expiry. | - |
| L02 | success - Paid paid recipient | C1, C5-6, L36 | The release interval includes equality. | - |
| L03 | revert TooLate - held - | C6, L31, L36 | One second beyond expiry fails. Time alone leaves the payment held. | - |
| L04 | success - Paid paid recipient | C1, C5-6 | Anyone includes the payer. The recipient gets the funds. | - |
| L05 | success - Paid paid recipient | C1, C5-6 | Anyone includes the recipient. | - |
| L06 | revert BadSignature - held - | C2 L45, L19 | The signed verdict differs from the argument. | - |
| L07 | revert BadSignature - held - | C2 L45, L19 | The signed payment id differs. | - |
| L08 | revert BadSignature - held - | C2 L45, L19 | The signed chain differs. | - |
| L09 | revert BadSignature - held - | C2 L45, L19 | The signed contract differs. | - |
| L10 | revert BadSignature - held - | C2 L45, L19 | The signed payer differs. | - |
| L11 | revert BadSignature - held - | C2 L45, L19 | The signed recipient differs. | - |
| L12 | revert BadSignature - held - | C2 L45, L19 | The signed amount differs. | - |
| L13 | revert BadSignature - held - | C2 L45, L19 | The signed purpose differs. | - |
| L14 | revert BadSignature - held - | C2 L45, L19 | The reviewerKey word differs. The supplied public key itself is correct. | - |
| L15 | revert BadSignature - held - | C2 L45, L19 | The signed expiry differs. | - |
| L16 | revert WrongReviewer - held - | C1, C3 L46 | The signature fits the supplied key, but that key is another one. | - |
| L17 | revert BadSignature - held - | C1-2 L44-45 | The supplied key matches. Signing the same message with a different key fails verification under the named key. | C1 names no error and C2 lists changed fields. C3 L46 could suggest WrongReviewer if applied to the signer instead of the supplied key. |
| L18 | revert BadSignature - held - | C1-2 L44-45 | Treat the bit flip as invalidating the signature and use C2 by analogy. | C1 gives no error for corruption and C2 covers changed fields only. The error name is open. |
| L19 | revert BadSignature - held - | C1-2, L17-19, L109-111 | The signature covers the 352-byte preimage instead of its 32-byte digest. | C1 requires the exact message but names no error. C2 L45 does not list a change of encoding. |
| L20 | revert BadSignature - held - | L7, C1-2 | A nonempty context fails the stated signature profile. | L7 and C1 give no error for context. C2 L45 addresses changed fields only. |
| L21 | revert BadSignature - held - | L7, C1-2 | HashML-DSA with SHA-512 is outside the pure profile. | L7 and C1 give no mode error. C2 L45 addresses changed fields only. |
| L22 | revert BadSignature - held - | C1-2, C13 L60, L73-74 | A refusal signs a different 57-byte message and cannot release. | C13 denies release without naming an error. C2 L45 does not cover refusal framing. |
| L23 | revert BadSignature - held - | L7, C1-2 | The 3308-byte signature is short. | L7 fixes 3309 bytes but assigns no length error. A separate input error is possible. C9 names BadInput only for hold. |
| L24 | revert BadSignature - held - | L7, C1-2 | An empty signature cannot supply 3309 bytes. | L7 and C1 leave the length error unnamed. C9 gives no release-specific BadInput rule. |
| L25 | revert BadSignature - held - | L7, C1-2 | The extra byte takes the signature to 3310 bytes. | L7 and C1 leave the length error unnamed. C9 gives no release-specific BadInput rule. |
| L26 | revert WrongReviewer - held - | L7, L21, C1, C3 | The 1951-byte string differs from the committed key. | L7 requires 1952 bytes. A malformed input need not count as another public key under C3. C1 leaves a format error unnamed. |
| L27 | revert WrongReviewer - held - | L7, L21, C1, C3 | Empty bytes do not supply the committed key. | L7 requires 1952 bytes. No key may fall outside C3. C1 leaves a format error unnamed. |
| L28 | revert WrongReviewer - held - | L7, L21, C1, C3 | The 1953-byte string differs from the committed key. | L7 requires 1952 bytes. C3 need not include malformed keys. C1 leaves a format error unnamed. |
| L29 | success - Paid paid recipient | L7, C1, C5-6 | A valid randomized signature meets the same pure, empty-context requirement. | - |
| L30 | revert NotHeld - paid - | C4 L47 | A second release is expressly forbidden, even before expiry. | - |
| L31 | revert NotHeld - none - | L15, L40, C1, C4 | An unused id has no held payment. Extend C4's state error. | C4 L47 names only a second release. L15 defines none without specifying a missing-id error. |
| L32 | revert NotHeld - refunded - | C4, C8 L51, L40 | Payment after refund would violate C8. Prefer the state error from C4. | Time L36 and C6 support TooLate first. C8 itself gives no error after refund. |
| L33 | revert NotHeld - paid - | C4 L47 | A repeat release has an explicit state error. | C6 L49 and Time L36 also give TooLate. Neither ranks the two errors. |
| L34 | revert TooLate - held - | L36, L40, C6 | The time check fails even though the other key signed correctly. | C3 L46 gives WrongReviewer if key identity is checked first. |
| L35 | revert TooLate - held - | L36, L40, C6 | Expiry alone suffices to reject. | C1-2 L44-45 support BadSignature by analogy if corruption is checked first. Its name is open. |
| L36 | revert WrongReviewer - held - | C1, C3 L46 | The supplied key differs independently of signature damage. | C1-2 L44-45 support BadSignature by analogy if verification comes first. The corruption error is unnamed. |
| L37 | revert NotHeld - none - | L15, L40, C1, C4 | No payment exists to authorize. Extend C4's state error. | L15 gives no missing-id error. C3 suggests WrongReviewer if a key comparison is attempted first, C1-2 suggest BadSignature for corruption. Neither prescribes checks on an unused id. |
| L38 | revert TransferFailed - held - | C10 L53 | The recipient refuses delivery. | - |
| L39 | revert TransferFailed - held - | C4 L47, C10 L53 | The inner release fails with NotHeld. Propagation rejects delivery, so the outer call fails. | - |
| L40 | success - Paid paid recipient | C4-6, C10 | The recipient catches the inner NotHeld and accepts one full payment. | - |
| L41 | success - Paid paid recipient | C1, C5-8, C12, L37 | The payer-recipient catches the failed early refund. The stipulated valid approval works. C12 limits the reviewer only. | - |

### Refund

I read refund in its ordinary sense of returning the held amount to the
payer. C7 names two errors. C4 and C10 explicitly concern release, so their
use for refund is an inference. In F05 the recipient role is distinct from
the payer. No identity overlap is specified there.

| ID | Outcome | Basis | Reason | Alternative |
|---|---|---|---|---|
| F01 | success - Refunded refunded payer | C7, L37, L40 | The payer calls after expiry and accepts the full return. | - |
| F02 | revert TooEarly - held - | C7, L37 | Equality is explicitly outside the refund interval. | - |
| F03 | revert TooEarly - held - | C7, L37 | One second before expiry also fails the strict test. | - |
| F04 | revert NotPayer - held - | C7 L50, L40 | Time permits refund but the third party is ineligible. | - |
| F05 | revert NotPayer - held - | C7 L50, L40 | Being the recipient confers no refund right. | - |
| F06 | revert NotPayer - held - | C7 L50 | Prefer the caller condition listed first in C7. | Time L37 expressly gives TooEarly at equality. C7 does not order the checks. |
| F07 | revert NotHeld - refunded - | L15, L40, C4, C7 | The earlier refund exhausted this hold. Extend C4's state error. | C4 covers repeat release only. C7-8 neither name a repeat-refund error nor explicitly exclude another refund of a refunded id. A different error or another full return if funded is left open. |
| F08 | revert NotHeld - paid - | C4, C8 L51 | Refund after payment is forbidden. Prefer the state error by analogy. | C8 gives no error and C4 names NotHeld only for a second release. Another rejection name is possible. |
| F09 | revert NotHeld - none - | L15, L40, C4 | An unused id has no held funds. Extend C4's state error. | C7 L50 suggests NotPayer if identity is tested first. L15 defines no payer or expiry for none and gives no missing-id error. |
| F10 | revert TransferFailed - held - | C7, C10, L31 | A rejecting payer cannot receive the full refund. Extend C10's rollback and error to refund. | C10 L53 covers recipient refusal on release only. C7 does not specify the refund failure mechanism, error or retry state. An unnamed revert is possible. |
| F11 | success - Refunded refunded payer | L15, L40, C4, C7 | Prefer a single return. The inner attempt finds no remaining hold and the payer accepts the outer transfer. | C4 L47 guards release callbacks only. C7-8 give no same-refund callback rule. A second full return and another Refunded event if funded are not explicitly excluded by L23. |

## Reviewer

The worked order and held payment pass all nine checks before changes.
I assume the local and contract digests agree for each current input.
No case supplies the disagreement that would trigger silence under C14. A changed order with recomputed purpose passes the file
hash check independently of its content. Check names follow L118.

The message column uses A for the 32-byte approvalDigest (L73) and R
for the 25-byte ASCII prefix CheckedPayments.v1.refuse followed by the
raw 32-byte verdict (L74). Both use pure ML-DSA-65 with empty context.
These identify the bytes to sign symbolically. The example verdict text
is a stand-in at L93. The inputs do not supply every new record byte.

| ID | Decision | Failed checks | Message | Basis | Reason | Alternative |
|---|---|---|---|---|---|---|
| V01 | approve | - | A | C12, L38 | Exactly 120 seconds passes the inclusive threshold. | - |
| V02 | refuse | time_left_to_deliver | R | C12-13, L38, L115-118 | At 119 seconds only time fails, as in the example. | - |
| V03 | approve | - | A | C12, L38 | The extra second keeps every check true. | - |
| V04 | refuse | payment_is_held | R | L15, C12-13 | Paid is no longer held. | - |
| V05 | refuse | payment_is_held, time_left_to_deliver | R | L15, L38, C12-13 | Refunded fails state and negative time fails the margin. | - |
| V06 | refuse | reviewer_is_us | R | L21, C12-13 | The stored digest names another reviewer. The reviewer still signs its own refusal. | - |
| V07 | refuse | order_is_the_one_paid_for | R | L21, L89-91, C12-13 | Appending LF changes the order hash while preserving the parsed fields. | - |
| V08 | refuse | recipient_matches_order | R | C12-13 L58-60 | The new payment address differs from pay_to. | - |
| V09 | refuse | amount_matches_order | R | C12-13 L58-60 | The payment exceeds the order by one wei. | - |
| V10 | refuse | order_says_what_is_bought | R | C12 L58, C13 | An empty string says nothing about the purchase. | C12 L59 calls buy text without a minimum length. A type-only reading would pass all checks and approve A, though weaker than L58. |
| V11 | refuse | order_says_what_is_bought | R | C12-13 L58-60 | Required buy is absent, so the order does not identify a purchase. | - |
| V12 | refuse | criteria_are_stated | R | C12-13 L58-60 | An empty list fails the minimum of one text. | - |
| V13 | refuse | criteria_are_stated | R | C12-13 L58-60 | The required criteria member is absent. | - |
| V14 | refuse | payer_is_not_recipient | R | C12-13 L58-60 | Payment payer and recipient coincide. The order still names the recipient correctly. | - |
| V15 | refuse | order_says_what_is_bought | R | C12 L59, C13, L118 | Duplicate names require refusal. Prefer assigning the defect to the duplicated buy field. | L59 mandates refusal but L118 has no uniqueness check. A parser could reject the whole order and fail recipient_matches_order, amount_matches_order, order_says_what_is_bought and criteria_are_stated, or flag duplication separately. The file hash still matches. |
| V16 | refuse | amount_matches_order | R | C12 L58-59, C13 | A number violates the required string type. Prefer failing the associated amount check. | L58 allows the values to compare equal. L59 can fail separately on type, with no named check failing in L118. Refusal R still follows. |
| V17 | approve | - | A | C12 L58-59 | The same address bytes match despite hex case. | L58 says matches without specifying normalization. Comparing the literal strings in the style of L90 and L118 would fail recipient_matches_order and sign refusal R under C13. |
| V18 | refuse | payment_is_held, payer_is_not_recipient, time_left_to_deliver | R | L15, L38, C12-13 | Paid state, self-payment and 100 seconds each fail independently. C13 requires every check. | - |
| V19 | refuse | time_left_to_deliver | R | L36, L38, C12-13 | Release remains timely at equality but zero seconds is below the reviewer margin. | - |
| V20 | refuse | time_left_to_deliver | R | L31, L38, C12-13 | The payment remains held after expiry. Only the time margin fails. | - |
| V21 | refuse | amount_matches_order | R | C12 L58-59, L90, L118, C13 | Prefer exact comparison with the payment's decimal string. The added zero changes that string. | C12 L58 asks for a matching amount and L59 imposes no decimal grammar. Numeric comparison drops the leading zero, passes every check and signs approval A. |

## Invariants

The follows field addresses the stated behavior of this interface.
I distinguish an intended state diagram from an explicit exhaustive rule.
External checks below are proposals only. A passing sample cannot prove a
universal property. Attribute logs to the payment contract and the specific
call. Isolate other balance changes, including gas and nested calls.

| ID | Follows | Basis | Reason | External check | Alternative |
|---|---|---|---|---|---|
| I01 | yes | Events L23 | A failed call emits none. | For each failure inspect the receipt and call trace for surviving payment logs, including caught inner failures. | - |
| I02 | yes | Events L23-27 | Each successful call has exactly one corresponding event. | Count logs per successful call and match emitter, topic, id and decoded arguments. Separate nested calls. | - |
| I03 | no | L15, L31, L40, C1, C4, C7-8 | The three transitions are intended. The state labels and listed prohibitions do not explicitly make this the complete transition relation or require a fresh id for every hold. | Compare payments(id) before and after each call, trace intermediate writes and callbacks, check fresh ids, and sample expired holds with no call. Flag any other state change. | L15, L23-27, L31 and L40 read as a complete lifecycle imply exactly the three listed transitions if creation always uses a fresh id and terminal states are final. |
| I04 | yes | C5, C7, C11, L82 | C5 fixes destination and full payment. Read refund as full return to the payer under C7. C11 excludes a fee. | Compare stored amount and addresses with native value transfers, contract outflow and gas-adjusted account deltas. Check for retained or diverted value. | C7 L50 expressly fixes caller and amount, whereas C5 L48 specifies a destination for release. Without the ordinary meaning of refund, the payer destination is not separately guaranteed. |
| I05 | yes | C5, C7, C9, C11, L11-15 | In the stated interface anyone can deliver, the payer alone can refund and no administrative role is claimed. Reviewer authority concerns signature validity. | Vary only the caller for each function over equivalent states. Compare results and transfers, accounting for the new payer on hold. Inspect the exposed interface for extra privileged paths. | C11 L54 excludes named powers but does not expressly rule out every caller distinction on hold or the views at L11-15. An unrestricted universal claim would go beyond the stated roles. |
| I06 | yes | Events L26, L13 | Paid carries the verdict argument itself. | Match each successful release by call and id, then compare the indexed verdict topic byte for byte with the second argument. | - |

## Undecided cases by cause

There are 45 distinct cases. Groups use the main source of uncertainty.

- Error argument types omitted (8) - S09, S10, S11, S12, S13, S14, S15, S16.
- JSON escape spelling (3) - J05, J08, J09.
- JSON name collation (1) - J10.
- Invalid signature outside C2's enumerated field changes (6) - L17, L18,
  L19, L20, L21, L22.
- Key or signature size error classification (6) - L23, L24, L25, L26,
  L27, L28.
- Unused id without a specified state error (1) - L31.
- Multiple failures or undefined checks on unused ids (8) - L32, L33,
  L34, L35, L36, L37, F06, F09.
- Repeat and reentrant refund (2) - F07, F11.
- Refund after payment has no named error (1) - F08.
- Payer rejects a refund (1) - F10.
- Meaning of empty purchase text (1) - V10.
- Allocation of order defects to named checks (2) - V15, V16.
- Address and decimal comparison rules (2) - V17, V21.
- Scope of lifecycle, refund destination and caller guarantees (3) - I03,
  I04, I05.

## Reproduction

Run `python3 calculate.py INPUTS` with the directory containing the verified
CLAIMS.md and cases.json. Keep NOTES.md beside the script. It first checks
both examples and then compares the regenerated array with predictions.json.
Use `--emit` as a second argument to send the JSON to standard output
instead. The script was run with Python, cryptography 50.0.0 for seeded
ML-DSA-65 and OpenSSL 3.5.10 for KECCAK-256. Leave assertions enabled.
The call, reviewer and invariant rows are manually derived data. No
transaction inputs are evaluated by the script.
