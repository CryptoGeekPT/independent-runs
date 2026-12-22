#!/usr/bin/env python3
"""Checks a depth reading of one Bitcoin block taken from the operator's own node.

Standard library only.

Usage:
    python3 -I check_depth.py <node-reading.txt> <node-headers.txt of an earlier run> <report.txt>

<node-reading.txt> has one "name value" pair per line, written from the node:
    read_at_utc, block_height, block_hash, block_header, block_confirmations,
    tip_hash, tip_height, tip_header
<node-headers.txt> has lines "<height> <block hash> <raw 80-byte header hex>".

The report is written by this script with LF line endings.
"""
import datetime as dt
import hashlib
import sys

OUT = []
FAILS = 0


def say(line=""):
    OUT.append(line)


def check(name, ok, detail=""):
    global FAILS
    if not ok:
        FAILS += 1
    say(("PASS " if ok else "FAIL ") + name + ((" : " + detail) if detail else ""))


def header_fields(raw):
    bits = int.from_bytes(raw[72:76], "little")
    return {
        "hash": hashlib.sha256(hashlib.sha256(raw).digest()).digest()[::-1].hex(),
        "prev": raw[4:36][::-1].hex(),
        "time": int.from_bytes(raw[68:72], "little"),
        "target": (bits & 0xffffff) << (8 * ((bits >> 24) - 3)),
    }


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def file_line(path):
    b = open(path, "rb").read()
    return "%s %d bytes sha256 %s" % (path.replace("\\", "/").split("/")[-1], len(b), hashlib.sha256(b).hexdigest())


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    r = {}
    for line in open(sys.argv[1], encoding="ascii"):
        if line.strip():
            k, v = line.split(None, 1)
            r[k] = v.strip()
    height, tip_height = int(r["block_height"]), int(r["tip_height"])
    conf = int(r["block_confirmations"])

    say("Depth of Bitcoin block %d, read from the operator's own node" % height)
    say("")
    say("Inputs")
    say("  " + file_line(sys.argv[1]))
    say("  " + file_line(sys.argv[2]))
    say("")
    say("Reading taken at %s" % r["read_at_utc"])
    say("")

    raw = bytes.fromhex(r["block_header"])
    f = header_fields(raw)
    check("block %d: header is 80 bytes and hashes to the block hash" % height,
          len(raw) == 80 and f["hash"] == r["block_hash"], r["block_hash"])
    check("block %d: the hash meets the header's own target" % height, int(f["hash"], 16) <= f["target"])
    say("  header time %d (%s)" % (f["time"], iso(f["time"])))

    earlier = None
    for line in open(sys.argv[2], encoding="ascii"):
        p = line.split()
        if len(p) == 3 and int(p[0]) == height:
            earlier = p
    check("block %d: same hash and header bytes as in the earlier run" % height,
          earlier is not None and earlier[1] == r["block_hash"] and earlier[2] == r["block_header"])

    traw = bytes.fromhex(r["tip_header"])
    tf = header_fields(traw)
    check("tip %d: header is 80 bytes and hashes to the tip hash" % tip_height,
          len(traw) == 80 and tf["hash"] == r["tip_hash"], r["tip_hash"])
    check("tip %d: the hash meets the header's own target" % tip_height, int(tf["hash"], 16) <= tf["target"])
    say("  header time %d (%s)" % (tf["time"], iso(tf["time"])))

    check("confirmations reported by the node equal tip height - block height + 1",
          conf == tip_height - height + 1, "%d = %d - %d + 1" % (conf, tip_height, height))
    say("")
    say("Depth: %d confirmations at tip height %d." % (conf, tip_height))
    say("That block %d is at this height in the node's active chain, and that the tip descends" % height)
    say("from it, are the node's statements (getblockhash by height, confirmations).")
    say("")
    say("Summary: %d checks failed." % FAILS)
    with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as fo:
        fo.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
