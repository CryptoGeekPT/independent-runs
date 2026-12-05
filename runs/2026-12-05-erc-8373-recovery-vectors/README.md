# ERC-8373 recovery vectors

## Target

Repository: https://github.com/ethereum/ERCs

Commit: `b9ec1192453f5d18b9ad9b45b4e04824dac17de4`

Input files under `assets/erc-8373/`, as stored in that commit:

| File | Bytes | SHA-256 | Git blob ID |
| --- | ---: | --- | --- |
| `recovery-commitment-vectors.json` | 55326 | `4587abfefd26870f67b735066bcc6007bbb904fb86ef97d009ab1993939ec433` | `40f973f392bb662d0ded3de7fb03085df298dd56` |
| `pq-key-binding-v1.canonicalization.json` | 3217 | `976727835e83b001513b7d724140f9cb38b90948f5c14b710b556ac2a4a03d50` | `440e23451ce7fcb03192c811c918d99356cd50c1` |
| `pq-key-binding-v1.canonicalization-vectors.json` | 77970 | `8f1c1d4fd999d5170d74fb8fe29a4b1aacc705b939bbba379b73604fac0add39` | `b1b8c1c86e255f721beb3d0989379055ed583534` |

## Method

The script reads three local JSON files and checks their Git blob IDs,
ML-DSA-65 key lengths in fleet and case leaves, published expectations,
canonicalization verdicts and recovery case indices. It uses only the
Python standard library and does not access the network.

## Run

With Python 3, from this run directory:

```sh
git clone -c core.autocrlf=false https://github.com/ethereum/ERCs.git
git -C ERCs checkout b9ec1192453f5d18b9ad9b45b4e04824dac17de4
python3 -I reproduce.py ERCs > output.txt
sha256sum -c SHA256SUMS
```

A clone that converts LF to CRLF changes the affected blob IDs; the script warns.
The script continues on different blobs and exits 0 after a completed check,
whether or not discrepancies are found. Unreadable inputs or an unsupported
asset structure exit 2.

## Result

1. All five fleet leaves and all 25 decodable case leaves have 128 hex
   digits in `pq_pubkey`, instead of 3904 for ML-DSA-65. Case rc_05 has no
   proof, and rc_11 is not JSON. Cases rc_01 through rc_04 and rc_27 expect
   `verified`. Cases rc_21 through rc_24 expect `refuted` with reason
   `committed_fields`. The member format check at (7)(d) precedes (7)(h),
   so this is one defect affecting nine published expectations. See lines
   58, 215 and 217 of `ERCS/erc-8373.md` at the target commit.
2. The canonicalization `verdicts` array omits `reject:unsupported_shape`,
   although the admission text names it and eight vectors expect it. See
   lines 73 and 77 of the ERC.
3. The note for rc_02 describes the last leaf of a five-leaf tree, but
   its index is 1. Case rc_01 exercises the rightmost leaf, index 4.

Three of three observations reproduced: one vector defect and two editorial
points. The recorded run exits 0.

## Not checked

This is not a full admission checker. It does not verify signatures,
Merkle paths or anchor evidence. The length check alone does not establish
that a key is valid.

## Files

- `reproduce.py`: the local checks.
- `output.txt`: the recorded output.
- `SHA256SUMS`: SHA-256 hashes of the README, script and output.
