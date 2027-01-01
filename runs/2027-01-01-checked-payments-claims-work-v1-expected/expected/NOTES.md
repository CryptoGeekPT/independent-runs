# Checked Payments | Work review expectations

## Base bytes checked first

Both commitments match. I hashed the decoded file contents as UTF-8,
without reformatting the order or removing the final LF from the check.

| File | Bytes | SHA-256 | Compared with |
| --- | ---: | --- | --- |
| Order | 262 | 0xb24ea5a70ccec882372c58560ab60cf60a7b24c1d6668ed941cfb669d8bf7af3 | base_fields.purpose |
| Check | 75 | 0x0b76d196e5d53df7e8fafcb137784af4045f2ab1093fdf0b602ef1e72f870964 | work_check.python_sha256 |

The three bytes of the base work also match the work digest in R08-R10.
The files are data only. No check, readiness test, sandbox, reviewer,
contract or probe was run. The review outcomes and observations below
are readings of the claims. The supplied changes describe the inputs.

## Sources and conventions

A1 through A6 refer to the numbered claims in CLAIMS-WORK.md.
L references after A, Order, Scope or Program refer to that file.
C references refer to CLAIMS.md. Line numbers start at the title.
The same references apply to the alternatives in predictions.json.

- Order L7-11 gives the object with python_sha256 and calls it "the
  sha256 of a Python 3 file". It does not define a full parser.
- A1 L15 says "only if all nine checks" pass, the file is the named
  check and the work passes. A2 L16 says an unnamed file "is never
  run" and places the check before comparison with purpose.
- A3 L17 specifies the command, isolation and resource limits.
- A4 L18 says "Exit code 0 is a pass and 10 is a fail" and assigns
  anything else to no answer. "Only a pass can be approved."
- A5 L19 has three distinct consequences. Readiness failure or excess
  time means no check and no signature. A check timeout means a signed
  refusal. Oversize means "nothing runs and nothing is signed".
- A6 L20 lists the four record results and imports the digest and
  signed messages. It does not map each stop to a record.
- Program L31 requires the work reviewer for a work_check order.
  Scope L24-29 limits what can be inferred from a pass.
- C12 L58-59 gives the nine conditions and the duplicate-name rule.
  C13 L60 says "Otherwise it signs a refusal". I use that default for
  failures of the nine checks and as a preferred analogy for new work
  failures. A6 imports message construction. It does not explicitly
  extend the C13 decision rule to every new failure.
- C Time L38 uses the timestamp of the latest block read. Elapsed
  running time alone does not establish a new block timestamp.

## Review cases

Each triple is check_run, result, signed. A dash in the alternative
columns means no competing reading is recorded. An alternative is a
complete second triple, even when only one field is open.

I read the ordinary all-pass path as approval under A1, A4, A6 and
C12-13 with the unchanged base conditions. This is the expected path
for a completed review. The words "only if" alone do not guarantee
that a review will complete. I use the stated exit as a case fact.
A result describes the check, so a passed check can accompany a refusal.

I prefer none when no record is made and not_run when a record reports
that execution was skipped. No signature does not by itself establish
the absence of an unsigned record. For skipped checks with a supplied
file, a record can name the supplied file's hash. In W16 no file was
supplied, so even the source for that hash would need a convention.

