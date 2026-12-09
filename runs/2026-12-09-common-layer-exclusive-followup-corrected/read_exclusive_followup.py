"""Independent reading of carrier_placement_exclusive_followup.json.

Standard library only: own CBOR reader, own check of the deterministic
encoding rules of RFC 8949 Section 4.2.1, own Sig_structure encoder
(RFC 9052 Section 4.4) and own Ed25519 verification (RFC 8032),
self-tested on RFC 8032 Section 7.1 test 1. The JSON file is read as
data. Nothing from the target repository is executed.

For each case the reader says what the signed bytes carry (citation in
the protected header, in the unprotected header, in the payload), checks
the signature, works out the five reporting fields from those facts and
the inputs given with the case, and compares them with the expected
fields in the file.

Usage: python3 -I read_exclusive_followup.py FILE.json [OUTPUT.txt]

With a second argument the same text is also written to that file with
LF line endings, so that the output is byte-identical on any system.
"""
import base64
import hashlib
import json
import sys

PINNED_SHA256 = "b2fc0e692bf3a6b29a8e0eca93bd321636bf5996e114c49c2b4e1936198f8716"

# ------------------------------------------------------------ Ed25519
P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)


def _add(a, b):
    A = (a[1] - a[0]) * (b[1] - b[0]) % P
    B = (a[1] + a[0]) * (b[1] + b[0]) % P
    C = 2 * a[3] * b[3] * D % P
    Dd = 2 * a[2] * b[2] % P
    E, F, G_, H = B - A, Dd - C, Dd + C, B + A
    return (E * F % P, G_ * H % P, F * G_ % P, E * H % P)


def _mul(s, pt):
    q = (0, 1, 1, 0)
    while s:
        if s & 1:
            q = _add(q, pt)
        pt = _add(pt, pt)
        s >>= 1
    return q


def _eq(a, b):
    return ((a[0] * b[2] - b[0] * a[2]) % P == 0
            and (a[1] * b[2] - b[1] * a[2]) % P == 0)


def _decode_point(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    if x2 == 0:
        return None if sign else (0, y, 1, 0)
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P:
        x = x * SQRT_M1 % P
    if (x * x - x2) % P:
        return None
    if (x & 1) != sign:
        x = P - x
    return (x, y, 1, x * y % P)


def _encode_point(pt):
    zi = pow(pt[2], P - 2, P)
    x, y = pt[0] * zi % P, pt[1] * zi % P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


G = _decode_point((4 * pow(5, P - 2, P) % P).to_bytes(32, "little"))


def ed25519_public_from_seed(seed):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return _encode_point(_mul(a, G))


def ed25519_verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64:
        return False
    A = _decode_point(pub)
    R = _decode_point(sig[:32])
    if A is None or R is None:
        return False
    s = int.from_bytes(sig[32:], "little")
    if s >= L:
        return False
    h = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(),
                       "little") % L
    return _eq(_mul(s, G), _add(R, _mul(h, A)))


# ------------------------------------------------------------ CBOR
class Tag:
    def __init__(self, tag, value):
        self.tag, self.value = tag, value


def _head(b, i):
    ib = b[i]
    mt, ai = ib >> 5, ib & 31
    i += 1
    if ai < 24:
        return mt, ai, i
    n = {24: 1, 25: 2, 26: 4, 27: 8}.get(ai)
    if n is None:
        raise ValueError("indefinite or reserved length at %d" % (i - 1))
    return mt, int.from_bytes(b[i:i + n], "big"), i + n


def cbor_item(b, i=0):
    if b[i] >> 5 == 7:
        # only false, true and nil in their one-byte form; a float such
        # as f9 0016 must not be read as nil
        if b[i] == 0xf6:
            return None, i + 1
        if b[i] in (0xf4, 0xf5):
            return b[i] == 0xf5, i + 1
        raise ValueError("unsupported simple value or float at %d" % i)
    mt, v, i = _head(b, i)
    if mt == 0:
        return v, i
    if mt == 1:
        return -1 - v, i
    if mt == 2:
        return bytes(b[i:i + v]), i + v
    if mt == 3:
        return b[i:i + v].decode("utf-8"), i + v
    if mt == 4:
        out = []
        for _ in range(v):
            x, i = cbor_item(b, i)
            out.append(x)
        return out, i
    if mt == 5:
        out = {}
        for _ in range(v):
            k, i = cbor_item(b, i)
            x, i = cbor_item(b, i)
            if k in out:
                raise ValueError("duplicate map key")
            out[k] = x
        return out, i
    if mt == 6:
        x, i = cbor_item(b, i)
        return Tag(v, x), i
    raise ValueError("bad major type")


