#!/usr/bin/env python3
"""Scoped derivation of the appended v1 cutoff cases, not an enforcer."""
import hashlib
import json
from pathlib import Path
import sys

OLD = "b9ec1192453f5d18b9ad9b45b4e04824dac17de4"
NEW = "cdffe6a120735f48a018244048b8a5efec2db484"
VECTOR = "assets/erc-8373/pq-key-binding-v1.cutoff-vectors.json"
PROFILE = "pq_key_binding.v1/cutoff-enforcement"
INPUTS = (
    ("baseline_spec", OLD, "ERCS/erc-8373.md", 47555,
     "5df1ab58cc4cf8244258dc57640215573e9ab39840846a6c77224818c6a4c0de",
     "0b765af04a7192bf2458dc23c5fcb15c06ac8859"),
    ("published_vectors", OLD, VECTOR, 31321,
     "a09c65f22775c5bbd8cc06ae34bc5bb2dc07e8e3be3f6c1f6a5ef5f81f0d7275",
     "9b9ada6e5f596e3de0ac8ae73f2017794ce0a4d1"),
    ("candidate_spec", NEW, "ERCS/erc-8373.md", 47986,
     "ce17b6a375794f7f22e53c98937a79ff2a38387b1eff3ba5fb59e7f8ed41c2b4",
     "3dda073818c35717bf625591434c880724301aa9"),
    ("candidate_vectors", NEW, VECTOR, 42287,
     "9d1c778454343c2e1d2aeef493731b3e1ba9ee6e883a292d0b4075d6662e840e",
     "16b568c3867557d7745f4b9611bdc780d4cbe3f9"),
)
# These are descriptive clause mappings, not strings of a reference enforcer.
CLAUSES = {
    146: ("never retroactively", "artifacts anchored earlier"),
    149: ("B = max(anchor time, activated_at)", "earliest anchor time",
          "The chain MUST be linear", "Un-anchored bindings take no part"),
    151: ("last anchored binding", "no binding governs", "MUST NOT fall back"),
    153: ("exactly one state", "first anchored binding"),
    155: ("pre_baseline", "before the cutoff"),
    156: ("in_force", "valid PQ companion"),
    157: ("authority_revoked", "no separately anchored successor in force"),
    159: ("mutually exclusive by construction", "revocation boundary"),
    224: ("anchor cannot be proven", "unverifiable"),
    225: ("Resolve the in-force state", "before comparing with the cutoff"),
    226: ("authority_revoked", "pre_baseline", "verify classically"),
    227: ("in_force", "verify classically; accept"),
    228: ("valid", "otherwise reject"),
    230: ("unresolvable chain", "unverifiable"),
    232: ("Evidence and decision are separate outputs", "projection"),
}
# Literal insertion in candidate L149, verified against the pinned ERC.
NEW_RULE = ("A revocation anchored before its target's `B` (`R < B`) also "
            "makes the chain malformed, but only from the later of `R` and "
            "the target's anchor time: an artifact anchored at or after both "
            "is unverifiable, and one anchored earlier is resolved as if that "
            "revocation did not exist, because a revocation never changes "
            "the result for an artifact anchored before it. `R = B` is "
            "allowed and leaves that binding an empty in-force interval.")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def load_inputs(old_root, new_root):
    payloads, identities = {}, {}
    for key, commit, path, size, sha, oid in INPUTS:
        root = new_root if commit == NEW else old_root
        data = (root / path).read_bytes()
        require((len(data), digest(data), blob(data)) == (size, sha, oid),
                "input identity mismatch: " + key)
        payloads[key] = data
        identities[key] = dict(commit=commit, path=path, bytes=size,
                               sha256=sha, git_blob=oid)
    return payloads, identities


def inherited(case, doc, name, default=None):
    return case[name] if name in case else doc.get(name, default)


def integer(value, label):
    require(type(value) is int, "unsupported time: " + label)
    return value


