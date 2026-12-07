#!/usr/bin/env python3
"""Scoped ERC-8373 D3 candidate derivation; standard library only."""
import hashlib
import json
from pathlib import Path
import sys

SPEC = {
    "repository": "ethereum/ERCs",
    "commit": "82c4965764958e97a2d8bcd67e347d8c964bd4f3",
    "path": "ERCS/erc-8373.md",
    "bytes": 59171,
    "sha256": "827575113c0eb11ba9bed4838ee2f7fc11a134c9e5ba2aeb23651e65ac103fc5",
    "blob": "94438e879c9a90dca6d3808c85cc6c92e9c476d8",
}
VECTORS = {
    "repository": "babyblueviper1/invinoveritas",
    "commit": "eb00621c24de47a8e714dcb5053cffb5d4c6b473",
    "filename": "genesis-after-cutoff.candidates.json",
    "bytes": 3174,
    "sha256": "d690b8066ad084a31a0e17100445c0b278b82bb937c57a2d917caf3755e8547b",
    "blob": "90c4dd55243496e57e34c7069cdd1bcc731c5552",
}
PROFILES = ("pq_key_binding.v1", "pq_key_binding.v2")
COMMON = [90, 132, 134, 136, 138, 140, 142, 181, 183, 185, 187,
          188, 191, 193, 256, 257, 258, 259, 260, 261, 267]
ASSUMPTIONS = [
    "Supplied genesis is an admitted binding, with authenticated anchor and possession proofs.",
    "Artifact anchor is proven and classical verification succeeds where required.",
    "Supplied single-binding history is the relevant complete history for this model.",
    "Companion validity is stipulated by the abstract vector; matching key is checked.",
]

def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_pinned(path, pin):
    raw = Path(path).read_bytes()
    require(len(raw) == pin["bytes"], "size mismatch: " + pin["repository"])
    require(hashlib.sha256(raw).hexdigest() == pin["sha256"],
            "SHA-256 mismatch: " + pin["repository"])
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    require(blob == pin["blob"], "Git blob mismatch: " + pin["repository"])
    return raw


def integer(value):
    require(type(value) is int, "expected integer timestamp")
    return value


def derive(inputs, profile):
    """Only input fields enter this function; no expected or descriptive fields."""
    require(profile in PROFILES, "unsupported profile")
    require(set(inputs) == {"consumer_cutoff", "bindings", "artifact"},
            "unsupported case shape")
    C = integer(inputs["consumer_cutoff"])
    bindings = inputs["bindings"]
    require(isinstance(bindings, list) and len(bindings) == 1,
            "scope: one admitted anchored genesis")
    b = bindings[0]
    require(set(b) == {"name", "pq_pubkey", "binding_anchor_time", "activated_at"},
            "scope: no holder date, revocation or successor")
    A = integer(b["binding_anchor_time"])
    activation = integer(b["activated_at"])
    require(activation >= A, "scope: well-formed activation")
    B = max(A, activation)  # L181
    artifact = inputs["artifact"]
    require(set(artifact) == {"anchor_time", "anchored", "pq_companion"},
            "unsupported artifact shape")
    require(artifact["anchored"] is True, "scope: proven artifact anchor")
    t = integer(artifact["anchor_time"])
    require(A <= t, "scope: genesis anchored by artifact time")
    companion = artifact["pq_companion"]
    if companion is not None:
        require(set(companion) == {"present", "valid", "pq_pubkey"},
                "scope: checked companion")
        require(type(companion["present"]) is bool and type(companion["valid"]) is bool,
                "scope: Boolean companion evidence")
    key_matches = companion is not None and companion["pq_pubkey"] == b["pq_pubkey"]
    valid = companion is not None and companion["present"] and companion["valid"]
    # L146 (v1), L156 (v2): no holder declaration in this input.
    H = None
    effective = C
    # L183, L185, L187-L188: resolution before cutoff comparison.
    state = "pre_baseline" if t < B else "in_force"
    resolved = None if state == "pre_baseline" else b["name"]
    counts = bool(state == "in_force" and valid and key_matches)
    # L134, L136, L140, L259-L261: a companion cannot count without authority.
    if t < effective:
        decision = "ADMIT"
        rule = "pre_baseline_legacy_admit" if state == "pre_baseline" else "anchored_before_cutoff"
    elif counts:
        decision, rule = "ADMIT", "valid_pq_companion"
    else:
        decision, rule = "REJECT", "post_cutoff_no_valid_companion"
    return {
        "profile": profile, "A": A, "activated_at": activation, "B": B,
        "R": None, "t": t, "C": C, "H": H, "C_eff": effective,
        "genesis_anchor_after_cutoff": A > C,
        "genesis_anchor_at_or_after_cutoff": A >= C,
        "state": state, "resolved": resolved,
        "companion_present": companion is not None and companion["present"],
        "companion_stipulated_valid": bool(valid), "companion_key_matches": key_matches,
        "companion_counts_under_in_force_key": counts,
        "derived": {"decision": decision, "rule": rule},
        "rule_label_status": "Diagnostic projection, not a normative state or mandated string",
        "clauses": sorted(COMMON + ([146, 152] if profile.endswith("v1") else
                                    [152, 154, 156, 158, 162, 167, 169])),
        "applicability": {
            "whole_chain_v1_or_as_of_v2": "Genesis anchored by t in both profiles",
            "holder_date": "Absent; C_eff = C",
            "revocation_rotation_terminality": "No such records in supplied model",
            "future_binding_pre_baseline_exception_v2": "Not needed; A <= t",
            "late_genesis": "No admission condition relating A to C in the applicable text",
        },
        "exceptions": ["Before B, a companion cannot confer authority even if valid under the genesis key."],
        "assumptions": ASSUMPTIONS,
        "ambiguity_status": "NONE_IDENTIFIED_WITHIN_SCOPE",
        "alternative_readings": [],
    }


