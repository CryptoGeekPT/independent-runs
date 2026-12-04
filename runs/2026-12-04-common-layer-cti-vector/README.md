# cti_collision vector, read independently (4 December 2026)

## Target

- Repository: https://github.com/titan-capital-forensics/scitt-common-layer-interop
- Commit: `b39f802f40d9a663d7f6b8547baca46b0e632bdb`
- File: `vectors/open_issue_8_9_vectors.json`, 8210 bytes as committed,
  SHA-256 `e2ea74154bd1b63b03c6d0e19ed55b00df2caea1b02d0f32646a412b95e5cce8`
- Entry read: `tmif_detached_and_cti` / `cti_collision`

The vector was posted to the SCITT list for draft-mih-scitt-common-layer-00:
https://mailarchive.ietf.org/arch/msg/scitt/ZAw2k0sQ-OknRNInWXrtIazOulU/

## Method

`check_cti_vector.py` reads the JSON file as data. It uses the Python
standard library only, with its own CBOR decoding, its own Sig_structure
encoding (RFC 9052, Section 4.4, empty external_aad) and its own Ed25519
verification (RFC 8032), self-tested on RFC 8032, Section 7.1, test 1.
No code from the target repository was run.

## Run

    git clone https://github.com/titan-capital-forensics/scitt-common-layer-interop.git
    git -C scitt-common-layer-interop checkout b39f802f40d9a663d7f6b8547baca46b0e632bdb
    python3 -I check_cti_vector.py scitt-common-layer-interop/vectors/open_issue_8_9_vectors.json

`output.txt` is the output of that run on the operator's Windows machine,
Python 3.13. Git there converted the file's 85 line endings to CRLF on
checkout, so the file read was 8295 bytes (8210 + 85), SHA-256
`1445d0cd291b25ab159e86de1d803bdaebe995335965555dc56a0c46763e914a`.
The content is the same; converting the committed file to CRLF gives
that digest. On a checkout without conversion the reader prints 8210
bytes and `e2ea7415...cce8`, and the other lines are unchanged.

## Result

16 of 16 checks pass.

- s1 and s2 carry the same iss, sub and cti (`0102030405060708090a0b0c0d0e0f10`),
  with identical protected header bytes and an empty unprotected header.
- The payloads differ: artifact-version `1.0.0` and `1.0.0-malicious-patch`.
- Both signatures verify under the published key; the s1 signature does
  not verify over the s2 content.
- The SHA-256 of each envelope matches the value published in the vector.
- The ToBeSigned digests differ:
  - s1 `1d3d390f9a53198c9dd04618671f56a8409d390ede26dd9e020692b8e8accb6a`
  - s2 `f7ebdddaff83a20dbe94c6319248196baf1ede8aa75a13345894aacf121151cc`

A reference by cti alone selects both statements. A reference by
ToBeSigned digest selects one.

## Not checked

- The other entries in the file (outer framing variants, the detached
  TMIF payload).
- The Python and Rust verifiers in the target repository.
- The vector has no statement that refers to the shared cti, so this run
  shows the premise, not a reference being resolved. The keys in the
  target's generator are created on each run; the JSON file at this
  commit is the fixed artifact.

## Other readings

- Ziya Yetis read the same vector with a reader of his own and reports
  the same two ToBeSigned digests:
  https://github.com/financeratecalc/financeratecalc.github.io/tree/main/interop/scitt-common-layer

## Files

See `SHA256SUMS`.
