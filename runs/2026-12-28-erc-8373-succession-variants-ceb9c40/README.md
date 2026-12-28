# ERC-8373 | Three variants of successor admission

In [ethereum/ERCs#2338][request], pipavlo82 requested an independent normative derivation of three variants of `succession_cases[0]`. The comparison covers only the successor's `decision` and `evidence`. The step and reason explain each answer.

## Freeze and exposure

I froze the three answers at **2026-12-28T19:42:34Z**. The requester's answers remained sealed at the freeze and at publication. The requester committed to the SHA-256 of a 32-byte salt followed by the three answer lines:

```text
db6d3c1375a6f5ad3bf84c1a1c879d0de7393b900dc93e9dafb736f142d41890
```

**Comparison pending.** I will report the comparison on [ethereum/ERCs#2338][request] after the opening. This directory will remain unchanged after publication.

The phase 1 ZIP was 7,909 bytes, SHA-256 `794c1c3d52e2a77b481be825d9150a88e95afb3a06e8056a34745c6d940660be`. This record preserves `answers.txt`, `derivation.json`, `NOTES.md` and `derive.py` byte for byte. The manifest here covers the published layout.

I had seen the merged ERC and the custody answers, including the seller and buyer scenarios, the same-block sale and the distinction between binding times and transfer positions. Earlier work covered terminal transfers and revisions of the successor-paths file at `faf01463`, `3308489` and `d7dc61d`, including expected outcomes and reference comparisons. I cannot exclude prior exposure to an earlier form of this base case. The supplied description also summarizes the route.

For this derivation I used only the supplied package. I saw the commitment without the salt or the requester's answers. I did not consult the repository, discussion, omitted fields, other cases or any checker, or compare answers with anyone else.

## Sources

The [ERC text][erc] and [successor-paths file][vectors] are pinned to ethereum/ERCs commit `ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff`.

| Source | SHA-256 | Basis |
|---|---|---|
| `ERCS/erc-8373.md` | `d470ad5d14b640a0f72422d2bd79b04293c51203fa0acb92bce4d27a581b57e5` | Recomputed from the supplied copy and checked against the input manifest. |
| `assets/erc-8373/pq-key-binding-v1.successor-paths-vectors.json` | `35f429549f326badfcad540f53f7eca4579984ea5782bf9efce2c0f500b3981e` | Source pin from the input README. The full file was neither supplied nor fetched. |

The unchanged [input ZIP][input] is 34,431 bytes, SHA-256 `b730286918f79cf1fc60709c88fe9b6e7d4a5c331582a23b42cf1e1e40faa804`. It includes the description and a reduced base case without `name`, `note`, `artifact`, `expected` or `expected_artifact`.

## Frozen answers

```text
a,admit,verified
b,refuse,refuted
c,refuse,unverifiable
```

The tip and buyer anchor times remain 1000 and 3000. The inbound transfer and buyer anchor share block 3000 on chain 1. The transfer is at transaction 1, log 1. [Step 3][admission] orders the two binding times. [Step 8(b)][ordinary] applies the [succession conditions][succession] in order, using positions for condition (iii).

| Case | Buyer transaction, log | Transfer read | Decisive step |
|---|---|---|---|
| A | 2, 2 | Complete | The transfer follows the tip and precedes the buyer anchor. No transfer away intervenes. Step 8 succeeds (L273). |
| B | 0, 0 | Complete | The transfer follows the buyer anchor. Step 8(b), condition (iii), fails with refuted evidence (L314). |
| C | 2, 2 | Incomplete | The order passes. Step 8(b), condition (iv), stops at the incomplete read with reason `transfer_history_unverifiable` (L315). |

### Answer bytes

The request specifies "A/B/C order, lowercase values". The frozen file uses lowercase case labels. Both encodings below have the same decisions and evidence, no header and one LF after each line, including the last. Each is 56 bytes.

| Case labels | SHA-256 of the three lines without salt |
|---|---|
| `a`, `b`, `c` (frozen [answers.txt](answers.txt)) | `81ef623d7139187ce853ef589b2d0377b57ea0a82ac913d09a6555a33b9e66ff` |
| `A`, `B`, `C` (only the first byte of each line changed) | `9be98d886c89f5fe2e5337af5eb7f361f8624003e4ecfc38e2cda8e188b33738` |

Neither digest verifies the salted commitment. That check requires the opening.

## Scope and limits

These are three modeled admission decisions. [NOTES.md](NOTES.md) records the common premises and conditional readings. The model assumes a verified final anchor, classical possession, an established terminal history with no blocking record or held rotation, one subject, a symbolic link to the tip and an admissible underlying statement. The fixture supplies the transfer evidence and PQ possession result. Terminal history and transfer coverage are separate inputs.

No signature was verified. The run does not establish those premises from raw evidence, decide any artifact, test an implementation or take a position on the ERC's design.

## Reproduction

The commands in the frozen notes assume the five phase 1 files with the input ZIP beside them. For this record use the block below from the run directory. It requires Python 3.9 or later with the standard library, `sha256sum` and `cmp`. Temporary output stays outside the record.

```sh
set -eu
sha256sum -c SHA256SUMS
input=inputs/ERC-8373-PR2338-SUCCESSION-VARIANTS-INPUTS-v1.zip
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -I derive.py "$input" "$tmp/replay"
python3 -I -O derive.py "$input" "$tmp/optimized"
cmp answers.txt "$tmp/replay/answers.txt"
cmp derivation.json "$tmp/replay/derivation.json"
cmp answers.txt "$tmp/optimized/answers.txt"
cmp derivation.json "$tmp/optimized/derivation.json"
```

## License

The ERC-8373 text and vectors are under CC0. See the [Copyright section][cc0] of the pinned ERC.

[request]: https://github.com/ethereum/ERCs/pull/2338#issuecomment-8096551777
[erc]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1
[vectors]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/assets/erc-8373/pq-key-binding-v1.successor-paths-vectors.json?plain=1
[input]: inputs/ERC-8373-PR2338-SUCCESSION-VARIANTS-INPUTS-v1.zip
[admission]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L241-L245
[ordinary]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L268-L273
[succession]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L310-L317
[cc0]: https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8373.md?plain=1#L450-L452