def cbor_all(b):
    x, i = cbor_item(b, 0)
    if i != len(b):
        raise ValueError("trailing bytes")
    return x


def enc_head(mt, n):
    if n < 24:
        return bytes([(mt << 5) | n])
    for ai, size in ((24, 1), (25, 2), (26, 4), (27, 8)):
        if n < 1 << (8 * size):
            return bytes([(mt << 5) | ai]) + n.to_bytes(size, "big")
    raise ValueError("too long")


def enc_bstr(x):
    return enc_head(2, len(x)) + x


def enc_tstr(s):
    x = s.encode("utf-8")
    return enc_head(3, len(x)) + x


def to_be_signed(protected, payload):
    """RFC 9052 Section 4.4, Sig_structure for COSE_Sign1, empty aad."""
    return (enc_head(4, 4) + enc_tstr("Signature1") + enc_bstr(protected)
            + enc_bstr(b"") + enc_bstr(payload))


def open_sign1(raw):
    t = cbor_all(raw)
    if not isinstance(t, Tag) or t.tag != 18:
        raise ValueError("not tag 18")
    prot, unprot, payload, sig = t.value
    return prot, unprot, payload, sig, cbor_all(prot)


def pem_ed25519(pem):
    body = "".join(l for l in pem.strip().splitlines()
                   if not l.startswith("-----"))
    der = base64.b64decode(body)
    prefix = bytes.fromhex("302a300506032b6570032100")
    if len(der) != 44 or der[:12] != prefix:
        raise ValueError("not an Ed25519 SubjectPublicKeyInfo")
    return der[12:]


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------ strict form
def strict(b, i=0, where="$"):
    """(end, problems) for one item under RFC 8949 Section 4.2.1:
    shortest heads, definite lengths, map keys in bytewise order."""
    probs = []
    ib = b[i]
    mt, ai = ib >> 5, ib & 31
    j = i + 1
    if ai < 24:
        n = ai
    elif ai in (24, 25, 26, 27):
        size = 1 << (ai - 24)
        n = int.from_bytes(b[j:j + size], "big")
        j += size
        if mt != 7 and n < {24: 24, 25: 256, 26: 65536, 27: 1 << 32}[ai]:
            probs.append("%s: head longer than needed at offset %d" % (where, i))
    else:
        probs.append("%s: indefinite or reserved length at offset %d" % (where, i))
        return None, probs
    if mt in (0, 1, 7):
        return j, probs
    if mt in (2, 3):
        return j + n, probs
    if mt == 4:
        for k in range(n):
            j, p = strict(b, j, "%s[%d]" % (where, k))
            probs += p
            if j is None:
                return None, probs
        return j, probs
    if mt == 5:
        keys = []
        for k in range(n):
            ks = j
            j, p = strict(b, j, "%s.key%d" % (where, k))
            probs += p
            if j is None:
                return None, probs
            keys.append(bytes(b[ks:j]))
            j, p = strict(b, j, "%s.value%d" % (where, k))
            probs += p
            if j is None:
                return None, probs
        if keys != sorted(keys):
            probs.append("%s: map keys not in bytewise order" % where)
        return j, probs
    # a tag: its own head is checked above; keep those problems and add
    # the problems of the tagged item
    end, p = strict(b, j, where + ".tag")
    return end, probs + p


def is_strict(b):
    try:
        end, probs = strict(b)
    except (IndexError, KeyError):
        return False, ["not a complete CBOR item"]
    return end == len(b) and not probs, probs


# ------------------------------------------------------------ citations
def citation(value):
    """(state, digest) for a citation value: ONE when it is a list of
    exactly one map {1: -16, 2: 32-byte string}; MALFORMED otherwise."""
    if (not isinstance(value, list) or len(value) != 1
            or not isinstance(value[0], dict)
            or sorted(repr(k) for k in value[0]) != ["1", "2"]
            or value[0][1] != -16 or isinstance(value[0][1], bool)
            or not isinstance(value[0][2], bytes) or len(value[0][2]) != 32):
        return "MALFORMED", None
    return "ONE", value[0][2]


def in_map(m, key):
    if not isinstance(m, dict) or key not in m:
        return "ABSENT", None
    return citation(m[key])


