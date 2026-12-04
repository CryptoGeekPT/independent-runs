#!/usr/bin/env python3
"""Independent check of the cti_collision vector in
titan-capital-forensics/scitt-common-layer-interop, file
vectors/open_issue_8_9_vectors.json.

Standard library only. Reads the JSON as data; runs none of the
repository's code. Own CBOR reader, own Sig_structure encoder,
own Ed25519 verifier (RFC 8032), self-tested on RFC 8032 test 1.

Usage: python3 -I check_cti_vector.py <path-to-open_issue_8_9_vectors.json>
"""
import base64
import hashlib
import json
import sys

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


G = _decode_point((4 * pow(5, P - 2, P) % P).to_bytes(32, "little"))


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
    if mt == 7:
        if v == 22:
            return None, i
        if v in (20, 21):
            return v == 21, i
        raise ValueError("unsupported simple/float")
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


# ------------------------------------------------------------ checks
RESULTS = []


def check(ok, name, detail=""):
    RESULTS.append(bool(ok))
    print("%s  %s%s" % ("OK  " if ok else "FAIL", name,
                        ("  " + detail) if detail else ""))


def pem_ed25519(pem):
    body = "".join(l for l in pem.strip().splitlines()
                   if not l.startswith("-----"))
    der = base64.b64decode(body)
    prefix = bytes.fromhex("302a300506032b6570032100")
    if len(der) != 44 or der[:12] != prefix:
        raise ValueError("not an Ed25519 SubjectPublicKeyInfo")
    return der[12:]


def open_sign1(raw):
    t = cbor_all(raw)
    if not isinstance(t, Tag) or t.tag != 18:
        raise ValueError("not tag 18")
    prot, unprot, payload, sig = t.value
    claims = cbor_all(prot)
    return prot, unprot, payload, sig, claims


def main(path):
    # self-test: RFC 8032, Section 7.1, TEST 1 (empty message)
    t_pub = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a"
                          "0ee172f3daa62325af021a68f707511a")
    t_sig = bytes.fromhex("e5564300c360ac729086e2cc806e828a"
                          "84877f1eb8e5d974d873e06522490155"
                          "5fb8821590a33bacc61e39701cf9b46b"
                          "d25bf5f0595bbe24655141438e7a100b")
    check(ed25519_verify(t_pub, b"", t_sig), "self-test RFC 8032 test 1")
    check(not ed25519_verify(t_pub, b"x", t_sig),
          "self-test RFC 8032 test 1, changed message refused")

    raw_file = open(path, "rb").read()
    print("vector file  %d bytes  sha256 %s"
          % (len(raw_file), hashlib.sha256(raw_file).hexdigest()))
    data = json.loads(raw_file)
    sect = data["tmif_detached_and_cti"]
    vec = sect["cti_collision"]
    pub = pem_ed25519(sect["tmif_pub_pem"])
    s1 = bytes.fromhex(vec["s1_hex"])
    s2 = bytes.fromhex(vec["s2_hex"])

    p1, u1, pl1, g1, c1 = open_sign1(s1)
    p2, u2, pl2, g2, c2 = open_sign1(s2)
    cl1, cl2 = c1.get(15, {}), c2.get(15, {})

    check(cl1.get(1) == cl2.get(1), "same iss", repr(cl1.get(1)))
    check(cl1.get(2) == cl2.get(2), "same sub", repr(cl1.get(2)))
    check(cl1.get(7) == cl2.get(7)
          and cl1.get(7) == bytes.fromhex(vec["shared_cti_hex"]),
          "same cti, equal to shared_cti_hex", cl1.get(7).hex())
    check(p1 == p2, "identical protected header bytes")
    check(u1 == {} and u2 == {}, "unprotected header empty in both")
    check(pl1 != pl2, "payloads differ",
          "%d vs %d bytes" % (len(pl1), len(pl2)))
    v1 = cbor_all(pl1).get(3)
    v2 = cbor_all(pl2).get(3)
    print("      artifact-version  s1=%r  s2=%r" % (v1, v2))

    tbs1, tbs2 = to_be_signed(p1, pl1), to_be_signed(p2, pl2)
    check(ed25519_verify(pub, tbs1, g1), "s1 signature valid")
    check(ed25519_verify(pub, tbs2, g2), "s2 signature valid")
    check(not ed25519_verify(pub, tbs2, g1),
          "s1 signature does not verify over s2 content")

    h1, h2 = hashlib.sha256(s1).hexdigest(), hashlib.sha256(s2).hexdigest()
    check(h1 == vec["s1_sha256_0xa0"], "s1 sha256 of envelope as published", h1)
    check(h2 == vec["s2_sha256_0xa0"], "s2 sha256 of envelope as published", h2)
    d1 = hashlib.sha256(tbs1).hexdigest()
    d2 = hashlib.sha256(tbs2).hexdigest()
    check(d1 != d2, "ToBeSigned digests differ")
    print("      ToBeSigned  s1=%s" % d1)
    print("      ToBeSigned  s2=%s" % d2)

    # what each kind of reference selects among {s1, s2}
    cands = {"s1": (cl1.get(7), d1), "s2": (cl2.get(7), d2)}
    by_cti = [k for k, (c, _) in cands.items() if c == cl1.get(7)]
    by_tbs = [k for k, (_, d) in cands.items() if d == d1]
    check(by_cti == ["s1", "s2"], "a reference by cti alone selects both",
          ",".join(by_cti))
    check(by_tbs == ["s1"], "a ToBeSigned digest reference to s1 selects one",
          ",".join(by_tbs))

    n_ok = sum(RESULTS)
    print("%d of %d checks pass" % (n_ok, len(RESULTS)))
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
