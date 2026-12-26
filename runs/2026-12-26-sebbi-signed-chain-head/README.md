# Signed chain heads on a sebbi.pro consistency proof (26 December 2026)

## Target

On 21 December 2026 a check of sebbi.pro's public consistency proof from
size 76188 to size 91229 showed that the proof left the newer size open.
The run of 23 December in this repository measured it: the same proof
and roots verify for 16384 newer sizes, 81921 to 98304.

On 24 December 2026 the operator of sebbi.pro, Justin Dobson, wrote that
the fix was live: the consistency proof now carries a signed head at
both ends, with the size and the root signed together, and for 76188 to
91229 only 91229 is accepted. The rules are at
https://sebbi.pro/x/chainhead/spec (format `sebbi-chain-head/1`).

This run reads those signed heads.

## Method

`read_chain_head.py` uses the Python standard library only. Ed25519
(RFC 8032), the CBOR decoder with its deterministic-form check
(RFC 8949, section 4.2.1), the COSE Sig_structure (RFC 9052) and the
consistency check (RFC 9162, section 2.1.4.2) are written in it. No code
from the service was executed.

Before reading the inputs the reader checks its own parts: one RFC 8032
test vector, the deterministic-form check on every CBOR type the format
uses (a short form that must pass and a valid longer form that must be
flagged, tags included), and the consistency check on every pair of
sizes up to 40 on a tree built in the script.

Inputs, in `inputs/`, fetched on 26 December 2026 at 13:57 UTC unless
noted, and not edited:

| File | Source |
| --- | --- |
| `proof-76188-91229.json` | https://sebbi.pro/x/consistency/proof?first=76188&second=91229 |
| `root.json` | https://sebbi.pro/x/consistency/root |
| `scitt-keys.json` | https://sebbi.pro/.well-known/scitt-keys (same bytes as in the run of 21 December) |
| `consistency-proof-76188-91229-of-21-dec.json` | the proof as served on 21 December, from the run of 23 December |
| `chainhead-spec.json` | https://sebbi.pro/x/chainhead/spec, fetched at 13:28 UTC |
| `consistency-spec.json` | https://sebbi.pro/x/consistency/spec |

The two spec files are kept for reference. The reader does not open
them.

For each signed head the reader follows the service's own "how to
check": it verifies the COSE_Sign1 signature over the detached payload
with the key the `kid` names, takes the size and the root from the
signed payload and not from the JSON beside it, and then runs the
RFC 9162 check with those values.

## Run

    python3 -I read_chain_head.py inputs report.txt

The report is written by the script with LF line endings. The run takes
about 20 seconds and gives the same bytes each time.

## Result

All 51 checks pass.

- **Key.** The key set holds one Ed25519 key. Its `kid` is the RFC 9679
  thumbprint, recomputed here.
- **Heads.** The three signed heads (older and newer end of the proof,
  and the current tip) are COSE_Sign1 with tag 18 and a detached
  payload. Envelope, protected header and payload are in deterministic
  CBOR form. Each signature verifies. The JSON beside each head agrees
  with its signed payload.
- **Consistency.** With the sizes and roots taken from the signed
  payloads, the RFC 9162 check verifies for (76188, 91229).
- **What changed and what did not.** The 15 proof hashes and both roots
  are the ones served on 21 December. The proof and roots alone still
  verify for 16384 newer sizes, 81921 to 98304. With the size taken from
  the signed payload, one newer size is left, 91229. The signature of
  that head fails for every other size tried in the range (413 sizes,
  both ends and both neighbours included).

## Observations

1. The heads are signed when they are asked for. The three heads carry
   the same `iat`, 2026-12-26T13:57:57Z, the second of the request,
   including the head for size 76188, a size the log passed before
   21 December. A head says what the service states now about a size.
   It does not say when the log had that size. The spec says the same
   and points to a Bitcoin anchor for time. The older root here is the
   one the run of 21 December followed to Bitcoin block 979731.
2. The signature does not change what the Merkle proof fixes. The
   RFC 9162 check would pass just as well with a head that gave this
   newer root another size between 81921 and 98304. What prevents it is
   that the service would have to sign that head. The spec names one
   kind of proof of misbehaviour: two valid heads with the same size and
   different roots. Two valid heads with the same root and different
   sizes are the case that matters for this gap, and the spec does not
   name it.
3. The `digest` field beside each head is the SHA-256 of the COSE
   envelope. Because `iat` is inside the signed payload and the
   protected header, the envelope and its digest change with every
   request. Two holders comparing heads have to compare size and root.
4. The key is the one that signs the service's SCITT receipts (same key
   set file as on 21 December). The heads are set apart from receipts by
   the content type `application/sebbi-chain-head+cbor` and the CWT
   claim `sub` = `chain-head` in the protected header.

## Not checked

- The roots themselves. No leaves were fetched, so neither root was
  recomputed from the log.
- Consistency from 91229 to the current tip, 97977. No proof for that
  pair was fetched.
- Whether the service gives the same size and root for a size on every
  request. One request was made.
- Whether the key was the service's key at any earlier time. The key
  set was read today.
- `iat` against any clock other than the service's own.
- CBOR floats and simple values other than false, true and null. The
  format does not use them and the reader refuses them.

## Files

- `read_chain_head.py`: the reader.
- `inputs/`: the six files listed above.
- `report.txt`: the output.
- `SHA256SUMS`: digests of the files in this folder.