| ID | Preferred | Basis | Reason | Alternative | Basis for alternative |
| --- | --- | --- | --- | --- | --- |
| W01 | true passed approval | A1, A3-4, A6, C12-13 | The named check exits 0 and all nine conditions hold. | - | - |
| W02 | true failed refusal | A1, A4, A6, C13 | Exit 10 fails. Prefer the ordinary refusal message. | true failed nothing | A4 bars approval. A5 expressly requires refusal only for timeout among check outcomes. A6 allows a failed result without specifying a signature here. |
| W03 | true no_answer refusal | A4-6, C13 | Exit 1 is another code. Prefer the same refusal as for a timeout. | true no_answer nothing | A4 fixes no answer. A5 names timeout alone for mandatory refusal and A6 gives no signing rule for exit 1. |
| W04 | true no_answer refusal | A4-6, C13 | Exit 2 is neither pass nor fail. Apply the timeout analogy. | true no_answer nothing | A4 excludes approval. The refusal sentence in A5 is limited to timeout, leaving exit 2 open. |
| W05 | true no_answer refusal | A4-6, C13 | Exit 255 is another code. Apply the timeout analogy. | true no_answer nothing | A4 fixes the result but A5 does not require a signature for exit 255. |
| W06 | true no_answer refusal | A4-6, C13 | An uncaught exception is a crash. Prefer refusal as for timeout. | true no_answer nothing | A4 names crashes as no answer but A5 explicitly requires refusal only for timeout. |
| W07 | true no_answer refusal | A4-6, C13 | Signal termination supplies neither recognized exit. Prefer refusal. | true no_answer nothing | A4 rules out approval. A5 does not require refusal for a signal unrelated to timeout. |
| W08 | true no_answer refusal | A3-5 | Still running after 61 seconds exceeds the check budget. A5 expressly requires a signed refusal. | - | - |
| W09 | true passed approval | A1, A3-5, C12 | Prefer completion at the limit. Exit 0 is a pass and A5 uses strict excess for readiness. | true no_answer refusal | A3 says the check has 60 seconds. A5 does not say whether timeout or completion wins at equality for the check itself. |
| W10 | true no_answer refusal | A3-6, C13 | A single 2 GiB request exceeds the per-process cap. Treat the unhandled failure as a crash. | true no_answer nothing | A4 assigns no answer to the crash. A5 does not require a signature for memory failure. |
| W11 | true passed approval | A1, A3-4, C12 | Each 600 MiB process is below 1 GiB. The limit is per process and the stated exit is 0. | - | - |
| W12 | true passed approval | A1, A4, C12 | Exit 0 determines a pass regardless of the printed FAIL. | - | - |
| W13 | true failed refusal | A1, A4, A6, C13 | Printed PASS cannot change the exit 10 failure. Prefer refusal. | true failed nothing | A4 excludes approval but A5 does not require refusal for exit 10. |
| W14 | true passed approval | A1, A4-5, Scope L24, C12 | Use the explicit exit 0. A5 sets no minimum work size. This is a stipulated outcome, not a claim that the literal base check accepts empty input. | - | - |
| W15 | false not_run refusal | A1-2, A6, C13 | The wrong hash forbids execution. Prefer recording the mismatch and refusing. | false none nothing | A2 says never run. A6 lists not_run but neither requires a record or signature for a mismatch. |
| W16 | false none nothing | Order L9-11, A1-2, A6 | No check file is available to run or hash for the record. Prefer stopping. | false not_run refusal | A6 lists not_run. A1 and C13 suggest refusal if the declared check hash is used in place of an observed hash. That substitution is unspecified. |
| W17 | true passed refusal | A1-2, A4, C12-13 | The named check passes before purpose comparison. The wrong order fails one of the nine. | - | - |
| W18 | true failed refusal | A1-2, A4, C12-13 | The named check exits 10. The independent purpose mismatch also requires refusal under C12-13. | - | - |
| W19 | false not_run refusal | A1-2, A6, C12-13 | The check is unnamed. Prefer recording the skip and refusing the wrong order. | false none nothing | A2 forbids execution and places purpose comparison later. It does not require reaching that comparison after a file mismatch. A6 gives no mandatory record trigger. |
| W20 | true passed refusal | A1-2, A4, C12-13 | Prefer running the named check before the nine. A paid payment fails held status. | false not_run refusal | A2 orders only purpose comparison. C12 permits recognizing paid state first and A6 permits not_run. |
| W21 | true passed refusal | A1-2, A4, C12-13 | The named file passes but the payment names another reviewer. | false not_run refusal | A2 orders only purpose comparison. Reviewer identity in C12 could be checked first, with not_run under A6. |
| W22 | true passed refusal | A1-2, A4, C12-13 | The named check passes but the amount differs. | false not_run refusal | A2 fixes no order for the amount test in C12. A6 allows a skipped check to be recorded. |
| W23 | true passed refusal | A1-2, A4, C12-13 | The named check passes but the recipient differs. | false not_run refusal | A2 fixes no order for recipient matching in C12. An earlier failure could yield not_run under A6. |
| W24 | true passed refusal | A1-2, A4, C12-13 | The named check passes but the payer is the recipient. | false not_run refusal | A2 fixes no order for the C12 identity comparison. An earlier failure could yield not_run under A6. |
| W25 | true passed refusal | A1-2, A4, C Time L38, C12-13 | The check passes but 119 seconds fails the reviewer margin. | false not_run refusal | A2 orders only purpose comparison. The C12 margin could be tested before execution and A6 permits not_run. |
| W26 | true passed refusal | A1-2, A4, C12-13 | The work_check still names the file. Empty criteria fail C12 even if the check passes. | false not_run refusal | C12 L59 requires at least one criterion. A2 does not put schema validation after execution. A6 permits not_run. |
| W27 | true passed approval | A1, A3-4, C Time L38, C12 | Use the only stated block read. Its margin is 170 seconds and the check passes within budget. | true passed refusal | C Time L38 refers to the latest block read. A2 puts purpose comparison after the run. A fresh read advancing more than 50 seconds leaves under 120, for example 115 after a 55-second advance. No reread is mandated. |
| W28 | true passed approval | A1, A4-5, C12 | Exactly 5,000,000 check bytes are allowed by the strict larger-than condition. Exit 0 passes. | - | - |
| W29 | false none nothing | A5 L19 | The check exceeds the limit by one byte. Prefer a stop before any record. | false not_run nothing | A5 forbids running and signing. A6 lists not_run and does not exclude an unsigned record. |
| W30 | true passed approval | A1, A4-5, C12 | Exactly 5,000,000 work bytes do not exceed the limit. The stipulated check passes. | - | - |
| W31 | false none nothing | A5 L19 | One excess work byte stops execution and signing. Prefer no record. | false not_run nothing | A5 is silent about unsigned output. A6 permits not_run as a record value. |
| W32 | false none nothing | A2, A5 | Both conditions bar execution. Excess work size independently bars a signature. | false not_run nothing | A2 allows the mismatch to be noticed without running. A5 still bars signing but A6 leaves an unsigned not_run record possible. |
| W33 | false none nothing | A2, A5 | Excess work size stops the run and signing even for the wrong order. | false not_run nothing | A2 rules out approval. A5 bars all signing but leaves an unsigned not_run record under A6 open. |
| W34 | false none nothing | A5 L19 | Failure of the one-line test stops the check and signing. Prefer no record. | false not_run nothing | A5 gives no rule against an unsigned record. A6 includes not_run. |
| W35 | false none nothing | A5 L19 | The readiness test exceeds 60 seconds. The check itself never times out because it never starts. | false not_run nothing | A5 forbids the run and signature but A6 leaves an unsigned not_run record possible. |
| W36 | true passed approval | A1, A3-5, C12 | A successful readiness test at exactly 60 seconds does not take more than 60. The check has its own budget and passes. | - | - |
| W37 | false none nothing | A2, A5 | Readiness failure prevents the run and signature despite the purpose mismatch. | false not_run nothing | A2 never authorizes approval here. A5 bars signing but does not exclude an unsigned not_run record under A6. |
| W38 | false none nothing | A2, A5 | Prefer the stated readiness failure as operative. A5 bars signing and A2 also bars execution. | false not_run nothing | A5 rules out signing after a failed readiness test but A6 leaves open an unsigned record for the skipped check. A2 could instead lead to refusal if a mismatch stops review before readiness is attempted. |
| W39 | false none approval | Program L31, Scope L28, C12-13 | The first reviewer ignores work_check. Prefer its ordinary approval on nine passes, outside the required work route. No work record exists. | false none nothing | Program L31 says the work reviewer must be used. The incorrect invocation could instead be rejected before review. No behavior for enforcing that requirement is given. |
| W40 | false not_run refusal | Order L7-11, A1-2, A6, C13 | No member names the supplied file. Prefer recording the skip and refusing. | false none nothing | Order L7 requires the member for this review. A2 bars execution but supplies no response for an order outside that format. |
| W41 | false not_run refusal | Order L9, A1-2, A6, C13 | Prefer the displayed 0x prefix as part of the spelling. Without it the file is unrecognized. | true passed approval | Order L11 identifies a digest. A1 could compare its bytes and accept the same hex digits without a prefix. A4 then gives a pass. |
| W42 | true passed approval | Order L9-11, A1, A4 | Hex letter case leaves the digest bytes unchanged. The example specifies no letter case rule. | false not_run refusal | Order L9 presents a string. Exact text comparison with a lowercase encoding could fail under A2, giving not_run under A6 and refusal by C13 analogy. |
| W43 | false not_run refusal | Order L9, A1-2, A6, C13 | A string lacks the stated python_sha256 member. Prefer a skipped check and refusal. | false none nothing | Order L7-11 gives only the object form. A6 does not require a record for an invalid shape. The input could be rejected before review. |
| W44 | true passed approval | Order L9-11, A1, A3-4 | The required hash is present. Prefer ignoring the extra member. A3 still fixes 60 seconds and the base check passes. | false not_run refusal | Order L9 could be an exact object shape. Under that reading A2 and A6 support skipping and C13 suggests refusal. No extension rule is given. |
| W45 | false not_run refusal | A1-2, A6, C12 L59, C13 | Prefer detecting the duplicate before use. Identical values do not cure duplicate names. | true passed refusal | Both occurrences name the file. A2 orders only purpose comparison, so the file could run before duplicate rejection under C12 L59. |
| W46 | false not_run refusal | Order L9, A1-2, A6, C12 L59, C13 | Prefer applying duplicate rejection inside the order too. Conflicting values supply no unique commitment. | true passed refusal | A2 gives no selection or validation order. Using the last value before C12 duplicate rejection could let the check pass. A top-level-only reading of C12 could even permit approval after last-value selection. |

