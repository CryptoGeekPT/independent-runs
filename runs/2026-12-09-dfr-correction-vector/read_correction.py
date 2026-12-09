"""Independent reading of conformance/correction-vectors.json of the
Data Fidelity Register specification, against the two releases of the
live register that the vector is drawn from.

Standard library only. All inputs are read as data; nothing from the
specification repository or from the reference verifier is executed.
The reader does no network access: the two releases are fetched
beforehand and given as local folders, each holding release.json and
ledger.json.

Usage:
  python3 -I read_correction.py CORRECTION_VECTORS.json MERKLE_VECTORS.json \
      BEFORE_DIR AFTER_DIR [OUTPUT.txt]

With a last argument the same text is also written to that file with
LF line endings, so that the output is byte-identical on any system.
"""
import hashlib
import json
import os
import re
import sys

PINNED_VECTOR_SHA256 = "b75181ec863c41a2a21881877625c12eaa05dc2ca49e84732d5478959d86528f"
SIX = ("context", "label", "source_url", "time_period", "unit", "value")
SEAL_RE = re.compile(r"^[0-9a-f]{64}$")

LINES = []
RESULTS = []


def say(s=""):
    LINES.append(s)


def check(ok, name, detail=""):
    ok = bool(ok)
    RESULTS.append(ok)
    say("%s  %s%s" % ("PASS" if ok else "FAIL", name, "  [%s]" % detail if detail else ""))
    return ok


def sha(b):
    return hashlib.sha256(b).hexdigest()


