"""Compare the frozen derivation against the pinned ERC-8281 suite."""
import hashlib
import json
from pathlib import Path
import sys

SUITES = {
    "base": "850b2c96e3f357c51e6cae09e1825069a8ee088690e6b95dfb14eeb5e51fcef8",
    "head": "50e734ec67f60d4ccb4b90c094a62defcfbd7792cd99435f5450b14b59b20e39",
}
FROZEN = "6992ccc3be748b3e22335d60cfe0161170db1536b3a542ae31d036091b27c893"

# Translate predicates, never vector identifiers. The ERC defines no error tokens.
REASONS = {
    "recomputed_digest": "digest_mismatch",
    "logged_digest": "onchain_digest_mismatch",
    "committer": "committer_mismatch",
    "block_number": "block_number_mismatch",
    "hash_function": "hash_function_not_allowed",
    "status": "receipt_reverted",
    "position": "log_position_out_of_range",
    "emitter": "contract_mismatch",
    "block_hash": "block_hash_mismatch",
    "committer_checksum": "eip55_checksum_invalid",
    "chain": "chain_id_mismatch",
    "topic_count": "topic_count_invalid",
    "topic0": "topic0_mismatch",
    "version": "version_not_supported",
    "digest_format": "digest_format_invalid",
    "chain_id_format": "chain_id_format_invalid",
    "tx_hash_format": "tx_hash_format_invalid",
    "block_number_format": "block_number_format_invalid",
    "receipt_log_position_format": "log_position_format_invalid",
    "block_hash_format": "block_hash_format_invalid",
    "receipt_hash": "receipt_tx_hash_mismatch",
    "no_receipt": "receipt_not_found",
    "missing_status": "receipt_status_missing",
}


def pinned(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("input pin")
    return json.loads(data)


def compare(row, vector, shared):
    verdict = {"accept": "pass", "reject": "reject", "match": "constants"}[row["verdict"]]
    report = dict(id=vector["id"], derived=row["verdict"], expected=vector["expect"],
                  lines=row["lines"], verdict_agrees=verdict == vector["expect"])
    details = True
    if verdict == "constants":
        values = {k: vector["constants"][k] for k in ("topic0", "interface_id")}
        top = dict(topic0=shared["topic0"], interface_id=shared["erc165_interface_id"])
        details = row["trace"] == values == top
        report.update(computed=row["trace"], vector_values=values,
                      suite_values=top, constants_agree=details)
    if verdict == "reject" or "reject_reason" in vector:
        mapped = REASONS.get(row["code"]) if verdict == "reject" else None
        details = mapped is not None and mapped == vector.get("reject_reason")
        report.update(derived_code=row["code"], mapped_reason=mapped,
                      expected_reason=vector.get("reject_reason"), reason_agrees=details)
    report["agrees"] = report["verdict_agrees"] and details
    if not report["agrees"]:
        report["reason"] = row["reason"]
    return report


def summary(rows):
    failures = [r for r in rows if not r["agrees"]]
    n = len(rows)
    verdicts = sum(r["verdict_agrees"] for r in rows)
    reasons = [r for r in rows if r["expected"] == "reject"]
    matches = sum(r["reason_agrees"] for r in reasons)
    return dict(verdicts=f"{verdicts}/{n}", rejection_reasons=f"{matches}/{len(reasons)}",
                full_agreement=f"{n-len(failures)}/{n}", disagreements=failures)


def compare_suite(side, path, output):
    suite = pinned(path, SUITES[side])
    rows = output[side]["vectors"]
    if [v["id"] for v in rows] != [v["id"] for v in suite["vectors"]]:
        raise ValueError("vector alignment")
    models = output["models"]
    results = []
    by_model = {m: [] for m in models}
    for v, row in zip(suite["vectors"], rows):
        checks = []
        covered = []
        for d in row["decisions"]:
            result = compare(d, v, suite["constants"])
            checks.append(dict(models=d["models"], **result))
            for model in d["models"]:
                covered.append(model)
                by_model[model].append(result)
        if sorted(covered) != sorted(models):
            raise ValueError("model coverage")
        results.append(dict(id=v["id"], comparisons=checks))
    return dict(commit=output[side]["commit"], suite_sha256=SUITES[side],
                summary={m: summary(by_model[m]) for m in models}, vectors=results)


def main(head_path, base_path, output_path):
    output = pinned(output_path, FROZEN)
    report = dict(output_sha256=FROZEN,
                  head=compare_suite("head", head_path, output),
                  base=compare_suite("base", base_path, output))
    return (json.dumps(report, indent=2, ensure_ascii=True) + "\n").encode("ascii")


if __name__ == "__main__":
    try:
        payload = main(*sys.argv[1:])
    except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError):
        print("compare.py: input or alignment failure", file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write(payload)
