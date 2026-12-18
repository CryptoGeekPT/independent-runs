"""Compare the frozen derivation against the pinned ERC-8281 suite."""
import hashlib
import json
from pathlib import Path
import sys

SUITE = "850b2c96e3f357c51e6cae09e1825069a8ee088690e6b95dfb14eeb5e51fcef8"
FROZEN = "2a4e11eebbcc1732fc907116daade2a1690e0c32b6ad2626c04972c23ee0ddfd"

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
        mapped = REASONS[row["code"]] if verdict == "reject" else None
        details = mapped is not None and mapped == vector.get("reject_reason")
        report.update(derived_code=row["code"], mapped_reason=mapped,
                      expected_reason=vector.get("reject_reason"), reason_agrees=details)
    report["agrees"] = report["verdict_agrees"] and details
    if not report["agrees"]:
        report["reason"] = row["reason"]
    return report


def summary(rows):
    discrepancies = [r for r in rows if not r["agrees"]]
    count = len(rows) - len(discrepancies)
    return dict(agreement=f"{count}/{len(rows)}", agreed=count, total=len(rows),
                verdicts_agreed=sum(r["verdict_agrees"] for r in rows),
                disagreements=discrepancies)


def main(suite_path, output_path):
    suite = pinned(suite_path, SUITE)
    output = pinned(output_path, FROZEN)
    vectors = {v["id"]: v for v in suite["vectors"]}
    if (len(suite["vectors"]) != 33 or len(vectors) != 33 or
            list(vectors) != [v["id"] for v in output["vectors"]]):
        raise ValueError("vector alignment")
    primary, alternate = [], []
    for row in output["vectors"]:
        v = vectors[row["id"]]
        primary.append(compare(row, v, suite["constants"]))
        alternate.append(compare(row.get("unconditional_response", row),
                                 v, suite["constants"]))
    report = dict(commit=output["commit"], suite_sha256=SUITE, output_sha256=FROZEN,
                  receipt_model=output["receipt_model"], **summary(primary),
                  rejection_reasons_agreed=sum(r.get("reason_agrees", False)
                                               for r in primary),
                  rejection_reasons_total=sum("reject_reason" in v for v in vectors.values()),
                  unconditional_response=summary(alternate), vectors=primary)
    return (json.dumps(report, indent=2, ensure_ascii=True) + "\n").encode("ascii")


if __name__ == "__main__":
    try:
        payload = main(*sys.argv[1:])
    except (OSError, ValueError, TypeError, KeyError, IndexError, RecursionError):
        print("compare.py: input or alignment failure", file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write(payload)
