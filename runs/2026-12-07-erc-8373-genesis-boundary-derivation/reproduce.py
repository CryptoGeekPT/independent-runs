#!/usr/bin/env python3
"""Scoped independent derivation of ERC-8373 D3 candidate revision 2."""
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
    "commit": "a41525c4459078c7b3816ef9fc31263ba1224e68",
    "path": "examples/erc8373-d3-candidates/genesis-after-cutoff.candidates.json",
    "revision": 2,
    "bytes": 11482,
    "sha256": "5ecf2e56456886403ee39ba5778b1f758e1a58be2594d11e5dbf91547e34ab75",
    "blob": "4159aebaaf04b6e9f3f31d5fa631e88fecebba37",
}
PROFILES = ("pq_key_binding.v1", "pq_key_binding.v2")
FIELDS = {
    "decision": "Normative derivation; uppercase candidate representation",
    "resolved": "Normative governing binding; vector name representation",
    "evidence": "Inference from normative clauses, corroborated by frozen v1 convention; not an explicit per-case assignment in the text",
    "rule": "Diagnostic projection; label not prescribed by the text",
    "resolution_reason": "Diagnostic projection; label not prescribed by the text (L193)",
}
ASSUMPTIONS = [
    "The single genesis is admitted, its anchor and possession proofs verified.",
    "The artifact anchor is proven and classical verification succeeds where required.",
    "The supplied single-binding history is sufficient and complete for this model.",
    "Companion presence and validity are stipulated; key equality is evaluated.",
]
COMMON = [90, 126, 132, 134, 136, 138, 140, 142, 181, 183, 185, 187,
          188, 191, 193, 256, 257, 258, 259, 260, 261, 263, 265, 267, 295]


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
    """No expected values, descriptive metadata or case numbers enter here."""
    require(profile in PROFILES, "unsupported profile")
    require(set(inputs) == {"consumer_cutoff", "bindings", "artifact"}, "unsupported case shape")
    C = integer(inputs["consumer_cutoff"])
    bindings = inputs["bindings"]
    require(isinstance(bindings, list) and len(bindings) == 1, "scope: one admitted genesis")
    b = bindings[0]
    required = {"name", "pq_pubkey", "binding_anchor_time"}
    require(set(b) in (required, required | {"activated_at"}), "scope: no holder date, revocation or successor")
    require(isinstance(b["name"], str) and isinstance(b["pq_pubkey"], str), "binding name/key")
    A = integer(b["binding_anchor_time"])
    activation = integer(b["activated_at"]) if "activated_at" in b else None
    require(activation is None or activation >= A, "scope: well-formed activation")
    B = A if activation is None else max(A, activation)  # L181
    artifact = inputs["artifact"]
    require(set(artifact) == {"anchor_time", "anchored", "pq_companion"}, "unsupported artifact shape")
    require(artifact["anchored"] is True, "scope: proven artifact anchor")
    t = integer(artifact["anchor_time"])
    require(A <= t, "scope: genesis anchored by artifact time")
    companion = artifact["pq_companion"]
    if companion is not None:
        require(set(companion) == {"present", "valid", "pq_pubkey"}, "scope: checked companion")
        require(companion["present"] is True and companion["valid"] is True,
                "scope: companion absent or stipulated valid")
        require(isinstance(companion["pq_pubkey"], str), "companion key")
    # L146, L152, L156, L158, L162, L258: both profiles keep this
    # already-anchored genesis; no holder declaration changes C.
    H = None
    effective = C
    state = "pre_baseline" if t < B else "in_force"  # L183, L185, L187-L191
    resolved = None if state == "pre_baseline" else b["name"]
    key_matches = companion is not None and companion["pq_pubkey"] == b["pq_pubkey"]
    counts = state == "in_force" and key_matches
    # L132-L140, L259-L261: resolve first, then test the cutoff.
    if t < effective:
        admit = True
        rule = "pre_baseline_legacy_admit" if state == "pre_baseline" else "anchored_before_cutoff"
        rationale = "Pre-cutoff classical verification stipulated successful (L259-L260)."
    elif counts:
        admit = True
        rule = "valid_pq_companion"
        rationale = "Post-cutoff matching, stipulated valid companion under the in-force binding (L261)."
    else:
        admit = False
        rule = "post_cutoff_no_valid_companion"
        rationale = ("No governing binding; post-cutoff pre_baseline refusal (L134, L140, L259)."
                     if state == "pre_baseline" else
                     "Required companion is known absent or under the wrong key (L136, L140, L261).")
    # Evidence is an inference under these assumptions, not an explicit
    # normative mapping from every REJECT to refuted. L263 concerns an
    # inability to complete a step, not a determinate failed predicate.
    evidence = "verified" if admit else "refuted"
    evidence_basis = (
        "Successful required checks are stipulated; verified is the corresponding L265 evidence value."
        if admit else
        "The applicable checks can be completed: absence of a required companion or lack of an in-force matching key is established. The requirement fails, rather than a check being unavailable. L263 does not apply; L265 supplies the vocabulary. Refuted is inferred by exclusion, not assigned explicitly for this case. L126 missing-evidence language concerns transitions, not this artifact cutoff check.")
    decision = "ADMIT" if admit else "REJECT"
    reason = "pre_baseline" if resolved is None else "resolved_at_anchor_time"
    return {
        "profile": profile, "A": A, "activated_at": activation, "B": B, "R": None,
        "t": t, "C": C, "H": H, "C_eff": effective, "state": state,
        "companion_present": companion is not None,
        "companion_stipulated_valid": companion is not None,
        "companion_key_matches": key_matches, "companion_counts_under_in_force_key": counts,
        "derived": {"decision": decision, "resolved": resolved, "evidence": evidence,
                    "rule": rule, "resolution_reason": reason},
        "decision_basis": rationale, "evidence_basis": evidence_basis,
        "clauses": sorted(COMMON + ([146, 152] if profile == PROFILES[0] else
                                    [152, 154, 156, 158, 162, 167, 169])),
        "applicability": {
            "activation": "B = A when activated_at is absent; otherwise max(A, activated_at)",
            "whole_chain_v1_or_as_of_v2": "A <= t, including A = t; genesis retained in both profiles",
            "holder_date": "Absent; C_eff = C. The strict holder applicability boundary A < t is not the resolution boundary A <= t.",
            "revocation_rotation_terminality": "No such records in supplied model",
            "future_binding_pre_baseline_exception_v2": "Not needed; A <= t",
            "late_genesis": "No current admission condition comparing A to C",
        },
        "exceptions": ["Before B a valid companion under the genesis key cannot establish authority."],
        "assumptions": ASSUMPTIONS,
        "ambiguity_status": "NONE_IDENTIFIED_WITHIN_SCOPE_FOR_STATE_AND_DECISION",
        "alternative_readings": [],
    }