def normalize(case, doc):
    """Use data only. Do not read the expected verdict, name or note."""
    artifact = case["artifact"]
    require(artifact.get("anchored") is True, "unproven artifact anchor out of scope")
    t = integer(artifact["anchor_time"], "t")
    cutoff = integer(inherited(case, doc, "consumer_cutoff"), "cutoff")
    # All appended cases exercise the classical pre-cutoff path. Do not
    # silently extend this scoped analysis to untested signature paths.
    require(t < cutoff and artifact.get("pq_companion") is None,
            "post-cutoff or companion case out of scope")
    bindings = inherited(case, doc, "bindings")
    require(isinstance(bindings, list) and bindings, "unavailable/empty chain out of scope")
    revocations = inherited(case, doc, "revocations", [])
    require(isinstance(revocations, list), "unsupported revocations")
    addresses = [b["content_address"] for b in bindings]
    require(len(addresses) == len(set(addresses)), "nonunique binding addresses")
    for r in revocations:
        require(r["revokes_content_address"] in addresses, "unmatched revocation out of scope")
    result = []
    for i, b in enumerate(bindings):
        a = integer(b["binding_anchor_time"], "binding anchor")
        activated = b.get("activated_at")
        B = max(a, integer(activated, "activated_at")) if activated is not None else a
        revs = []
        if b.get("revoked_at") is not None:
            revs.append(dict(source="revoked_at", anchor=integer(b["revoked_at"], "revoked_at")))
        for r in revocations:
            if r["revokes_content_address"] == b["content_address"]:
                revs.append(dict(source="revocations", anchor=integer(r["revocation_anchor_time"], "revocation_anchor_time")))
        R = min((r["anchor"] for r in revs), default=None)
        predecessor = b.get("predecessor_content_address")
        # The vectors supply an ordered abstract chain, not signed statements.
        # If a predecessor link is provided, check it; otherwise stipulated.
        expected_predecessor = addresses[i-1] if i else None
        link_check = "stipulated_chain_order"
        if "predecessor_content_address" in b:
            link_check = "matches" if predecessor == expected_predecessor else "mismatch"
        result.append(dict(name=b["name"], content_address=b["content_address"],
                           anchor=a, activated_at=activated, B=B, R=R,
                           revocation_sources=revs, predecessor_link=link_check))
    return t, cutoff, result


def project(state, selected=None):
    """L224-228, L232; vector reason names are reporting conventions."""
    if state == "pre_baseline":
        return dict(resolved=None, resolution_reason="pre_baseline", rule="pre_baseline_legacy_admit",
                    evidence="verified", decision="ADMIT")
    if state == "in_force":
        return dict(resolved=selected["name"], resolution_reason="resolved_at_anchor_time",
                    rule="anchored_before_cutoff", evidence="verified", decision="ADMIT")
    if state == "authority_revoked":
        return dict(resolved=None, resolution_reason="no_in_force_binding", rule="no_in_force_binding",
                    evidence="refuted", decision="REJECT")
    if state == "malformed":
        return dict(resolved=None, resolution_reason="chain_malformed", rule="chain_malformed",
                    evidence="unverifiable", decision="REJECT")
    raise ValueError("unsupported state")