def seal_of(entry):
    """SHA-256 over the six fields: keys in alphabetical order, compact
    separators, raw UTF-8, literal null."""
    six = {k: entry[k] for k in SIX}
    text = json.dumps(six, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha(text.encode("utf-8"))


def mth(leaves):
    """RFC 6962 Section 2.1 Merkle Tree Hash over a list of byte strings."""
    n = len(leaves)
    if n == 0:
        return hashlib.sha256(b"").digest()
    if n == 1:
        return hashlib.sha256(b"\x00" + leaves[0]).digest()
    k = 1
    while k * 2 < n:
        k *= 2
    return hashlib.sha256(b"\x01" + mth(leaves[:k]) + mth(leaves[k:])).digest()


def commitment(seals):
    """Root over the seals as lowercase hex strings, sorted byte-wise,
    duplicates kept; each leaf input is the 64-character string."""
    return mth([s.encode("ascii") for s in sorted(seals)]).hex()


def rows_with_spans(raw):
    """The entries of a JSON array together with the bytes each one
    occupies in the file as served."""
    text = raw.decode("utf-8")
    dec = json.JSONDecoder()
    i = text.index("[") + 1
    out = []
    while True:
        while text[i] in " \t\r\n,":
            i += 1
        if text[i] == "]":
            return out
        obj, j = dec.raw_decode(text, i)
        out.append((obj, text[i:j].encode("utf-8")))
        i = j


def one_inserted_char(old, new):
    if len(new) != len(old) + 1:
        return False
    return any(new[:i] + new[i + 1:] == old for i in range(len(new)))


def read_release(tag, folder, want):
    """Reads one release from a local folder. Returns its seals and
    rows, or None if it cannot be read."""
    say()
    say("== release %s (%s)" % (want["release_id"], tag))
    rel_raw = open(os.path.join(folder, "release.json"), "rb").read()
    led_raw = open(os.path.join(folder, "ledger.json"), "rb").read()
    say("      release.json: %d bytes, sha256 %s" % (len(rel_raw), sha(rel_raw)))
    say("      ledger.json:  %d bytes, sha256 %s" % (len(led_raw), sha(led_raw)))
    rel = json.loads(rel_raw.decode("utf-8"))
    check(rel.get("release_id") == want["release_id"], "release.json carries the release id of the vector")
    check(rel.get("row_count") == want["row_count"], "row count is the one in the vector",
          "%r" % rel.get("row_count"))
    check(rel.get("release_commitment") == want["release_commitment"],
          "release.json carries the commitment given in the vector")
    check((rel.get("file_hashes") or {}).get("ledger.json") == sha(led_raw),
          "ledger.json has the SHA-256 that release.json lists for it")
    rows = rows_with_spans(led_raw)
    check(len(rows) == rel.get("row_count"), "ledger.json has row_count entries", "%d" % len(rows))
    shaped = [r for r, _ in rows if isinstance(r, dict) and all(k in r for k in SIX)
              and isinstance(r.get("seal"), str) and SEAL_RE.match(r["seal"])]
    check(len(shaped) == len(rows), "every entry has the six sealed fields and a seal of 64 lowercase hex characters",
          "%d of %d" % (len(shaped), len(rows)))
    if len(shaped) != len(rows):
        return None
    bad = [r for r, _ in rows if seal_of(r) != r["seal"]]
    check(not bad, "every seal recomputes from the six fields of its entry",
          "%d of %d recompute" % (len(rows) - len(bad), len(rows)))
    seals = [r["seal"] for r, _ in rows]
    say("      distinct seals: %d of %d" % (len(set(seals)), len(seals)))
    root = commitment(seals)
    check(root == rel.get("release_commitment"), "RFC 6962 root over the sorted seals equals release_commitment",
          root)
    return {"rel": rel, "rows": rows, "seals": seals, "root": root}


def main(argv):
    vec_path, merkle_path, before_dir, after_dir = argv[1:5]
    out_path = argv[5] if len(argv) > 5 else None

    say("== the vector file")
    raw = open(vec_path, "rb").read()
    say("      %d bytes, sha256 %s" % (len(raw), sha(raw)))
    check(sha(raw) == PINNED_VECTOR_SHA256, "vector file digest is the one this reader was written for")
    v = json.loads(raw.decode("utf-8"))
    b, a, exp = v["before"], v["after"], v["expectations"]
    old_seal, new_seal = b["seal"], a["seal"]
    check(seal_of(b["entry"]) == old_seal, "seal of the entry before the correction recomputes from its six fields")
    check(seal_of(a["entry"]) == new_seal, "seal of the entry after the correction recomputes from its six fields")
    diff = [k for k in SIX if b["entry"][k] != a["entry"][k]]
    check(diff == ["source_url"] == [v["changed_field"]], "the two forms differ in source_url and in nothing else")
    check(one_inserted_char(b["entry"]["source_url"], a["entry"]["source_url"]),
          "the corrected source_url is the old one with one character added")
    check(a["previous_release_commitment"] == b["release_commitment"],
          "in the vector the successor names its predecessor by the predecessor's commitment")

    say()
    say("== own RFC 6962 code against the Merkle vectors of the same repository")
    mraw = open(merkle_path, "rb").read()
    say("      %d bytes, sha256 %s" % (len(mraw), sha(mraw)))
    mv = json.loads(mraw.decode("utf-8"))["vectors"]
    okv = [x for x in mv if commitment(x["leaves_input_order"]) == x["root"]]
    check(len(mv) >= 9 and len(okv) == len(mv), "all Merkle vectors reproduce from their leaves in input order",
          "%d of %d" % (len(okv), len(mv)))

    try:
        B = read_release("before", before_dir, b)
    except Exception as e:  # unreadable input is a failed check, not a crash
        B = None
        check(False, "release before the correction can be read", repr(e))
    try:
        A = read_release("after", after_dir, a)
    except Exception as e:
        A = None
        check(False, "release after the correction can be read", repr(e))
    if A is not None:
        check(A["rel"].get("previous_release_commitment") == b["release_commitment"],
              "the successor's release.json names the predecessor's commitment")

    say()
    say("== the correction")
    if A is None or B is None:
        check(False, "both releases were read, so the correction can be examined")
    else:
        check((old_seal in B["seals"]) is exp["old_seal_in_before_commitment"] is True,
              "old seal is among the seals of the release before")
        check((old_seal in A["seals"]) is exp["old_seal_in_after_commitment"] is False,
              "old seal is not among the seals of the release after")
        check((new_seal in B["seals"]) is exp["new_seal_in_before_commitment"] is False,
              "new seal is not among the seals of the release before")
        check((new_seal in A["seals"]) is exp["new_seal_in_after_commitment"] is True,
              "new seal is among the seals of the release after")
        eb = [r for r, _ in B["rows"] if r["seal"] == old_seal]
        ea = [(r, span) for r, span in A["rows"] if r["seal"] == new_seal]
        check(len(eb) == 1 and all(eb[0][k] == b["entry"][k] for k in SIX),
              "the entry served under the old seal has the six fields the vector gives")
        check(len(ea) == 1 and all(ea[0][0][k] == a["entry"][k] for k in SIX),
              "the entry served under the new seal has the six fields the vector gives")
        # multiset difference of seals
        gone, came = list(B["seals"]), list(A["seals"])
        for s in A["seals"]:
            if s in gone:
                gone.remove(s)
        for s in B["seals"]:
            if s in came:
                came.remove(s)
        n = v["entries_resealed_in_this_release"]
        check(len(gone) == len(came) == n, "seals that left and seals that entered: the number the vector gives",
              "%d left, %d entered, vector says %d" % (len(gone), len(came), n))
        rest = lambda r: tuple(json.dumps(r[k], ensure_ascii=False) for k in SIX if k != "source_url")
        old_rows = sorted(([rest(r), r["source_url"]] for r, _ in B["rows"] if r["seal"] in set(gone)))
        new_rows = sorted(([rest(r), r["source_url"]] for r, _ in A["rows"] if r["seal"] in set(came)))
        paired = len(old_rows) == len(new_rows) and all(o[0] == w[0] for o, w in zip(old_rows, new_rows))
        check(paired, "each entry that left pairs with one that entered with the same label, value, unit, period and context")
        if paired:
            urls = sorted(set((o[1], w[1]) for o, w in zip(old_rows, new_rows)))
            check(all(one_inserted_char(o, w) for o, w in urls),
                  "in every pair the new source_url is the old one with one character added",
                  "%d distinct URL changes" % len(urls))
            for o, w in urls:
                say("      %s" % o)
                say("   -> %s" % w)
        cls = "presentation" if A["root"] == B["root"] else "facts"
        check(cls == a["change"] == exp["after_change_class"],
              "change class from the two roots is the one the vector gives", cls)
        if len(ea) == 1:
            row_digest = sha(ea[0][1])
            check(row_digest != new_seal,
                  "SHA-256 of the entry's bytes as served in ledger.json is not its seal", row_digest)

    say()
    say("%d of %d checks pass" % (sum(RESULTS), len(RESULTS)))
    text = "\n".join(LINES) + "\n"
    sys.stdout.write(text)
    if out_path:
        with open(out_path, "wb") as f:
            f.write(text.encode("utf-8"))
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