# ------------------------------------------------------------ reporting
FIELDS = ("whole_statement_carriage", "authenticated_selected_citation_match",
          "match_scope", "protected_header_citation", "unprotected_citation")


def derive(selected, payload_state, facts, artifact):
    """Five fields from what the bytes carry. `facts` has the citation
    state and digest for the protected header, the unprotected header
    and the payload, whether the signature verified and over what, and
    whether the attached payload is in deterministic form."""
    prot, unprot, pay = facts["protected"], facts["unprotected"], facts["payload"]
    # Strict rule: an attached payload that is read for citations and is
    # not in deterministic form stops the evaluation. The profile block
    # of the file states this rule (deterministic_cbor_payloads).
    if facts["attached"] and not facts["payload_strict"]:
        return {"whole_statement_carriage": "REJECTED_NONCANONICAL_CBOR",
                "authenticated_selected_citation_match": "NOT_EVALUATED",
                "match_scope": "NONE",
                "protected_header_citation": "NOT_EVALUATED",
                "unprotected_citation": "NOT_EVALUATED"}
    out = {"unprotected_citation":
           "ABSENT" if unprot[0] == "ABSENT" else "PRESENT_IGNORED_AND_REPORTED"}
    if payload_state == "detached_signing_input_unavailable":
        # nil payload, bytes not held: nothing is authenticated and the
        # payload cannot be looked at
        out["protected_header_citation"] = (
            "ABSENT" if prot[0] == "ABSENT" else "READ_BUT_UNAUTHENTICATED")
        out["authenticated_selected_citation_match"] = "NOT_EVALUATED"
        out["match_scope"] = "NONE"
        out["whole_statement_carriage"] = "INDETERMINATE"
        return out
    out["protected_header_citation"] = (
        "ABSENT" if prot[0] == "ABSENT" else "AUTHENTICATED")
    both = prot[0] == "ONE" and pay[0] == "ONE"
    if selected == "payload":
        chosen, scope = pay, "PAYLOAD_CITATION_ONLY"
    else:
        chosen, scope = prot, "PROTECTED_HEADER_CITATION_ONLY"
    if chosen[0] == "ONE" and facts["signature"]:
        out["authenticated_selected_citation_match"] = (
            "MATCHES" if chosen[1] == artifact else "DOES_NOT_MATCH")
        out["match_scope"] = scope
    else:
        out["authenticated_selected_citation_match"] = "NOT_EVALUATED"
        out["match_scope"] = "NONE"
    if both and prot[1] == pay[1]:
        out["whole_statement_carriage"] = "NONCONFORMING_DUPLICATE_CARRIAGE"
    elif both:
        out["whole_statement_carriage"] = "NONCONFORMING_CONFLICTING_CARRIAGE"
    elif chosen[0] == "ONE":
        out["whole_statement_carriage"] = "CONFORMING"
    else:
        out["whole_statement_carriage"] = "NONCONFORMING"
    return out


# ------------------------------------------------------------ output
LINES = []
RESULTS = []


def say(s=""):
    LINES.append(s)


def check(ok, name, detail=""):
    RESULTS.append(bool(ok))
    say("%s  %s%s" % ("PASS" if ok else "FAIL", name,
                      ("  [" + detail + "]") if detail else ""))
    return bool(ok)


def flip(b, at):
    x = bytearray(b)
    x[at] ^= 1
    return bytes(x)


# What each case id is read as carrying: citation in the protected
# header, in the unprotected header, in the payload ("A", "B" or None),
# whether the payload is attached, and whether it is in strict form.
DESCRIBED = {
    "selected_payload_inspected_and_citation_matches":
        (None, None, "A", True, True),
    "dual_carrier_same_citation_under_exclusive_carriage":
        ("A", None, "A", True, True),
    "selected_payload_match_with_tampered_unprotected_header":
        (None, "B", "A", True, True),
    "dual_carrier_conflicting_citations_under_exclusive_carriage":
        ("A", None, "B", True, True),
    "noncanonical_cbor_carrier_rejected_strict":
        (None, None, "A", True, False),
    "section13_protected_ref_visible_payload_withheld":
        ("A", None, None, False, True),
}