def derive(t, cutoff, bindings):
    """Baseline text only. No candidate rule and no expected-result inputs."""
    malformed = []
    for i, b in enumerate(bindings):
        if b["activated_at"] is not None and b["activated_at"] < b["anchor"]:
            malformed.append(b["name"] + ": activation_before_anchor")
        if b["predecessor_link"] == "mismatch":
            malformed.append(b["name"] + ": predecessor_mismatch")
        if i and (b["anchor"] <= bindings[i-1]["anchor"] or b["B"] < bindings[i-1]["B"]):
            malformed.append(b["name"] + ": nonforward_chain")
    invalid_order = [b["name"] for b in bindings if b["R"] is not None and b["R"] < b["B"]]
    early_target = [b["name"] for b in bindings if b["R"] is not None and b["R"] < b["anchor"]]
    eligible = [b for b in bindings if b["B"] <= t]
    selected = eligible[-1] if eligible else None
    if malformed:
        state = "malformed"
    elif selected is None:
        state = "pre_baseline"
    elif selected["R"] is not None and selected["R"] <= t:
        state = "authority_revoked"
    else:
        state = "in_force"
    # Test the state predicates separately, without treating R >= B as a
    # new whole-chain malformed rule. The first binding is the reference
    # for the pre-baseline case; the last eligible binding is the reference
    # otherwise. A future successor's R is not the selected predecessor's R.
    reference = selected if selected is not None else bindings[0]
    predicates = {
        "pre_baseline": t < bindings[0]["B"],
        "in_force": selected is not None and (reference["R"] is None or t < reference["R"]),
        "authority_revoked": reference["R"] is not None and t >= reference["R"],
    }
    overlaps = [s for s, holds in predicates.items() if holds]
    if malformed:
        ambiguity = "EXPLICIT_MALFORMATION"
    elif len(overlaps) > 1:
        ambiguity = "OVERLAPPING_STATE_PREDICATES"
    elif invalid_order:
        ambiguity = "INVARIANT_VIOLATION_NO_LOCAL_OVERLAP"
    else:
        ambiguity = "NONE_IN_SCOPED_MODEL"
    alternatives = []
    if not malformed and len(overlaps) > 1:
        alternatives = [dict(state=s, projection=project(s, selected)) for s in overlaps if s != state]
    # A pending revoked binding can violate the invariant without being
    # eligible. The selected-binding predicates do not themselves overlap;
    # the disposition of that invariant violation remains unspecified.
    pending = [b["name"] for b in bindings if b["name"] in invalid_order
               and b["R"] <= t < b["B"] and selected is not None]
    if malformed:
        trace = "L149 explicit malformed chain; L230/L232 unverifiable/refuse."
    elif selected is None:
        trace = "L151 no eligible binding; L155 t < first B; L226 t < cutoff."
    elif state == "authority_revoked":
        trace = ("L151 selects last eligible binding; its R <= t means no "
                 "governing binding and no fallback; L157/L159/L226 refuse.")
    else:
        trace = ("L151 selects last eligible binding; R absent or t < R; "
                 "L156/L227 t < cutoff.")
    return dict(literal_L151_state=state, literal_projection=project(state, selected),
                literal_trace=trace,
                last_eligible_binding=selected["name"] if selected else None,
                state_predicates=predicates, baseline_malformation=malformed,
                violates_R_ge_B=invalid_order, revocation_before_target_anchor=early_target,
                pending_revoked_not_eligible=pending, ambiguity_status=ambiguity,
                alternative_state_projections=alternatives,
                ambiguity_note=("L153 requires R >= B; L149 does not explicitly "
                                "dispose of R < B. Literal projection is not a unique "
                                "normative verdict for the malformed ordering."
                                if invalid_order else "No R < B conflict in this case."))


def compare(literal, expected):
    require(set(literal) == set(expected), "unsupported expected-result fields")
    if literal == expected:
        return "EXISTING_BEHAVIOR"
    if literal["decision"] == expected["decision"]:
        return "SAME_DECISION_CHANGED_REASON_OR_EVIDENCE"
    return "DIFFERENT_DECISION_LITERAL_L151"


def candidate_applicability(t, bindings):
    """Describe which aspect of the candidate L149 rule the vector exercises.

    This is based on the input timing and the verified candidate clause.
    In particular it is not used by derive().
    """
    bad = [b for b in bindings if b["R"] is not None and b["R"] < b["B"]]
    if not bad:
        return "R = B control: empty in-force interval remains permitted"
    if any(t >= max(b["R"], b["anchor"]) for b in bad):
        return "R < B with artifact at/after revocation and target anchor"
    if any(b["R"] <= t < b["anchor"] for b in bad):
        return "R < target anchor: artifact before target is on record"
    return "R < B with artifact before revocation"


