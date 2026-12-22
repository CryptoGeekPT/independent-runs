# Depth of Bitcoin block 979731, read from an own node (22 December 2026)

## Target

Block 979731 is the block that anchors the entry checked in the run of
21 December,
[2026-12-21-as-of-t-sebbi-entry-0e84311f-corrected](../2026-12-21-as-of-t-sebbi-entry-0e84311f-corrected/).
That run read the block's header from the operator's own node but did
not record how deep the block was. On 22 December 2026 a comment in
ietf-wg-scitt/examples#9 noted that the examples note states no
confirmation depth. This folder records the depth as the node gives it.

## Readings

Two readings were taken from the same node on 22 December 2026.

The first is the one quoted in #9. It was read on the terminal at
2026-12-22T19:54:15Z and is transcribed here, not written by the node
to a file:

    getblockhash 979731   000000000000000000016369adcafa064c0dc61f234896d5f0c4edf88a3f17f7
    getblockcount         981216
    confirmations         1486
    header time           1797030497

981216 - 979731 + 1 = 1486.

The second was written straight to `node-reading.txt` by the node
commands, a few minutes later, so that the reading exists as a file:

    getbestblockhash
    getblockhash 979731
    getblockheader <block hash> false
    getblockheader <block hash>          (confirmations)
    getblockheader <tip hash>            (height)
    getblockheader <tip hash> false

## Check

    python3 -I check_depth.py node-reading.txt ../2026-12-21-as-of-t-sebbi-entry-0e84311f-corrected/inputs/node-headers.txt report.txt

`check_depth.py` uses the Python standard library only. It recomputes
the block hash and the tip hash from the raw headers, checks each
against its own target, checks that the header of block 979731 is byte
for byte the one used in the run of 21 December, and checks that the
confirmations the node reports equal tip height - block height + 1.
`report.txt` has the result and the numbers of the second reading. It
is written by the script with LF line endings.

## What this shows, and what it does not

- It shows what the operator's node held at the time of each reading:
  block 979731 at that height in its active chain, with that many
  blocks at and above it.
- That the block is at that height in the active chain, and that the
  tip descends from it, are the node's statements. Two headers do not
  prove it to a third party. Anyone with a full node can repeat the
  reading.
- Depth is a property of the moment of reading. The numbers here are
  for 22 December 2026, eleven days after the block.

## Files

- `node-reading.txt`: the second reading, as written from the node.
- `check_depth.py`: the check.
- `report.txt`: its output.
- `SHA256SUMS`: digests of the files in this folder.
