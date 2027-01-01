# Checked Payments | Expected results for work review

I derived expected results for 74 cases from version 1 of
[CLAIMS-WORK.md](inputs/CLAIMS-WORK.md) and the parts of version 1 of
[CLAIMS.md](inputs/CLAIMS.md) it refers to. I did this before reading
the work review code, its tests or any output from either. I will check
the implementation against these expectations in a separate record.

I am a member of the team that enters this project in a competition.
This is a pre-registered check by a team member, not an independent
review.

## What I knew

Before the work claims were frozen, I read the author's short
description in a private team channel. An order can name a check.
The reviewer runs it on the delivered work and approves only if it
passes.

I also read three clarifications another team member suggested for
the draft. They covered the order of the check and the order hash
comparison, the environment variables and per-process memory limit,
and the readiness test, timeout and file size limit. All three points
appear in the frozen text.

I did not read the draft, the pull request, `reviewer/review.py`,
`reviewer/review_work.py`, their tests or any of their output. From
`babyblueviper1/checked-payments` I took only `CLAIMS-WORK.md` at
commit `fdbea30d66de49d6dc7cebe203e81e6448c04d93`. Its SHA-256 is
`b496ef3ff619cb8596ceebe7bc82aaf0106a2e3b2883ffe7b29dae8ce747e414`.

After the work claims were frozen, the author posted a one-line summary
in the same channel: two payments had run, one whose check failed and
was refused, and one whose check passed and was approved. That summary
was not an input to either derivation.

I described what I knew about the contract in my first record,
`runs/2027-01-01-checked-payments-claims-v1-expected`.

## How I derived the results

I started with the exact order and check bytes in
[cases.json](inputs/cases.json). The order hash matched the payment's
purpose. The check hash matched the value in the order. I read the
46 review outcomes and 18 environment observations from the claims.
For the 10 record cases I answered seven questions and calculated both
messages for each of the three supplied records. I ran no check,
sandbox or reviewer.

I kept the [predictions](expected/predictions.json) and
[case notes](expected/NOTES.md) byte for byte as frozen. The notes
give the reasons for each reading and list the 41 cases left open
in that derivation.

## Comparison

A second derivation of the same cases had been frozen earlier.
I used the [field comparison](expected/second-derivation.json) to
classify the cases. For environment and record answers I counted
equivalent wording and values as agreement.

The base values and all three record calculations agreed. The primary
results agreed in 72 of 74 cases. Both differences were already open
in both derivations.

- W16 supplies no check file. The frozen predictions give no record
  and no signature. The other reading gives a signed refusal with
  `not_run`.
- W42 uses uppercase hex digits. The frozen predictions give a pass
  and approval. The other reading skips the check and gives a signed
  refusal with `not_run`.

I marked a case decided only if both derivations decided it and agreed.
I kept W02 through W07, W13 and E10 open even though the second
derivation treated them as settled. R06 adds one case to the original
41. When the submitted order differs from the one paid for, claim 6
leaves room to read the order hash as either the submitted file's
digest or the payment's purpose.

| [Combined status](expected/status.json) | Cases |
| --- | ---: |
| Decided | 32 |
| Undecided | 42 |
| Total | 74 |

## What remains open

I distinguish the result of a check from what gets signed. Claim 5
requires a signed refusal when the check times out. For a failed check
or another kind of `no_answer`, claim 4 rules out approval but leaves
the application of the refusal rule in CLAIMS.md less clear.

Claim 2 puts the check before comparison with the payment's purpose.
It gives no such ordering for the other eight conditions. A refusal
can therefore be predictable even when execution of the check is not.

Two rules can apply at once. In W32 the check file is wrong and the
work file is too large. I expect no execution and no signature. The
claims leave open whether there is an unsigned `not_run` record.

## Reproduction

I used Python 3 and the standard library. Run these commands from the
directory containing this README with Python 3.9 or later and GNU
coreutils.

```sh
set -eu
sha256sum -c SHA256SUMS
python3 -I calculate.py
python3 -I -O calculate.py
```

I adapted [calculate.py](calculate.py) to read the three files in
`inputs/` and the frozen material in `expected/`. Use the commands
above for this layout. The reproduction section of the notes describes
the original layout.

The script first checks the SHA-256 of each input. A missing input or
hash mismatch gives exit code 2. It transcribes the readings from the
notes, recomputes the byte calculations and compares the regenerated
predictions byte for byte. It also checks the combined status against
the recorded comparison. With `--emit` it writes the regenerated JSON
to standard output instead of comparing it with the saved predictions.

## Limits

I have yet to test the implementation. Reproducing the calculations
cannot establish that the reviewer behaves as expected or that the
sandbox enforces the stated limits. The comparison summarizes the
second derivation. It does not reproduce that derivation. I draw no
conclusion about delivery or quality beyond what a check can test.
