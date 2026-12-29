"""Apply the supplied edits and show bytes and hashes. No verdict logic."""
from base64 import b64decode, b64encode
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys


def canonical(obj):
    # For the scalar strings, booleans, nulls and containers in this corpus.
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def fingerprint(data):
    return str(len(data)) + " " + sha256(data).hexdigest()


def edit(doc, files, change):
    op = change["op"]
    if op == "original_text":
        doc["originalBase64"] = b64encode(change["text"].encode("utf-8")).decode("ascii")
        return
    path = change["path"]
    if op == "package_delete":
        del files[path]
    elif op == "package_append_hex":
        files[path] += bytes.fromhex(change["hex"])
    elif op == "package_write_text":
        files[path] = change["text"].encode("utf-8")
    elif op == "package_replace_text":
        files[path] = files[path].replace(change["old"].encode("utf-8"),
                                          change["new"].encode("utf-8"))
    else:
        node = doc
        for key in path[:-1]:
            node = node[key]
        key = path[-1]
        if op == "append":
            node[key].append(deepcopy(change["value"]))
        elif op == "set":
            node[key] = deepcopy(change["value"])
        elif op == "delete":
            del node[key]
        else:
            raise ValueError(op)


def show(label, data):
    print(label + " raw", fingerprint(data))
    try:
        octets = canonical(json.loads(data.decode("utf-8")))
    except json.JSONDecodeError:
        return
    print(label + " canonical", fingerprint(octets), repr(octets))


def main(root):
    base = json.loads((root / "examples/alpha.json").read_bytes())
    # No vector data are needed. Read only the six named package files.
    names = ("catalog.bin", "constraints.schema.json", "contracts.schema.json",
             "manifest.schema.json", "specification.json", "verification-profile.json")
    package = {name: (root / "package" / name).read_bytes() for name in names}
    for case in json.loads((root / "cases.json").read_bytes()):
        doc, files = deepcopy(base), package.copy()
        for change in case["ops"]:
            edit(doc, files, change)
        print(case["id"])
        for name, data in files.items():
            if name == "verification-profile.json":
                show(name, data)
            else:
                print(name, fingerprint(data))
        candidate = doc["candidate"]
        print("receipt", repr(canonical(doc["receipt"])))
        print("claim", fingerprint(canonical(candidate["claim"])))
        evidence = deepcopy(candidate["evidenceSet"])
        evidence["members"].sort(key=lambda member: member["id"])
        print("descriptor", fingerprint(canonical(evidence)))
        for key, encoded in candidate["payloadsBase64"].items():
            data = b64decode(encoded)
            print("payload", key, fingerprint(data), repr(data))
        if "originalBase64" in doc:
            show("original", b64decode(doc["originalBase64"]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
