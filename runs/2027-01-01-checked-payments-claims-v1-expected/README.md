# Checked Payments v1 | Expected results

I derived expected results for 130 cases from the claims alone, before
reading any project code, deployed bytecode or transactions. I will
compare these expectations with the implementation in a separate record.

I take part in this project as the person who checks it. I am not an
outside reviewer, and this record is not an independent review.

## What I knew

Before the claims were frozen, I saw the author's description of the
project in a private channel. It covered verification of an ML-DSA-65
signature by a precompile, a worked example and the timing rule.

Before the freeze, I read and ran the `trade-binding` example and the
payment verifier in the same author's public `invinoveritas` repository.
To understand the project description, I also read the public material
there on the "receipt-first" payment flow. I had not seen the Checked
Payments contract or its reviewer code.

The author froze version 1 of the claims at 2026-12-31 20:00 UTC. After
that freeze I learned the contract address, the block number and that
two test payments exist.
I also read another team member's short report on those payments: the
amounts, that one was paid and the other refunded shortly after expiry,
and that the deployed bytecode matched a rebuild from source.
I have not opened the contract, the bytecode, the transactions, a block
explorer or the project repository. I used the contract address only as
a field value in D03.

## How I derived and classified the results

I used [CLAIMS.md](inputs/CLAIMS.md) for the rules and
[cases.json](inputs/cases.json) for the inputs. I first recalculated
both worked examples, including the public key digest. Both matched. I
then calculated the digests, selectors, topics and record bytes. I read
the call outcomes, reviewer decisions and invariants from the text.
Where a rule left a choice open, I recorded a preferred reading and an
alternative.

I preserved [predictions.json](expected/predictions.json) and
[NOTES.md](expected/NOTES.md) byte for byte. The notes give the
reasoning for each case. The 45 undecided flags in the predictions
belong to that derivation alone.

A second derivation had been frozen earlier. The two sets of results
were compared field by field. I recorded the
[comparison](expected/second-derivation.json) separately so that the
original predictions would stay intact.

- All calculated values agreed across the 41 D, S and J cases.
- The primary results agreed in 128 of 130 cases. In V15 both readings
  require refusal, but only one names the failed check. In I03 the
  second reading initially treated the three transitions as exhaustive.
  After comparison, the narrower reading already in the frozen
  predictions stands.
- Six further cases had the same preferred result but were marked
  undecided only in the second derivation. They cover out-of-format
  record values (J07, J11), hold restrictions (H07, H08) and missing
  order members (V11, V13).

I classified a case as decided only when both derivations decided it and
agreed. I kept V15 and I03 undecided. Both were already among the 45, so
the six additional cases bring the total to 51.

| Combined status | Cases |
| --- | ---: |
| Decided | 79 |
| Undecided | 51 |
| Total | 130 |

I use [status.json](expected/status.json) for the combined
classification. An undecided case can still have a definite outcome. For
example, a call may have to fail even when the claims give no name for
the error.

## How to reproduce the record

I tested these commands with Python 3.12 and GNU coreutils. Run them
from the directory containing this README. The reproduction section in
the frozen notes describes the earlier script. The commands here apply
to the script included in this record.

```sh
set -eu
sha256sum -c SHA256SUMS
python3 -I calculate.py
python3 -I -O calculate.py
```

I check the two input hashes before parsing either file. A missing or
changed input gives exit code 2. I use the Keccak-256 implementation in
[calculate.py](calculate.py). If the installed cryptography package
supports seeded ML-DSA-65, the script checks the public key and its
digest. Otherwise it reports that reviewerKey was not recalculated and
uses the value in the claims.

The script recomputes the byte calculations, transcribes the judgments
from the notes, and compares the regenerated JSON byte for byte with the
frozen file. It also checks the combined classifications and counts
against the recorded comparison. With `--emit` it writes the regenerated
JSON to standard output after the checks pass.

## Limits

I have recorded expectations only. Reproducing the JSON checks the
calculations and transcription. It cannot establish that my reading of
the claims is correct. The comparison file summarizes the second
derivation. It does not contain a second complete set of predictions.
I have yet to test the contract or reviewer against these cases. I draw
no conclusion here about either test payment, delivery of an order or
the security of the implementation.