# The inputs given with each case id (selected carrier, payload state),
# as read when this reader was written. In two cases a different
# selected carrier would give the same five fields, so the reader
# checks the given inputs themselves and not only what follows from them.
GIVEN = {
    "selected_payload_inspected_and_citation_matches":
        ("payload", "inspected_with_citation"),
    "dual_carrier_same_citation_under_exclusive_carriage":
        ("protected_header", "inspected_with_citation"),
    "selected_payload_match_with_tampered_unprotected_header":
        ("payload", "inspected_with_citation"),
    "dual_carrier_conflicting_citations_under_exclusive_carriage":
        ("protected_header", "inspected_with_citation"),
    "noncanonical_cbor_carrier_rejected_strict":
        ("payload", "noncanonical_cbor_rejected"),
    "section13_protected_ref_visible_payload_withheld":
        ("protected_header", "detached_signing_input_unavailable"),
}

# Deviations from deterministic form that the outer encoding of a
# statement is recorded as carrying. The non-canonical case writes its
# tag 18 in a two-byte head (d8 12). The first two runs of this reader
# missed that: problems found in a tag's own head were dropped.
OUTER_DEVIATIONS = {
    "noncanonical_cbor_carrier_rejected_strict":
        ["$: head longer than needed at offset 0"],
}

# SHA-256 of each signed statement as read at commit 883263d, before the
# file was revised. The revision is said to leave the statements as they
# were; the reader checks that.
STATEMENT_SHA256 = {
    "selected_payload_inspected_and_citation_matches":
        "9509f7a5c173f9f8288f9163c717827c050847263332568fa887ecc3cb2a98c6",
    "dual_carrier_same_citation_under_exclusive_carriage":
        "6c4011b97f3d47441ad553940ca4b5bd97dfb12465f5d427cff3a44707d5a2ff",
    "selected_payload_match_with_tampered_unprotected_header":
        "228962aa2cbe85c64f6e99c33831c9a015c77ab286e30d483f0f97a83aadcb21",
    "dual_carrier_conflicting_citations_under_exclusive_carriage":
        "4fcf45548934a2f33b157745bcd50f1f6da671843afa23ebf0b4ea91c44ae81f",
    "noncanonical_cbor_carrier_rejected_strict":
        "44a5182ea596c0183a96719e902f1a5c9879abe5c90a483260ac4d2440833d93",
    "section13_protected_ref_visible_payload_withheld":
        "e7e3504419c8f3aa0c6614643bb219e9faa1e024e5062c5922eb9ed83dd304f2",
}