def compare(derived, reported):
    require(set(reported) == {"decision", "rule"}, "unsupported comparison fields")
    require(all(isinstance(v, str) for v in reported.values()), "invalid comparison values")
    if derived == reported:
        return "IDENTICAL_RESULT"
    if derived["decision"] == reported["decision"]:
        return "SAME_DECISION_CHANGED_OTHER_FIELD"
    return "DIFFERENT_DECISION"


def main(argv):
    require(len(argv) == 2, "usage: reproduce.py ERC_FILE CANDIDATE_JSON")
    spec = read_pinned(argv[0], SPEC)
    raw = read_pinned(argv[1], VECTORS)
    lines = spec.decode("utf-8").splitlines()
    # Pin the exact source and check the location of key derivation clauses.
    for number, token in ((90, "neither key alone can claim the other"),
                          (134, "pre_baseline"), (136, "in_force"),
                          (140, "MUST NOT count"), (146, "opaque to enforcement"),
                          (156, "C_eff = min(C, H)"), (181, "B = max(anchor time, activated_at)"),
                          (183, "last anchored binding"), (187, "pre_baseline"),
                          (188, "in_force"), (261, "Accept only if valid")):
        require(token in lines[number - 1], "clause location mismatch")
    data = json.loads(raw)
    require(tuple(data["profiles_checked"]) == PROFILES, "profile set mismatch")
    cases = data["cases"]
    require(len(cases) == 4, "unexpected candidate count")
    # Complete all eight derivations before accessing any current_rule_gives.
    results = []
    for i, case in enumerate(cases, 1):
        require(set(case) == {"name", "consumer_cutoff", "bindings", "artifact", "current_rule_gives"},
                "unexpected case members")
        inputs = {k: case[k] for k in ("consumer_cutoff", "bindings", "artifact")}
        for profile in PROFILES:
            record = derive(inputs, profile)
            record.update({"case": i, "inputs": inputs,
                           "vector_revision": VECTORS["commit"], "spec_commit": SPEC["commit"],
                           "spec_sha256": SPEC["sha256"], "vector_sha256": VECTORS["sha256"],
                           "normative_category": "EXISTING_BEHAVIOR"})
            results.append(record)
    # Separate comparison phase: reported outputs are not normative authority.
    for record in results:
        case = cases[record["case"] - 1]
        record["case_name"] = case["name"]
        record["reported_current_rule_gives"] = case["current_rule_gives"]
        record["behavioral_impact"] = compare(record["derived"], case["current_rule_gives"])
        # Counterfactual routing, not a conformance expectation. Restrict the
        # proposed denial of late-genesis authority to its effect on these cases.
        changed = record["genesis_anchor_at_or_after_cutoff"] and record["derived"]["decision"] == "ADMIT"
        record["proposed_late_genesis_authority_denial"] = {
            "decision_if_applied": "REJECT" if changed else record["derived"]["decision"],
            "normative_category": "NEW_NORMATIVE_BEHAVIOR",
            "decision_changes": changed,
            "behavioral_impact": "DIFFERENT_DECISION" if changed else "DECISION_UNCHANGED_OTHER_FIELDS_NOT_DEFINED",
            "status": "COUNTERFACTUAL_ONLY; exact rule and evidence not specified",
        }
    counts = {}
    for record in results:
        k = record["behavioral_impact"]
        counts[k] = counts.get(k, 0) + 1
    output = {
        "record": "ERC-8373 D5: genesis after consumer cutoff",
        "candidate_status": "UNFROZEN; not a new conformance suite",
        "inputs": {"specification": SPEC, "candidate_vectors": VECTORS},
        "file_identity": "PASS: size, SHA-256, Git blob ID for both files",
        "tree_membership": "Not independently checked by this reproducer",
        "independence": "Prior exposure to reported expectations; independent calculation, not blind. All derivations precede comparison.",
        "comparison_scope": ["decision", "rule"],
        "not_checked": ["signatures", "anchor proofs", "binding admission", "history completeness",
                        "actual enforcer behavior", "Solidity", "security of the rule", "unlisted result fields"],
        "summary": {"cases": len(cases), "profile_case_derivations": len(results), "comparison_counts": counts,
                    "candidate_routing": "Existing behavior under current text; freeze only after review and disposition.",
                    "counterfactual_routing": "New profile if late-genesis authority is denied by a new normative rule."},
        "records": results,
    }
    print(json.dumps(output, ensure_ascii=True, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print("INPUT_OR_SCOPE_ERROR: " + str(exc), file=sys.stderr)
        sys.exit(2)
