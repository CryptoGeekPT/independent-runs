# ERC-8373 revocation boundaries

## Target

Repository: https://github.com/ethereum/ERCs

Commit: `b9ec1192453f5d18b9ad9b45b4e04824dac17de4`

Input files, as stored in that commit:

| File | Bytes | SHA-256 | Git blob ID |
| --- | ---: | --- | --- |
| `ERCS/erc-8373.md` | 47555 | `5df1ab58cc4cf8244258dc57640215573e9ab39840846a6c77224818c6a4c0de` | `0b765af04a7192bf2458dc23c5fcb15c06ac8859` |
| `assets/erc-8373/pq-key-binding-v0.cutoff-vectors.json` | 5128 | `a2d849ef496eca87ae04090fae8668585d4cafdc6cacc565684c08d81ab75172` | `1e169806582245efff31cc5d99a8a3c405beadc0` |
| `assets/erc-8373/pq-key-binding-v0.rotation-vectors.json` | 4472 | `32c0ff64b31da1a372ebb43ab748c5c457b0f220e341474a5ead5f959991b310` | `bfe8864515d8b0dbf5631b78ea8ef7577365320a` |
| `assets/erc-8373/pq-key-binding-v0.revocation-vectors.json` | 4108 | `54cacb2dcf64ea08008a74bcb473f73e20df0f57d0abff847e203cb90ee83e2e` | `9e33c0d52727c75ac56ff7b71fad5bc83660561a` |
| `assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json` | 31321 | `a09c65f22775c5bbd8cc06ae34bc5bb2dc07e8e3be3f6c1f6a5ef5f81f0d7275` | `9b9ada6e5f596e3de0ac8ae73f2017794ce0a4d1` |
| `assets/erc-8373/pq-key-binding-v1.rotation-vectors.json` | 5686 | `7221aaa34c4b294f45e02d454ca9d0215cdc64c88a3fa6b92ed23ae21154305c` | `37d15f9dc519ecb07b333264480a9e0d3f3e06c6` |
| `assets/erc-8373/pq-key-binding-v1.revocation-vectors.json` | 5282 | `93ba4aa23aa30d46ced33832625eb7069ec34112497e275fa5fdfcc9a9f490f7` | `1bbf648b7f4deddca94d24c1868f9e1d5c8577bf` |

## Method

Read every case in the six v0 and v1 cutoff, rotation and revocation vector
files. Use case-level bindings when present, otherwise the file-level
bindings. Use case-level revocations when present, otherwise file-level
revocations (or none if absent). An explicit empty list overrides inherited
revocations. A null chain is unavailable, not an empty or inherited chain.
For each revoked binding in each case, compute the activation boundary
`B = max(binding_anchor_time, activated_at)`, using the anchor if activation
is absent. Compute `R` as the earliest supplied revocation anchor: the
binding's `revoked_at` slot and any additional record naming its
`content_address`. This follows the boundary definition at line 149.
Count binding/case occurrences, not distinct bindings or revocation records.
Case and binding positions in the output are one-based.

The script uses only the Python standard library and does not access the
network. It checks all seven inputs by size, SHA-256 and Git blob ID before
counting. The counts are computed from the vector inputs, not their expected
verdicts. No expected count is hardcoded in the script.

## Run

With Python 3, from this run directory:

```sh
git clone -c core.autocrlf=false https://github.com/ethereum/ERCs.git
git -C ERCs checkout --detach b9ec1192453f5d18b9ad9b45b4e04824dac17de4
python3 -I reproduce.py ERCs > output.txt
sha256sum -c SHA256SUMS
```

The clone requires network access; the script itself does not. Checkout
must preserve the original bytes (e.g. `core.autocrlf=false`). The recorded
run used the original blobs at the pinned paths in a local directory, without
a network connection. A mismatch or unsupported input exits 2; a completed
count exits 0 regardless of its values.

## Result

| Vector file | Cases | Cases with revocation | R > B | R = B | R < B |
| --- | ---: | ---: | ---: | ---: | ---: |
| v0 cutoff | 8 | 2 | 2 | 0 | 0 |
| v0 rotation | 7 | 0 | 0 | 0 | 0 |
| v0 revocation | 6 | 6 | 6 | 0 | 0 |
| v1 cutoff | 41 | 10 | 10 | 0 | 0 |
| v1 rotation | 7 | 0 | 0 | 0 | 0 |
| v1 revocation | 6 | 6 | 6 | 0 | 0 |
| Combined (not deduplicated) | 75 | 24 | 24 | 0 | 0 |

The two later explicit revocation records in v1 cases 38 and 39 do not
change R: the earliest anchor is 20, and B is 10 in both cases.

Line 153 of `ERCS/erc-8373.md` states that an artifact resolves to exactly
one state and specifies `R >= B` for the non-pre-baseline states when a
revocation exists. Line 155 defines `pre_baseline` by `t < B`; line 157
places `t >= R` on the revoked side, subject to successor eligibility;
line 159 states mutual exclusivity and includes the revocation boundary
on the revoked side. The six vector files do not exercise equality or
revocation before activation. This count supports the coverage observation
in Ethereum Magicians post #45 (topic 29225).

The recorded run exits 0.

## Not checked

This is a coverage count, not a full admission checker or an implementation
of authority resolution. It does not validate signatures, revocation
authentication, anchor proofs, chain admission, or expected artifact
verdicts. It does not determine the normative disposition of R < B.
Recovery and other vector files are
outside the scope of this run. No current upstream state is assessed.

## Files

- `reproduce.py`: the local count.
- `output.txt`: the recorded output.
- `SHA256SUMS`: SHA-256 hashes of the README, script and output.