def main(path, out_path=None):
    raw_file = open(path, "rb").read()
    say("file: %d bytes, sha256 %s" % (len(raw_file), sha(raw_file)))
    check(sha(raw_file) == PINNED_SHA256, "file digest equals the one posted to the list")
    d = json.loads(raw_file.decode("utf-8"))

    # RFC 8032 Section 7.1 test 1
    t_seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    t_pub = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
    t_sig = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
                          "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    check(ed25519_public_from_seed(t_seed) == t_pub and ed25519_verify(t_pub, b"", t_sig)
          and not ed25519_verify(t_pub, b"x", t_sig), "Ed25519 self-test, RFC 8032 Section 7.1 test 1")

    key = d["test_only_key"]
    pub = bytes.fromhex(key["public_key_raw_hex"])
    seed = hashlib.sha256(key["seed_label_ascii"].encode("ascii")).digest()
    check(seed.hex() == key["seed_hex"], "seed is the SHA-256 of the published label")
    check(ed25519_public_from_seed(seed) == pub, "public key follows from the seed")
    check(pem_ed25519(key["public_key_pem"]) == pub, "PEM carries the same public key")
    A = bytes.fromhex(d["cited_artifact_sha256_hex"])
    B = bytes.fromhex(d["other_artifact_sha256_hex"])
    check(hashlib.sha256(d["cited_artifact_utf8"].encode("utf-8")).digest() == A,
          "artifact A digest is the SHA-256 of its text")
    check(hashlib.sha256(d["other_artifact_utf8"].encode("utf-8")).digest() == B and A != B,
          "artifact B digest is the SHA-256 of its text and differs from A")
    prof = d["profile_for_these_cases"]
    label, pkey = prof["citation_header_label"], prof["payload_citation_key"]
    check(label == -70003 and pkey == "x-refs" and prof["exclusive_carriage"] is True
          and prof["inspectable_content_type"] == "application/cbor",
          "profile: label -70003, payload key x-refs, exclusive carriage, application/cbor")
    check(prof.get("deterministic_cbor_payloads") is True,
          "profile states that CBOR payloads must be in deterministic form")
    cases = d["cases"]
    ids = [c["id"] for c in cases]
    check(len(cases) == 6 and sorted(ids) == sorted(DESCRIBED), "six cases with the ids this reader knows")
    disclosed = bytes.fromhex(d["generator_disclosure"]["detached_payload_hex"])
    check(sha(disclosed) == d["generator_disclosure"]["detached_payload_sha256_hex"],
          "disclosed detached bytes have the published digest")
    name = {A: "A", B: "B"}
    kept = {}

    def read_case(c):
        cid = c["id"]
        raw = bytes.fromhex(c["statement_hex"])
        want = DESCRIBED.get(cid)
        check(sha(raw) == STATEMENT_SHA256.get(cid), "statement bytes are the ones read at 883263d")
        try:
            prot_b, unprot, payload, sig, prot = open_sign1(raw)
        except Exception as e:  # damaged input is a failed check, not a crash
            check(False, "decodes as COSE_Sign1 (tag 18, four elements)", repr(e))
            return
        check(isinstance(prot, dict) and isinstance(unprot, dict) and isinstance(sig, bytes)
              and len(sig) == 64, "decodes as COSE_Sign1 (tag 18, four elements)", "%d bytes" % len(raw))
        ok_outer, p_outer = is_strict(raw)
        ok_prot, p_prot = is_strict(prot_b)
        if p_outer:
            say("      outer encoding NOT in deterministic form (%s)" % "; ".join(p_outer))
        check(p_outer == OUTER_DEVIATIONS.get(cid, []) and ok_prot,
              "outer encoding as recorded for this case id, protected header in deterministic form",
              "; ".join(p_outer + p_prot))
        check(prot.get(1) == -8 and prot.get(3) == "application/cbor" and 15 in prot,
              "protected header: alg -8, content type application/cbor, CWT claims present")
        attached = payload is not None
        body = payload if attached else disclosed
        sig_ok = ed25519_verify(pub, to_be_signed(prot_b, body), sig)
        check(sig_ok, "signature verifies over the %s" %
              ("attached payload" if attached else "disclosed detached bytes"))
        ok_pay, p_pay = is_strict(body)
        try:
            pm = cbor_all(body)
        except Exception as e:
            pm = None
            check(False, "payload decodes as one CBOR item", repr(e))
        f_prot = in_map(prot, label)
        f_unprot = in_map(unprot, label)
        f_pay = in_map(pm, pkey)
        say("      protected header citation: %s%s" % (f_prot[0], " " + name.get(f_prot[1], "?") if f_prot[1] else ""))
        say("      unprotected header citation: %s%s" % (f_unprot[0], " " + name.get(f_unprot[1], "?") if f_unprot[1] else ""))
        say("      payload: %s, %s, citation under %r: %s%s" % (
            "%d bytes attached" % len(payload) if attached else "detached (nil), %d disclosed bytes" % len(disclosed),
            "deterministic form" if ok_pay else "NOT in deterministic form (" + "; ".join(p_pay) + ")",
            pkey, f_pay[0], " " + name.get(f_pay[1], "?") if f_pay[1] else ""))
        got = (name.get(f_prot[1]) if f_prot[0] == "ONE" else None,
               name.get(f_unprot[1]) if f_unprot[0] == "ONE" else None,
               name.get(f_pay[1]) if f_pay[0] == "ONE" else None,
               attached, ok_pay)
        check(want is not None and got == want and "MALFORMED" not in (f_prot[0], f_unprot[0], f_pay[0]),
              "the bytes carry what the case id says")
        given = c["given"]
        sel, state = given["selected_carrier"], given["payload_state"]
        state_ok = {
            "inspected_with_citation": attached and ok_pay and f_pay[0] == "ONE",
            "noncanonical_cbor_rejected": attached and not ok_pay,
            "detached_signing_input_unavailable": not attached,
        }.get(state, False)
        check(sel in ("payload", "protected_header") and state_ok,
              "given inputs agree with the bytes", "%s, %s" % (sel, state))
        check(sorted(given) == ["payload_state", "selected_carrier"] and GIVEN.get(cid) == (sel, state),
              "given inputs are the ones recorded for this case id")
        facts = {"protected": f_prot, "unprotected": f_unprot,
                 "payload": f_pay if attached else ("UNOBSERVED", None),
                 "attached": attached, "payload_strict": ok_pay, "signature": sig_ok}
        mine = derive(sel, state, facts, A)
        exp = c["expected"]
        check(sorted(exp) == sorted(FIELDS), "expected has the five reporting fields")
        for f in FIELDS:
            check(mine[f] == exp.get(f), "%s = %s" % (f, exp.get(f)),
                  "" if mine[f] == exp.get(f) else "reader derives %s" % mine[f])
        kept[cid] = (raw, prot_b, unprot, payload, sig, prot, pm)

    for c in cases:
        say()
        say("== %s" % c.get("id"))
        try:
            read_case(c)
        except Exception as e:  # damaged input is a failed check, not a crash
            check(False, "case can be read", repr(e))

    say()
    say("== controls")
    def run_controls(k):
        raw, prot_b, unprot, payload, sig, prot, pm = k["selected_payload_inspected_and_citation_matches"]
        base_payload = payload
        check(not ed25519_verify(pub, to_be_signed(prot_b, flip(payload, len(payload) - 1)), sig),
              "payload-selected case: one bit changed in the payload citation breaks the signature")
        raw, prot_b, unprot, payload, sig, prot, pm = k["dual_carrier_same_citation_under_exclusive_carriage"]
        check(prot[label][0][2] == pm[pkey][0][2] == A and payload == base_payload,
              "same-citation case: both carriers hold the same 32 bytes; payload equals the first case's")
        idx = prot_b.find(A)
        check(idx > 0 and not ed25519_verify(pub, to_be_signed(flip(prot_b, idx), payload), sig),
              "same-citation case: one bit changed in the protected citation breaks the signature")
        raw, prot_b, unprot, payload, sig, prot, pm = k["selected_payload_match_with_tampered_unprotected_header"]
        check(ed25519_verify(pub, to_be_signed(prot_b, payload), sig) and unprot[label][0][2] == B,
              "unprotected-header case: the signature does not cover the unprotected citation (it cites B and the signature still verifies)")
        raw, prot_b, unprot, payload, sig, prot, pm = k["dual_carrier_conflicting_citations_under_exclusive_carriage"]
        check(prot[label][0][2] == A and pm[pkey][0][2] == B,
              "conflicting case: protected header cites A, payload cites B")
        raw, prot_b, unprot, payload, sig, prot, pm = k["noncanonical_cbor_carrier_rejected_strict"]
        shortest = payload[:1] + payload[2:] if payload[1:3] == b"\x18\x01" else None
        check(shortest == base_payload,
              "non-deterministic case: writing the first map key in its shortest form gives the first case's payload")
        check(shortest is not None and not ed25519_verify(pub, to_be_signed(prot_b, shortest), sig),
              "non-deterministic case: the signature is over the bytes as sent, not over the shortest form")
        raw, prot_b, unprot, payload, sig, prot, pm = k["section13_protected_ref_visible_payload_withheld"]
        check(payload is None and not ed25519_verify(pub, to_be_signed(prot_b, b""), sig),
              "detached case: payload is nil and the signature does not verify over empty bytes")
        check(isinstance(pm, dict) and pkey not in pm,
              "detached case: the disclosed bytes carry no citation under %r" % pkey)

    try:
        if len(kept) == 6:
            run_controls(kept)
        else:
            check(False, "controls need all six cases decoded")
    except Exception as e:  # damaged input is a failed check, not a crash
        check(False, "controls can be run", repr(e))

    say()
    say("== notes (not counted)")
    say("1. The same-digest case and the conflicting-digest case now have")
    say("   different expected values for whole_statement_carriage, so the five")
    say("   fields tell them apart.")
    say("2. The profile block now states the deterministic form rule that the")
    say("   expected values of noncanonical_cbor_carrier_rejected_strict rest on.")
    say("   Its note cites RFC 8949 Section 4.2; this reader checks the core")
    say("   requirements of Section 4.2.1.")
    say("3. In noncanonical_cbor_carrier_rejected_strict the tag 18 of the")
    say("   statement is also written in a two-byte head (d8 12). That is outside")
    say("   the payload, so the profile rule does not cover it, and the expected")
    say("   fields do not depend on it.")
    say()
    say("%d of %d checks pass" % (sum(RESULTS), len(RESULTS)))
    text = "\n".join(LINES) + "\n"
    sys.stdout.write(text)
    if out_path:
        with open(out_path, "wb") as f:
            f.write(text.encode("utf-8"))
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sys.dont_write_bytecode = True
    sys.exit(main(*sys.argv[1:]))
