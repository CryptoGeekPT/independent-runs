#!/usr/bin/env python3
"""Offline independent normative derivation for the pinned ERC-8373 custody delta."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

PIN = "53bd054ba0e0723c5ed270c0eb9541caa246c2ca9e86d7ff63f0c70edf394e32"
MERGE = "ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff"
PREVIOUS = "d49809feab495cefec2a4f4d8b2e10f4ec459290"
TEXT = "erc-8373-ceb9c40.md"
OLD_TEXT = "erc-8373-d49809f.md"
VECTORS = "custody-vectors-ceb9c40-REDACTED.json"
OLD_VECTORS = "custody-vectors-d49809f.json"
BLOBS = {TEXT: "824674bd25941004261ab80981e741316a358cec",
         OLD_TEXT: "2e3c66a8fd49c11865f0c7b3d9239e2fb7fd3033",
         OLD_VECTORS: "023b0a4e3b2da54f2aa666fa88f4cfd629a81532"}
BLIND = (8, 9, 12)
POSITION = ("chainId", "blockNumber", "transactionIndex", "logIndex")
PROFILE = "pq_key_binding.v1/cutoff-enforcement"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    data = path.read_bytes()
    check(sha(data) == PIN, "input ZIP pin mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = ["PINS.txt", TEXT, OLD_TEXT, VECTORS, OLD_VECTORS]
        check(sorted(archive.namelist()) == sorted(members + ["SHA256SUMS"]), "members")
        pins = archive.read("PINS.txt").decode("utf8")
        check(MERGE in pins and PREVIOUS in pins, "commit pins")
        raw = {name: archive.read(name) for name in members}
        lines = archive.read("SHA256SUMS").decode("ascii").splitlines()
        check(sorted(lines) == sorted(sha(raw[n]) + "  " + n for n in members), "manifest")
    for name, blob in BLOBS.items():
        b = raw[name]
        obj = b"blob " + str(len(b)).encode("ascii") + b"\0" + b
        check(hashlib.sha1(obj).hexdigest() == blob and blob in pins and sha(b) in pins,
              "blob " + name)
    return raw


def project(case):
    # Only the modeled chain and artifact enter cutoff enforcement.
    cols = ("name", "binding_anchor_time", "activated_at", "pq_pubkey",
            "content_address", "predecessor_content_address", "succession_transfer")
    chain = [{k: b[k] for k in cols if k in b} for b in case["bindings"]]
    artifact = case["artifact"]
    check(artifact["anchored"] is True, "outside anchored fixture domain")
    return chain, artifact["anchor_time"], artifact["pq_companion"]


def resolve(chain, t):
    # L184, L190-L200. The input is an ordered, already admitted chain.
    # No revocation, terminal overlay or held rotation in the fixture model.
    last = None
    prior = None
    for b in chain:
        anchor = b["binding_anchor_time"]
        boundary = b.get("activated_at", anchor)
        check(boundary >= anchor, "activation precedes anchor")
        if prior is not None:
            check(anchor > prior[0] and boundary >= prior[1], "chain order")
        if boundary <= t:
            last = (b, boundary)
        prior = (anchor, boundary)
    check(last is not None, "outside in-force fixture domain")
    return last


def derive(chain, t, companion, cutoff):
    b, boundary = resolve(chain, t)
    # L139-L149, L155, L337-L340. Never use a diagnostic as an input.
    if t < cutoff:
        test = "classical verification stipulated"
        rule = "anchored_before_cutoff"
        passed = True
        lines = ["L143", "L145", "L155", "L337", "L339"]
    else:
        lines = ["L120", "L128", "L143", "L145", "L147", "L149", "L155", "L337", "L340"]
        if companion is None or companion["present"] is False:
            test = "absent"
            passed = False
        else:
            check(companion["present"] is True and type(companion["valid"]) is bool,
                  "outside checkable companion domain")
            matches = companion["pq_pubkey"] == b["pq_pubkey"]
            passed = matches and companion["valid"]
            test = ("different key" if not matches else
                    "valid under governing key" if passed else "invalid under governing key")
        rule = "valid_pq_companion" if passed else "post_cutoff_no_valid_companion"
    evidence = "verified" if passed else "refuted"
    decision = "ADMIT" if evidence == "verified" else "REJECT"
    fields = dict(resolved=b["name"], resolution_reason="resolved_at_anchor_time",
                  rule=rule, evidence=evidence, decision=decision)
    basis = ["L139", "L161", "L184", "L190", "L192", "L197", "L200", "L211",
             "L219", "L221", "L291", "L336"]
    if "succession_transfer" in b:
        basis += ["L310", "L317"]
        lines += ["L317"]
    refs = dict(resolved=basis,
                resolution_reason=["L184", "L192", "L202", "L336"],
                rule=lines, evidence=lines + ["L342", "L344", "L391"],
                decision=lines + ["L344", "L391"])
    return dict(expected=fields, fieldSources=refs,
                trace=dict(t=t, B=boundary, state="in_force", C_eff=cutoff,
                           comparison="t < C" if t < cutoff else "t >= C",
                           companionTest=test))


def primary(document):
    check(document["profile"] == PROFILE and len(document["cases"]) == 12, "domain")
    return {i: derive(*project(c), c.get("consumer_cutoff", document["consumer_cutoff"]))
            for i, c in enumerate(document["cases"], 1)}


def succession_context(case):
    # Separate structural observations, never a proof of admission.
    tip, b = case["bindings"]
    position = b["succession_transfer"]
    check(set(position) == set(POSITION) and
          all(type(v) is int and v >= 0 for v in position.values()), "transfer form")
    matches = [x for x in case["identity"]["transfers"] if x.get("position") == position]
    check(len(matches) == 1, "transfer reference")
    transfer = matches[0]
    check(transfer["to"] == b["secp256k1_pubkey"], "recipient")
    check(tip["content_address"] == b["predecessor_content_address"], "tip link")
    check(tip["binding_anchor_time"] < b["binding_anchor_time"], "tip time")
    return dict(transferPosition=position, transferTime=transfer["time"],
                buyerAnchorTime=b["binding_anchor_time"], tipLinkMatches=True,
                recipientMatches=True, bindingPositionsSupplied=False,
                admissionProven=False, sources=["L66", "L219", "L245", "L270",
                                                "L301", "L310", "L312-L317"])


def ownership(old, new):
    # The two pinned passages contain no internal sentence abbreviations.
    def sentences(lines, numbers):
        return [(n, j, s) for n in numbers for j, s in
                enumerate(lines[n-1].removesuffix(".").split(". "), 1)]
    a = sentences(old, [200, 202, 204])
    b = sentences(new, [219, 221, 223])
    check(len(a) == 9 and len(b) == 10, "ownership sentence counts")
    a.insert(4, None)
    roles = ["chain criterion", "transfer classification", "mandatory non-treatment",
             "historical evidence", "succession requirement", "scope and rotation",
             "external authority example", "approval only", "Ethereum anchor",
             "contract address scope"]
    result = []
    for prior, current, role in zip(a, b, roles):
        change = ("added" if prior is None else
                  "unchanged" if prior[2] == current[2] else "revised")
        result.append(dict(old=None if not prior else "L%d.%d" % prior[:2],
                           merged="L%d.%d" % current[:2], change=change, subject=role))
    return result


def build(raw):
    text = raw[TEXT].decode("utf8").splitlines()
    check(len(text) == 452 and text[216] == "### Ownership changes" and
          "custody-vectors.json" in text[409], "merged text")
    now = json.loads(raw[VECTORS])
    rows = primary(now)
    # The conditional seller-only result is evaluated from the same
    # redacted input, holding the artifact and cutoff fixed.
    for i in BLIND:
        case = now["cases"][i-1]
        check(case["expected"] == "[withheld]", "withholding boundary")
        if len(case["bindings"]) > 1:
            rows[i]["successionContext"] = succession_context(case)
            chain, t, companion = project(case)
            alt = derive(chain[:1], t, companion, now["consumer_cutoff"])
            rows[i]["ifSuccessionRefusedAndSellerTipOtherwiseEstablished"] = dict(
                condition="A separate refusal leaves the prior tip intact. This is not a fallback from an admitted successor.",
                sources=["L241", "L270", "L281", "L310-L315", "L192"],
                **alt)
    # No alternative requires interpreting a transfer as a revocation.
    # Only now read the earlier examples. Compare only the nine unchanged rows.
    old = json.loads(raw[OLD_VECTORS])
    check(len(old["cases"]) == len(rows) and old["profile"] == now["profile"]
          and old["consumer_cutoff"] == now["consumer_cutoff"], "prior configuration")
    for i, row in rows.items():
        if i not in BLIND:
            before, after = old["cases"][i-1], now["cases"][i-1]
            check(before == after, "changed visible case")
            row["continuity"] = dict(sameCaseObject=True,
                                     matchesEarlierExpected=row["expected"] == before["expected"],
                                     matchesMergedExpected=row["expected"] == after["expected"])
    passage = ownership(raw[OLD_TEXT].decode("utf8").splitlines(), text)
    return dict(title="ERC-8373 custody delta | independent normative derivation",
                phase=1, merged=MERGE, previous=PREVIOUS, inputSha256=PIN,
                redactedSha256=sha(raw[VECTORS]), profile=now["profile"],
                consumer_cutoff=now["consumer_cutoff"], numbering="one-based file order",
                sourceConvention="L numbers refer to the merged ERC unless marked old. Diagnostic spellings use the visible fixture vocabulary (L202, L391, L410).",
                readingBasis=["L133", "L139", "L161", "L184", "L202", "L211", "L219",
                              "L307", "L317", "L336-L340", "L391", "L393", "L410"],
                primaryReading="Artifact resolution on an admitted binding chain with final anchors and no terminal or held-rotation overlay. Signature outcomes are inputs.",
                blindCases={str(i): rows[i] for i in BLIND},
                visibleCases={str(i): row for i, row in rows.items() if i not in BLIND},
                boundaries=[
                    dict(cases=[8], sources=["L219", "L221", "L291", "L433"],
                         reading="Sale alone does not end the binding. Authority over the transferred identity is a separate question."),
                    dict(cases=[9,12], sources=["L39", "L57", "L65-L66", "L239", "L245", "L301", "L307", "L310-L317"],
                         reading="Equal timestamps permit distinct positions. The transfer tuple is not the successor anchor position. Its indices (0,0) precede any distinct log in that block. A complete admission cannot be derived from these abbreviated records."),
                    dict(cases=[5,6], sources=["L133", "L186", "L270-L271", "L319-L323"],
                         reading="The seller rebind is an admitted second entry by premise. The input alone does not establish a rotation, its signatures or ownership evidence."),
                    dict(cases=list(rows), sources=["L204", "L211", "L215", "L342", "L344", "L348", "L426"],
                         reading="If registry history is required but its completeness cannot be established, the artifact is unverifiable (terminal_history_unverifiable), with refusal. This is distinct from a refuted companion.")],
                ownershipChanges=passage)


def main():
    check(len(sys.argv) == 2, "usage: derive.py INPUT.zip")
    result = build(read(Path(sys.argv[1])))
    sys.stdout.buffer.write((json.dumps(result, indent=2, ensure_ascii=True) + "\n").encode("ascii"))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
