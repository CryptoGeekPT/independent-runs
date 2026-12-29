# ERC-8404 ordered observations: capture and comparison

These tools compare two adapters with 66 predictions from a frozen
independent normative derivation. They do not derive new predictions.

## Usage

Use Python 3.9 or later with its standard library. The capture step also
needs Git and Bun on PATH. Start in the extracted tools directory. The
example assumes a clean checkout named `checkout`, the extracted input
directory containing its SHA256SUMS, and an extracted directory named
`phase1` containing predictions.json. Keep these beside the tools directory.
Use a new output directory for each capture.

```sh
set -e
sha256sum -c SHA256SUMS
checkout=../checkout
inputs=../ERC-8404-PR22-1EFB7B4-REVIEW-INPUTS-v1
predictions=../phase1
out=../observations
python3 -I run_adapters.py "$checkout" "$inputs" "$predictions" "$out"
python3 -I compare.py "$predictions" "$out"
```

The comparator can be rerun on an existing capture. It needs only the
predictions directory and the output directory. It replaces comparison.json
after processing the case list. A failed initialization produces no new
comparison. Check the exit code before using an earlier file.

## Capture

The checkout is pipavlo82/recomputable-verification-receipts at
`1efb7b40c8283ca3810de03438df1db100c8700e`. The runner checks HEAD and
empty output from `git status --porcelain`. It pins the input SHA256SUMS
to `58c039f38cb80b755f4c7666043744141cf40f274eac4e2e3b35b555df399147`,
checks all 13 listed files and compares the six supplied package files
byte for byte with the checkout. Both tools pin predictions.json to
`a32d5c72283fb8ae856766f7c1a0d823f2f13295dcbf670c08299fdae7cf8f04`.
The runner uses predictions only to check identity and case order.

The package comparison uses a single temporary snapshot of the checkout
package, including vectors.json. Keep the checkout unchanged during capture.
For every case in cases.json order, each adapter gets a separate temporary
copy of the checked snapshot and a fresh copy of
examples/alpha.json. The runner applies the operations in list order.
It writes the edited input as UTF-8 JSON. Package edits preserve raw bytes
outside the requested change. The working directory is temporary and is
removed after each invocation. With D equal to the checkout directory
conformance/erc8404-1325d22d, the commands are:

```text
<current Python> -I -B -S <D>/adapter.py --verify <input> --package <pkg>
bun <D>/adapter.ts --verify <input> --package <pkg>
```

The timeout is 120 seconds per invocation. Files in the output directory:

- `observed/<id>.py.json` and `observed/<id>.ts.json` contain exact stdout.
  There is no decoding, newline conversion, redaction or added LF.
- `observed/runs.json` records commit, Python version as list(sys.version_info),
  Bun version from bun --version, input and prediction pins and ordered runs.
  For each id, py and ts record exitCode, timedOut, stdoutSha256,
  stdoutBytes and stderrBytes. No stderr text, command paths, host identity
  or timestamps are logged. The raw streams are adapter-controlled.
- A timeout retains available partial bytes, sets timedOut to true and
  exitCode to null, and allows the remaining captures to finish.
  Capture returns 2 on timeout, setup or execution error, otherwise 0.
  Numeric adapter exit codes are recorded separately. The observation
  contract does not assign dispositions to process exit codes. A nonzero
  code alone does not discard a report. Inspect any such codes in runs.json.

## Mapping and comparison

The input report-contract.json defines rvr.ordered.observation version 1,
SHA-256 `4ab71003386571e9cdc5b1cdf2e9010f7fc63b5f6df68c4e6478643e3a5be05d`.
Its fields rule refers to ERC-8404 at 1325d22d, lines 436-452.
The comparator embeds the contract's diagnostics table. The envelope
below was observed in reports from both adapters. The contract lists the
semantic fields without specifying this nesting.

Both diagnostic and observation must be top-level JSON objects. The
diagnostic object must contain exactly step and reason. Projection ignores
other top-level members, including canonicalResultBase64, and other members
of observation, including originalValidationScope. JSON framing checks
still apply throughout the report. The observed streams have no final LF.
The comparator never adds or removes bytes for the equality check.

| Prediction | Source in each report |
| --- | --- |
| step | diagnostic.step as a string |
| reason | diagnostic.reason as a string |
| evaluationPerformed | observation.evaluationPerformed as a JSON Boolean |
| disposition | Exactly one of the three observation arms below |

| Arm | Permitted values |
| --- | --- |
| observation.admissionDisposition | GATE_REJECTED |
| observation.recomputationStatus | CANNOT_RECOMPUTE, DIVERGED, REPRODUCED |
| observation.localEvaluatorFailure | EVALUATION_FAILED |

The comparator checks pins, ordered run IDs, stdout lengths and hashes,
UTF-8 JSON framing, the four fields and permitted diagnostic combinations.
It rejects duplicate decoded keys, numbers, BOMs and lone surrogates.
It compares the reported Boolean directly, without inferring invocation
from a step. Each frozen alternative specifies three fields and inherits
the preferred evaluationPerformed value.

The output comparison.json and terminal lines distinguish each adapter's
four-field match from exact equality of the two stdout byte strings.
Alternative matches count separately. A null alternative match means no
alternative applies or no projection could be extracted. The last line
summarizes the counts. Structural errors take priority over differences.

| Exit | Meaning for compare.py |
| --- | --- |
| 0 | Both projections match the preferred reading and both streams are identical in every case. |
| 1 | At least one projection differs, including an alternative match, or the streams differ. |
| 2 | Structural or execution error, including a failed pin, incomplete capture, timeout or malformed projection. |

This is a four-field comparison and a raw stream equality check. It does
not authenticate comparison contexts, validate unexamined report fields,
check canonical result contents or issue a report-contract comparison
verdict under ERC-8404 lines 462-466. The independent predictions remain
unchanged.