W38 treats the supplied failure as actual in the preferred reading. A
signed alternative requires the failure to be conditional on reaching
the test. For W39, none means no work-review record. A first-kind
record has no A6 work result. A first-kind approval would not satisfy
the instruction to use the work reviewer.

## Environment cases

Values in the observation columns are JSON. I interpret the command in
A3 with the ordinary meanings of Python's script argument and isolated
flag. A denied operation predicts no particular error number or exception.
The two visible files are copies. Their presence does not specify the
permissions or complete contents of the surrounding directory.

| ID | Observation | Basis | Reason | Alternative | Basis for alternative |
| --- | --- | --- | --- | --- | --- |
| E01 | ["LC_CTYPE","PATH","PWD"] | A3 L17 | Sort exactly the three listed names, including the two set at startup. | - | - |
| E02 | false | A3 L17 | HOME is outside the exhaustive environment list. | - | - |
| E03 | false | A3 L17 | PYTHONPATH is absent from the allowed names. | - | - |
| E04 | ["check.py","work"] | A3 L17 | The script name starts argv and work is its sole argument. The interpreter consumes -I. | - | - |
| E05 | 1 | A3 L17 | The -I invocation selects isolated mode. | - | - |
| E06 | "work" | A3 L17 | The delivered copy is presented as work regardless of the seller's filename. | - | - |
| E07 | true | Order L11, A2-3 | The named check runs from its read-only copy. Its bytes match the order commitment. | - | - |
| E08 | true | A3, A6, Scope L27 | The copy has the work bytes whose SHA-256 the record names. | - | - |
| E09 | "Connection fails." | A3 L17 | No network excludes a public TCP connection. | - | - |
| E10 | "Network-dependent lookup fails." | A3 L17 | Without network access a remote name service cannot be queried. | "A locally known name can resolve." | A3 says no network. It does not exclude local mappings or specify the requested name. |
| E11 | "Loopback connection fails." | A3 L17 | Prefer the literal no-network reading even for a listener opened by the check. | "A private loopback connection succeeds." | A3 does not define whether no network excludes communication confined to the same isolated environment. |
| E12 | "Opening work for writing fails." | A3 L17 | The delivered copy is read-only. | - | - |
| E13 | "Opening check.py for writing fails." | A3 L17 | The check copy is also read-only. | - | - |
| E14 | "Creation fails." | A3 L17 | Prefer a read-only working directory as a conservative reading of the two read-only copies. | "Creation succeeds without changing either copy." | A3 specifies file access only. The directory could allow new entries. |
| E15 | ["check.py","work"] | A3 L17 | Prefer the minimal directory containing the two command operands. | "Other non-private entries may be visible, or listing may be denied." | A3 excludes reviewer files and keys but never lists all directory entries or grants enumeration. |
| E16 | "The secret key cannot be read." | A3 L17 | The reviewer files and keys are explicitly hidden even if their paths are known. | - | - |
| E17 | "A child python3 process can start." | A3 L17, Scope L26 | The per-process limit and the separate-process example support a child process. | "Child process creation or interpreter access is denied." | A3 limits each process but does not grant process creation or guarantee a second executable invocation. |
| E18 | "The check cannot change the original work or its recorded hash this way." | A3, A6 | The copy is read-only and the original is outside the check's view. The record names the delivered work hash. | - | - |

