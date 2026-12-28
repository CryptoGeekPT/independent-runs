#!/usr/bin/env python3
"""Offline replay of three ERC-8373 ordinary succession variants. Python 3.9+."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

PACKAGE = "ERC-8373-PR2338-SUCCESSION-VARIANTS-INPUTS-v1"
ZIP_PIN = "b730286918f79cf1fc60709c88fe9b6e7d4a5c331582a23b42cf1e1e40faa804"
BASE_PIN = "7db6d109584925c10676d534abbe28f8a54d007c070275a62f52b10f22e14f56"
NAMES = ("README.md", "base-case.json", "erc-8373-ceb9c40e.md", "fixture-description.txt")
COORDS = ("chainId", "blockNumber", "transactionIndex", "logIndex")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def read_base(path):
    if path.suffix.lower() == ".zip":
        data = path.read_bytes()
        require(len(data) == 34431 and digest(data) == ZIP_PIN, "input ZIP pin mismatch")
        with ZipFile(BytesIO(data)) as archive:
            prefix = PACKAGE + "/"
            names = [prefix + s for s in NAMES + ("SHA256SUMS",)]
            require(sorted(archive.namelist()) == sorted(names), "ZIP members")
            files = {s: archive.read(prefix + s) for s in NAMES}
            sums = archive.read(prefix + "SHA256SUMS").decode("ascii").splitlines()
            require(sorted(sums) == sorted(digest(files[s]) + "  " + s for s in NAMES),
                    "input manifest")
            raw = files["base-case.json"]
    else:
        raw = (path / "base-case.json" if path.is_dir() else path).read_bytes()
    require(digest(raw) == BASE_PIN, "base case pin mismatch")
    return json.loads(raw)


def position(tx, log):
    return dict(zip(COORDS, (1, 3000, tx, log)))


def variants(base):
    # Input README L43-L56. Each edit starts from a fresh copy.
    for label, tx, log, complete in (("a", 2, 2, True), ("b", 0, 0, True),
                                     ("c", 2, 2, False)):
        item = deepcopy(base)
        item["transfers"][1]["pos"] = position(1, 1)
        item["binding"]["succession_transfer"] = position(1, 1)
        item["binding"]["pos"] = position(tx, log)
        item["transfers_complete"] = complete
        yield label, item


def order(pos):
    # L66, L301. This fixture has a single registry on chain 1.
    require(set(pos) == set(COORDS) and
            all(type(x) is int and x >= 0 for x in pos.values()), "position form")
    require(pos["chainId"] == 1, "outside the fixture chain")
    return tuple(pos[k] for k in COORDS[1:])


def refuse(step, evidence="refuted", reason=""):
    return "refuse", evidence, step, reason


def admission(item):
    tip, b = item["tip"], item["binding"]
    transfers = item["transfers"]
    # L239-L244, L307. The fixture supplies established final anchors
    # and a settled terminal state. No held rotations in this model.
    require(item["registry"] is True and b.get("anchor_final", True) is True,
            "outside the final registry model")
    # L245. Same subject by construction. Compare binding times only.
    if b["predecessor"] != tip["id"] or b["anchor_time"] <= tip["anchor_time"]:
        return refuse("3")
    # L246-L247. The underlying statement is stipulated admissible.
    # The symbolic predecessor is a fixture reference, not a wire value.
    reference = b["succession_transfer"]
    order(reference)
    if b["possession"] != "verified":
        return refuse("5", b["possession"])
    # L248-L251. Limit the replay to the ordinary path.
    require(item["terminal"] == {"terminal_owner": False, "unlifted_incident": False},
            "outside the ordinary path")
    if item["recovery"] is not None:
        return refuse("8(a)")
    # L270, L310-L317. The transfer route replaces predecessor continuity.
    matches = [t for t in transfers if t["pos"] == reference]
    require(len(matches) == 1, "expected one registry record at the reference")
    inbound = matches[0]
    if inbound["evidence"] != "verified":
        return refuse("8(b)(i)", inbound["evidence"])
    buyer = b["secp256k1_pubkey"]
    if inbound["to"] != buyer:
        return refuse("8(b)(ii)")
    start, sale, end = order(tip["pos"]), order(reference), order(b["pos"])
    if not start < sale < end:
        return refuse("8(b)(iii)")
    if item["transfers_complete"] is False:
        return refuse("8(b)(iv)", "unverifiable", "transfer_history_unverifiable")
    require(item["transfers_complete"] is True, "missing transfer coverage")
    for transfer in transfers:
        if sale < order(transfer["pos"]) < end:
            require(transfer["evidence"] == "verified", "outside verified transfer model")
            if transfer["from"] == buyer and transfer["to"] != buyer:
                return refuse("8(b)(iv)")
    # L271 does not apply to a succession. L273 gives the success result.
    return "admit", "verified", "8", ""


def render(base):
    rows = []
    for case, item in variants(base):
        decision, evidence, step, reason = admission(item)
        rows.append(dict(case=case, decision=decision, evidence=evidence,
                         step=step, reason=reason))
    text = "".join("{case},{decision},{evidence}\n".format(**r) for r in rows)
    return text.encode("ascii"), (json.dumps(rows, indent=2) + "\n").encode("ascii")


def main(args):
    require(len(args) in (1, 2), "usage: derive.py INPUT.zip|base-case.json [OUTPUT_DIR]")
    answers, derivation = render(read_base(Path(args[0])))
    output = Path(args[1]) if len(args) == 2 else Path.cwd()
    output.mkdir(parents=True, exist_ok=True)
    files = [(output / "answers.txt", answers), (output / "derivation.json", derivation)]
    for path, data in files:
        require(not path.exists() or path.read_bytes() == data,
                "refusing to overwrite different bytes: " + path.name)
    for path, data in files:
        if not path.exists():
            with path.open("xb") as handle:
                handle.write(data)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
