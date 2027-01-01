# What the reviewer for work claims (version 1)

This list is separate from [`CLAIMS.md`](CLAIMS.md), which stays frozen as version 1. The contract is the same and unchanged. What is new is a second kind of review, in [`reviewer/review_work.py`](reviewer/review_work.py), for orders whose work a program can judge.

## The order

The order has one more member, fixed before payment like the rest of the file:

`"work_check": {"python_sha256": "0x..."}`

It is the sha256 of a Python 3 file, the check. The order's own sha256 is the payment's `purpose`, so neither side can change the check after the money is held.

## What is claimed

1. It approves only if all nine checks of `CLAIMS.md` number 12 pass, the check file is the one the order names, and the delivered file passes it.
2. A check file that the order file doesn't name is never run. The check runs before the order file is compared with the payment's `purpose`, so a check can run for an order file that isn't the payment's. That never gives an approval: the comparison is one of the nine checks.
3. The check runs as `python3 -I check.py work` with no network, only the environment variables `PATH`, `PWD` and `LC_CTYPE` (the sandbox sets the second, Python the third), and read-only copies of the two files. It sees none of the reviewer's own files or keys. It has 60 seconds, and each of its processes has at most 1 GiB of memory.
4. Exit code 0 is a pass and 10 is a fail. Anything else, such as a crash, a timeout or another code, is no answer. Only a pass can be approved.
5. Before the check, the sandbox runs a one-line test program. If that fails or takes more than 60 seconds, the check doesn't run and nothing is signed. If the check itself runs out of time, that is `no_answer`, and the reviewer signs a refusal. If the check file or the delivered file is larger than 5 MB (5,000,000 bytes), nothing runs and nothing is signed.
6. The record has the type `CheckedPayments.verdict.v2` and names the sha256 of the order, the check and the work, and the result: `passed`, `failed`, `no_answer` or `not_run`. Its digest and both signed messages are made as in `CLAIMS.md`.

## Not claimed

- That the work is good beyond what the check tests. The buyer chooses the check.
- That a seller can't write work for the check alone. The seller can read the check, so fixed test cases can be answered by heart. A check that makes up new cases each time is harder to fool.
- That a check is well written. One that runs the delivered code inside its own process can be ended by that code with a 0. The example runs it in a process of its own.
- That the buyer received the file. The record names its sha256, so the buyer can compare.
- That work which needs judgment is covered: a report, a design, a translation. Those orders still get the first kind of review, which does not look at the work.
- That the sandbox has been audited.

An order that names a `work_check` must be reviewed with `review_work.py`. `review.py` does not look at that member.