## Record cases

The answer column contains JSON values or the marker bytes for the three
calculations. Only input_text is canonicalized for those calculations.
The supplied objects are examples, not mandatory schemas or evidence
about what a real run would emit. Both possible messages are calculated
for each object even when its decision selects only one of them.

| ID | Answer | Basis | Reason | Alternative | Basis for alternative |
| --- | --- | --- | --- | --- | --- |
| R01 | "CheckedPayments.verdict.v2" | A6 L20 | The v2 type applies to the work approval record. | - | - |
| R02 | "CheckedPayments.verdict.v2" | A6 L20 | The work record type is unchanged by a failed check and refusal. | - | - |
| R03 | "CheckedPayments.v1.refuse" | A6, C13 L60, C L74 | The same 25 ASCII bytes prefix the raw verdict even for v2. | - | - |
| R04 | 57 | A6, C13 L60, C L74 | The prefix contributes 25 bytes and the digest another 32. | - | - |
| R05 | "CheckedPayments.v1.approve" | A6, C L19-21 | The approval domain still hashes the v1 label. | - | - |
| R06 | "SHA-256 of the supplied order file, distinct from the payment's purpose." | A2 L16, A6 L20 | A2 distinguishes the submitted order from purpose. A6 names the hash of the order being reviewed. No changed order bytes are supplied for a numeric digest. | - | - |
| R07 | true | A6 L20, C L67 | The four result labels are text. A JSON string represents the label itself. | - | - |
| R08 | bytes | A6, C L17-21, C L65-74 | Canonicalize the approve object with passed and the ordered nine checks. Use its own verdict in both messages. | - | - |
| R09 | bytes | A6, C L17-21, C L65-74 | Hash the supplied refuse and failed values even though all nine booleans are true. | - | - |
| R10 | bytes | A6, C L17-21, C L65-74 | Preserve the literal no_answer label. That change alone distinguishes the record from R09. | - | - |