def main(argv):
    require(len(argv) == 2, "usage: python -I reproduce.py BASELINE_DIR CANDIDATE_DIR")
    payloads, identities = load_inputs(Path(argv[0]), Path(argv[1]))
    spec = payloads["baseline_spec"].decode("utf-8").splitlines()
    for line, fragments in CLAUSES.items():
        require(all(fragment in spec[line-1] for fragment in fragments),
                "baseline clause mismatch: L" + str(line))
    # Check the literal addition and every other line byte for byte.
    old_lines = payloads["baseline_spec"].splitlines(keepends=True)
    new_lines = payloads["candidate_spec"].splitlines(keepends=True)
    require(len(old_lines) == len(new_lines), "ERC line count changed")
    require(old_lines[:148] == new_lines[:148] and
            old_lines[149:] == new_lines[149:], "ERC changed outside L149")
    marker = b"Un-anchored bindings take no part in resolution."
    require(old_lines[148].count(marker) == 1, "baseline L149 insertion point mismatch")
    require(new_lines[148] == old_lines[148].replace(
        marker, NEW_RULE.encode("ascii") + b" " + marker),
        "candidate L149 literal insertion mismatch")
    old = json.loads(payloads["published_vectors"])
    new = json.loads(payloads["candidate_vectors"])
    require(old["profile"] == new["profile"] == PROFILE, "profile mismatch")
    old_cases, new_cases = old["cases"], new["cases"]
    n = len(old_cases)
    require(n == 41 and len(new_cases) == 53, "unsupported vector revision")
    require(old_cases == new_cases[:n], "published case changed")
    require({k:v for k,v in old.items() if k != "cases"} ==
            {k:v for k,v in new.items() if k != "cases"}, "file-level context changed")
    # Verify the append also preserves every byte up to the final old case.
    old_bytes = payloads["published_vectors"]
    suffix = b"\n ]\n}\n"
    require(old_bytes.endswith(suffix), "unexpected published JSON framing")
    prefix = old_bytes[:-len(suffix)]
    require(payloads["candidate_vectors"].startswith(prefix + b","), "published prefix changed")
    # Phase 1 derives all cases without consuming candidate expected verdicts.
    records = []
    for index, case in enumerate(new_cases[n:], n+1):
        t, cutoff, bindings = normalize(case, new)
        records.append(dict(case=index, profile=PROFILE, protocol_version="v1",
                            vector_revision=NEW, vector_sha256=identities["candidate_vectors"]["sha256"],
                            normative_commit=OLD, normative_sha256=identities["baseline_spec"]["sha256"],
                            applicability="anchored artifact before consumer cutoff; no PQ companion",
                            exceptions="authenticated/complete abstract chain and valid classical evidence stipulated; no terminal/recovery statements",
                            t=t, consumer_cutoff=cutoff, bindings=bindings,
                            clauses=["L146", "L149", "L151", "L153", "L155-L157", "L159", "L224-L228", "L230", "L232"],
                            derived=derive(t, cutoff, bindings),
                            candidate_clause="cdffe6a L149 (verified literal insertion; see candidate_L149_rule)",
                            candidate_L149_aspect=candidate_applicability(t, bindings)))
    # Phase 2 compares with the pinned published expectations.
    counts = {}
    for record, case in zip(records, new_cases[n:]):
        expected = case["expected"]
        record["candidate_expected"] = expected
        classification = compare(record["derived"]["literal_projection"], expected)
        record["classification"] = classification
        counts[classification] = counts.get(classification, 0) + 1
    output = dict(inputs=identities, profile=PROFILE, old_cases=n,
                  new_cases=len(new_cases)-n, published_cases_unchanged=True,
                  published_prefix_bytes=len(prefix), file_level_context_unchanged=True,
                  candidate_L149_rule=dict(commit=NEW, line=149, exact_text=NEW_RULE,
                                          exact_text_status="VERIFIED"),
                  classification_counts=counts, cases=records)
    sys.stdout.buffer.write((json.dumps(output, indent=2, ensure_ascii=True,
                                        sort_keys=True) + "\n").encode("ascii"))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        sys.exit(2)