def counterfactual(record, inclusive):
    # Hypothetical authority denial only: no new evidence/reason/state
    # is inferred. Existing refusals remain refusals in this model.
    A, C = record["A"], record["C"]
    denied = A >= C if inclusive else A > C
    old = record["derived"]["decision"]
    new = "REJECT" if denied else old
    return {"genesis_authority_denied": denied, "decision_if_applied": new,
            "decision_changes": new != old,
            "normative_category": "NEW_NORMATIVE_BEHAVIOR",
            "behavioral_impact": "DIFFERENT_DECISION" if new != old else "DECISION_UNCHANGED_OTHER_FIELDS_NOT_DEFINED",
            "status": "COUNTERFACTUAL_ONLY; exact rule, evidence and resolution not specified"}


def main(argv):
    require(len(argv) == 2, "usage: reproduce.py ERC_FILE CANDIDATE_JSON")
    spec = read_pinned(argv[0], SPEC)
    raw = read_pinned(argv[1], VECTORS)
    lines = spec.decode("utf-8").splitlines()
    for number, token in ((90, "neither key alone can claim the other"),
                          (126, "Missing evidence"), (134, "pre_baseline"),
                          (136, "valid PQ companion"), (138, "strict"),
                          (140, "MUST NOT count"), (146, "opaque to enforcement"),
                          (156, "C_eff = min(C, H)"), (162, "at or before"),
                          (181, "B = max(anchor time, activated_at)"),
                          (183, "last anchored binding"), (187, "pre_baseline"),
                          (188, "in_force"), (191, "activation is inclusive"),
                          (193, "A reason is not a state"), (261, "Accept only if valid"),
                          (263, "cannot complete a step"), (265, "Evidence and decision"),
                          (267, "profile")):
        require(token in lines[number - 1], "clause location mismatch")
    data = json.loads(raw)
    require(tuple(data["profiles_checked"]) == PROFILES, "profile set mismatch")
    cases = data["cases"]
    require(len(cases) == 14, "unexpected candidate count")
    records = []
    # Phase 1: complete every derivation and counterfactual before
    # accessing any current_rule_gives values. Source metadata omitted.
    for i, case in enumerate(cases, 1):
        inputs = {k: case[k] for k in ("consumer_cutoff", "bindings", "artifact")}
        for profile in PROFILES:
            record = derive(inputs, profile)
            record.update({"case": i, "inputs": inputs,
                           "vector_revision": 2, "vector_commit": VECTORS["commit"],
                           "vector_sha256": VECTORS["sha256"], "spec_commit": SPEC["commit"],
                           "spec_sha256": SPEC["sha256"], "normative_category": "EXISTING_BEHAVIOR"})
            record["counterfactuals"] = {"A_ge_C": counterfactual(record, True),
                                         "A_gt_C": counterfactual(record, False)}
            records.append(record)
    # Phase 2: compare only the fields actually supplied. The shape
    # checks are corpus checks, not inputs to the normative calculation.
    totals = {k: {"compared": 0, "matched": 0} for k in FIELDS}
    comparison_counts = {}
    scope_counts = {"two_fields": {"compared": 0, "matched": 0},
                    "five_fields": {"compared": 0, "matched": 0}}
    for record in records:
        i = record["case"]
        reported = cases[i - 1]["current_rule_gives"]
        expected_fields = {"decision", "rule"} if i <= 4 else set(FIELDS)
        require(set(reported) == expected_fields, "unexpected comparison fields")
        comparisons = {}
        for key in sorted(reported):
            matched = record["derived"][key] == reported[key]
            comparisons[key] = {"matches": matched, "status": FIELDS[key]}
            totals[key]["compared"] += 1
            totals[key]["matched"] += int(matched)
        all_match = all(c["matches"] for c in comparisons.values())
        impact = ("IDENTICAL_RESULT" if all_match else
                  "SAME_DECISION_CHANGED_OTHER_FIELD" if comparisons["decision"]["matches"] else
                  "DIFFERENT_DECISION")
        record.update({"reported_current_rule_gives": reported, "comparison": comparisons,
                       "not_compared_fields": sorted(set(FIELDS) - set(reported)),
                       "behavioral_impact": impact})
        comparison_counts[impact] = comparison_counts.get(impact, 0) + 1
        scope = scope_counts["two_fields" if len(reported) == 2 else "five_fields"]
        scope["compared"] += 1
        scope["matched"] += int(all_match)
    changes = {key: {profile: [r["case"] for r in records if r["profile"] == profile
                               and r["counterfactuals"][key]["decision_changes"]]
                     for profile in PROFILES} for key in ("A_ge_C", "A_gt_C")}
    output = {
        "record": "ERC-8373 D5: genesis boundary candidate revision 2",
        "candidate_status": "UNFROZEN; not a new conformance suite",
        "inputs": {"specification": SPEC, "candidate_vectors": VECTORS},
        "file_identity": "PASS: size, SHA-256, Git blob ID for both files",
        "tree_membership": "Checked separately; not verified by this reproducer",
        "independence": "Prior exposure declared; independent calculation, not blind. All derivations precede comparison.",
        "field_status": FIELDS,
        "evidence_note": "Inference under stipulated completed checks, not an explicit per-case normative assignment. Frozen v1 convention corroborates it; diagnostics are not normative strings.",
        "not_checked": ["signatures", "anchor proofs", "binding admission", "history completeness",
                        "actual enforcer behavior", "Solidity", "security of the rule", "unlisted result fields"],
        "summary": {"cases": len(cases), "profile_case_derivations": len(records),
                    "comparison_counts": comparison_counts, "comparison_scope_counts": scope_counts,
                    "field_comparison_counts": totals,
                    "total_field_comparisons": sum(v["compared"] for v in totals.values()),
                    "total_field_matches": sum(v["matched"] for v in totals.values()),
                    "counterfactual_changed_cases": changes,
                    "candidate_routing": "Existing behavior under current text; freeze only after review and disposition.",
                    "counterfactual_routing": "Either authority-denial rule changes a decision and requires a new profile."},
        "records": records,
    }
    sys.stdout.buffer.write((json.dumps(output, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print("INPUT_OR_SCOPE_ERROR: " + str(exc), file=sys.stderr)
        sys.exit(2)