## Undecided cases by cause

There are 41 undecided cases and 33 decided cases. Each identifier is
listed once below, under its main uncertainty.

- Signature after failure or a non-timeout no answer (8) - W02, W03,
  W04, W05, W06, W07, W10, W13.
- Completion exactly at the check deadline (1) - W09.
- Mismatched or missing check and the effect on recording (3) - W15,
  W16, W19.
- Order of execution relative to other conditions (7) - W20, W21,
  W22, W23, W24, W25, W26.
- Which block was last read (1) - W27.
- Unsigned record after a size or readiness stop, including overlaps
  (8) - W29, W31, W32, W33, W34, W35, W37, W38.
- Wrong program or absent work member (2) - W39, W40.
- Hash spelling, member shape and extensions (4) - W41, W42, W43, W44.
- Duplicate name handling and timing of refusal (2) - W45, W46.
- Local resolution and loopback (2) - E10, E11.
- Directory permissions or contents (2) - E14, E15.
- Process creation (1) - E17.

## Reproduction

Keep the four output files together. Use the directory containing the
three input files as INPUTS. The command line below uses a relative
directory named inputs. Replace that argument with the actual directory.

```sh
sha256sum -c SHA256SUMS
python3 -I calculate.py inputs
python3 -I -O calculate.py inputs
```

With --emit after the directory, the regenerated JSON goes to standard
output. The default compares it byte for byte with predictions.json.
Input read errors and input hash mismatches give exit code 2. Other
verification failures give exit code 1. Python 3.9 or later suffices.
Only the standard library is needed.

The script first checks the two commitments. It checks its Keccak and
ABI encoding against the signed-byte example in CLAIMS.md using the
example's own purpose and verdict. For the three new calculations it
uses the work order purpose and each new verdict. The two domain labels
stay at v1. The record type is v2. No files are modified by the script.
