# AAC Evidence Bundle vectors outside composed/v1, own verifier (31 December 2026)

## Target

Issue 871 of action-state-group/agent-action-capsule
(https://github.com/action-state-group/agent-action-capsule/issues/871)
asks for an independent verifier of AAC Evidence Bundles, written from
the draft text and the published vectors only, and for a run record.
This is the record for the first part: the vector sets of
`vectors/bundle` outside `composed/v1`. The five `composed/v1` sets are
the second part and are not in this run.

The pin was settled in the issue:

- draft-mih-zhang-agent-disclosure-bundle-03, the text file at the pin,
  SHA-256 `9cf1e46de75929d8636a968b3bc94d0f82f4a25d08a8aab87a3c7e50988e1716`;
- vectors at `0d66bacb5af91290d0fcbf6045f46b14d8220ad3`, for every set and
  for the expected results of the top-level `vectors.json`;
- the 14 Bundles of the top-level `vectors.json`, published later as
  files, at `c17d1a19c5c2dbc0a12b05451dbd1f48fa1dde13`
  (`vectors/bundle/bundles`);
- as an addendum, the `strict` set at
  `c37f241b9d8cdd7e4d3acaeb807703b34dfa3008`, which adds four ML-DSA
  cases.

Two columns were also agreed there. The draft column scores what -03
defines. The README column scores the verdict (VALID, INCOMPLETE,
INVALID) and the strict claims, which `vectors/bundle/strict/README.md`
defines and the draft does not.

## Method

The verifier is CryptoGeekPT/disclosure-bundle-verifier at
`13e74137f036814a3cd06e752948125fd6ec52b8`
(https://github.com/CryptoGeekPT/disclosure-bundle-verifier/tree/13e74137f036814a3cd06e752948125fd6ec52b8).
Its README lists the texts it was written from and the reading it takes
where a text leaves a choice open. It is Python, standard library only.

The following is the author's statement, and the files here cannot
show it: the verifier was built from the texts and the vectors, and no
code of the action-state-group repositories was read, ported or
executed. What the files do show is in `out/run.sh`: for this run only
`vectors/bundle` and the -03 text are checked out of that repository,
and the tools read them as data.

The verifier does not implement the ML-DSA signature operation. It
reads the algorithm identifier, checks the lengths and selects the key,
and hands the signature check to a backend the caller gives. For the
addendum that backend is OpenSSL 3.5.5 (`openssl pkeyutl -verify`).
Before a case is compared with its ML-DSA expectation, the comparison
tool runs a control on the data of the set itself: two records that
differ only in the signature, where the one must come out authored and
the other invalid.

`out/run.sh` is the whole run. It fetches the verifier and the vector
data at the commits above, checks the tree of the verifier, the SHA-256
of the -03 text and every published `SHA256SUMS` file, and then runs the
verifier's tests, the two comparison tools and its probes. The two
comparison tools end with status 0 also when comparisons differ: the
result is in the printed counts.

Environment (`out/environment.txt`): Linux x86_64, Python 3.14.4,
OpenSSL 3.5.5, git 2.53.0.

## Run

Copy `out/run.sh` to a new, empty folder and run it there:

    bash run.sh

Run only that copy, not the one in this folder: the script works in
the folder it is in and writes `verifier/`, `aac/`, `data/` and `out/`
beside itself. `out/` here holds the files of the run of 31 December;
`out/SHA256SUMS` was written by that run.

## Result

### Published checksums

All 40 `SHA256SUMS` files under `vectors/bundle` at the three commits
were checked: 130 of 130 entries match
(`out/sha256sums-check.txt`).

### Tests

174 tests, all pass (`out/tests.txt`).

### Draft column, at the pin

1,607 of 1,647 comparisons are equal over the eight sets, and 67 of 68
over the 14 Bundle files (`out/draft-column.txt`; every compared row is
in `out/draft-column.json`).

| Set | Cases | Comparisons | Equal | Different |
|---|---|---|---|---|
| report-single-record.json | 3 | 15 | 14 | 1 |
| fragment | 7 | 12 | 12 | 0 |
| producer-key | 10 | 35 | 35 | 0 |
| certificate-mode | 9 | 116 | 116 | 0 |
| non-record-leaves | 26 | 358 | 357 | 1 |
| category-coverage | 36 | 176 | 174 | 2 |
| parent-log-witness | 36 | 60 | 60 | 0 |
| strict | 110 | 875 | 839 | 36 |
| vectors.json (Bundle files) | 14 | 68 | 67 | 1 |

The verdict, the strict claims, the record signature states, the
witnesses and the receipts are not compared in this column, because -03
does not define them. The tool counts them as not comparable. They are
compared in the README column below. Eleven entries of `strict` are
single record signatures with no Bundle and are compared there too.

The 41 comparisons that differ are in 15 cases. In the README column
the cases of groups A to D are equal to their expectations at all
levels.

**A. Strict Ed25519: 2 cases, 2 comparisons.**
`category-coverage/neg-signature-small-order-key` and
`category-coverage/neg-signature-identity-r` expect the category
coverage signature to fail. Both signatures verify under RFC 8032
without the strict conditions, and -03 does not ask for strict
verification of this signature, so the draft column reports a pass. The
issue agreed to report these two on a line of their own.

**B. A checkpoint that does not anchor the claims: 7 cases, 19
comparisons.**
`strict/incomplete-no-signed-checkpoint`,
`strict/incomplete-witness-on-unsigned-checkpoint`,
`strict/neg-checkpoint-field-missing`,
`strict/neg-checkpoint-signature-invalid`,
`strict/neg-checkpoint-cose-malformed`, `strict/neg-checkpoint-cose-null`
and `non-record-leaves/incomplete-unknown-leaf-type-unsigned-checkpoint`.
The checkpoint has no `cose`, or a `cose` that is null, is not base64url
or does not verify, or a JSON copy with no `log_id`. In six of the cases
the expectations give both interval coverage and per-record membership
as withheld (three cases) or failed (three). In the seventh, the
`non-record-leaves` case, only interval coverage differs: membership is
withheld on both sides, for the leaf of an unknown type. Where the
claims differ, the verifier keeps the result of the claim and labels it
`checkpoint_unverified`, as it reads Section 6 of -03: unless the
checkpoint signature or a Receipt over it is verified, and the signed
log identifier, MMR size and root equal the stated ones, a verifier
"MUST explicitly label those claims checkpoint_unverified". At the same
pin,
`pos-single-record-report` in `report-single-record.json` has a
checkpoint with no `cose` and expects both claims to pass with that
label, and the verifier agrees with it. So the sets at the pin read
this situation in two ways.

**C. A stated member that differs from the signed one: 3 cases, 15
comparisons.** `strict/neg-checkpoint-field-differs-from-signed`
(`timestamp`), `strict/neg-checkpoint-field-differs-in-type`
(`prev_size`) and `strict/neg-checkpoint-prev-root-null` (`prev_root`).
`cose` verifies, and `log_id`, `mmr_size` and `root` equal the signed
values. The expectations withhold both claims with
`checkpoint_unverified`. The verifier reports the checkpoint as failed
and leaves the two claims established with no label, as it reads
Section 6.4: "Interval coverage and per-record membership rest only on
log_id, mmr_size and root". The comparison of `checkpoint_authenticated`
differs in the same three cases: the verifier reports that the signature
verifies and reports the failed checkpoint apart.

**D. A record that appears twice: 1 case, 3 comparisons.**
`strict/neg-record-duplicate`. Section 3 says duplicate `capsule_id`
values are not permitted and names no claim for it. The verifier reports
it on the object (`duplicate_capsule_id`) and fails per-record
membership, because two records claim one position. The expectation
fails graph closure and the identity of the repeated record, and
passes membership.

**E. One finding code: 1 case, 1 comparison.**
`report-single-record.json/neg-checkpoint-root-mismatch`. Both claims
fail on both sides. The verifier also reports
`membership_record_missing`, a code -03 defines, which the expectation
does not list.

**F. A closure depth above 2^53 - 1: 1 Bundle file, 1 comparison.**
`neg-closure-depth-unsafe` expects graph closure to fail for a
`closure_depth` of 2^53. -03 states no safe-integer bound on that
member, and the verifier applies none. The tool prints this case on a
line of its own. For the 14 Bundle files, finding codes are compared
only where the expectation declares them; six are not compared for that
reason.

**Fragment codec.** All 233 Bundles compared (219 of the sets, 14
files) were encoded as Section 10 says and decoded again. 232 come back
as the same value with the same report. The one that does not is
`parent-log-witness/neg-leaf-size-float`: its `size` is written `4.0`,
and JCS writes that number as `4`.

### README column, at the pin

206 of 206 cases are equal to their expectations at all compared levels
(`out/readme-column-0d66bac.txt`): strict 99, certificate-mode 9,
non-record-leaves 26, category-coverage 36, parent-log-witness 36. The
11 single record signatures of `strict` are equal too.

### README column, ML-DSA addendum

209 of 209 cases are equal at all compared levels
(`out/readme-column-c37f241.txt`): the `strict` set has 102 cases here,
and 12 of 12 single record signatures are equal.

The control held: on `neg-mldsa-record-signature-altered`, OpenSSL was
asked twice for ML-DSA-65, accepted the original signature and refused
the altered one. That case was therefore compared with `expect`
(INVALID), not with `expect_without_mldsa`. In the vectors, the record
of that case is the same JSON value as the record of the other two
ML-DSA Bundle cases but for the signature, and the two signatures
differ in one octet, the last.

### Probes

229 of 229 hold at the pin and at the addendum commit
(`out/probes-0d66bac.txt`, `out/probes-c37f241.txt`). The probes are the
verifier's own: unchanged vector cases as controls and altered copies
of vector cases, each with what the verifier must then report. They are
not vectors and say nothing about any other implementation.

## What this run does not show

- **That the readings in groups B to F are the right ones.** They are
  this verifier's readings of -03, stated with the sentence each rests
  on. Where a set at the pin expects otherwise, the difference is listed
  above and not resolved here.
- **Anything about `composed/v1`.** Its five sets (121 cases at the pin)
  are the second part.
- **Anything about a later draft revision or a later vector commit.**
- **ML-DSA beyond one check.** The control and the altered case use
  ML-DSA-65. In the five sets at the addendum commit, four record
  signatures name an ML-DSA algorithm, all four ML-DSA-65 (`alg` -49);
  none names ML-DSA-87.

## Not checked

- Receipts and witnesses in the draft column: -03 defines neither their
  form nor which witnesses are trusted. They are checked in the README
  column.
- The draft column at the addendum commit. The ML-DSA cases are decided
  in the README column.
- Another machine or another Python version.

## Files

- `out/run.sh`: the run.
- `out/environment.txt`: date, system, program versions and the pins.
- `out/sha256sums-check.txt`: the published `SHA256SUMS` files, one line
  each.
- `out/tests.txt`: the test run.
- `out/draft-column.txt`, `out/draft-column.json`: the draft column, as
  counts and row by row.
- `out/readme-column-0d66bac.txt`, `.json`: the README column at the
  pin.
- `out/readme-column-c37f241.txt`, `.json`: the README column at the
  addendum commit.
- `out/probes-0d66bac.txt`, `.json` and `out/probes-c37f241.txt`,
  `.json`: the probes.
- `out/SHA256SUMS`: digests of the files in `out/`, written by the run.
- `SHA256SUMS`: digests of the files in this folder.
