# ERC-8281 (OCP) independent normative derivation

Candidate v1.1

The independent normative derivation was offered and accepted before work began.

## Result

The specification decides **32 of 33 cases**. All 32 agree with the suite,
including six passing envelopes, 25 rejections and one constants check.
Vector 31 depends on how the fixture represents the receipt. Both readings
were computed before comparison.

| Fixture model | Vector 31 | Agreement with the suite |
| --- | --- | --- |
| Receipt indexed by `tx_hash` | Reject (L135) | **33/33** |
| Receipt supplied as the endpoint's direct response | Accept (L146-L154) | **32/33** |

The following table covers the 32 cases common to both readings.

| Outcome | Vector IDs | Deciding specification lines |
| --- | --- | --- |
| Accept | 01, 02, 03, 15, 21, 22 | L146-L154, with L115, L138 and L90 for 15, 21 and 22 |
| Reject on recomputation | 03b, 04 | L84, L148-L149 |
| Reject on the selected digest | 05, 20 | L113-L115, L136, L139, L150 |
| Reject on committer or block number | 06, 07 | L151, L152 respectively |
| Reject on the hash registry | 08 | L82, L148 |
| Reject on endpoint or receipt | 09, 16, 32 | L135 |
| Reject on position or emitter | 10, 11 | L136, L137 respectively |
| Reject on topics | 17, 18, 19 | L138 |
| Reject on block hash comparison | 12 | L142 |
| Reject on committer checksum | 13 | L117 |
| Reject on version | 23, 24 | L129 |
| Reject on field format | 25, 26, 27, 28, 29, 30 | L108, L109, L111, L112, L113, L127 respectively |
| Match constants | 14 | L58-L66 |

L158 requires rejection on any failed assertion. Each entry in
`output.json` gives the decision, reason, line references and intermediate
values reached before the decision. In `comparison.json`, agreement requires
the verdict and, where applicable, the rejection reason or both constants.
The top-level fields in both JSON files record the indexed lookup.
The `unconditional_response` fields record the direct response for vector 31
and the corresponding suite total. The replay prints the top-level count
and checks both readings byte for byte.

## Source and exposure

The sole source of verification rules is the
[specification](https://github.com/ethereum/ERCs/blob/0986f3adf0f888f07df8d5be05e8a44c5bc38558/ERCS/erc-8281.md#L32-L168).
The [suite](https://github.com/ethereum/ERCs/blob/0986f3adf0f888f07df8d5be05e8a44c5bc38558/assets/erc-8281/test-vectors.json)
supplies inputs and the later comparison target. Line numbers start at the
first line of the Markdown front matter and include blank lines. The supplied
manifest identifies commit `0986f3adf0f888f07df8d5be05e8a44c5bc38558`.
No moving branch or network lookup enters the calculation.

| Material | SHA-256 |
| --- | --- |
| ERC-8281-INPUTS-v1.zip | `30e70a83102239d4964c9bc906c04a0a0d121590562f323fa7b8f28e272bce5c` |
| erc-8281.md | `4bbc331b7fed0ddbf1e5673bdd858ceb525c39982d44acc2d00809c860fd933b` |
| assets/test-vectors.json | `850b2c96e3f357c51e6cae09e1825069a8ee088690e6b95dfb14eeb5e51fcef8` |
| Input projection | `3020dfd44cec641518ed82aabcab2a491a4fc853678d0e1187d9ba1e9a09cfb8` |
| Frozen derive.py | `7ed2a29ddabcee2d7aad11a2911d7061c5197be21141e121ad1fd805515948c8` |
| Frozen output.json | `2a4e11eebbcc1732fc907116daade2a1690e0c32b6ad2626c04972c23ee0ddfd` |

Before the freeze I saw the archive listing, the manifest, the full Markdown
(including the embedded interface and the test descriptions at L196-L231),
the JSON key structure, field presence, IDs and projected inputs. I read
L230, which describes case 31 as "no receipt returned for `tx_hash`",
before choosing the indexed lookup model. The description discloses the
intended outcome. The key inventory also exposed which rows carried a
rejection field. The calculation was independent with that exposure.

A separate JSON reader parsed the suite and selected input fields by name.
Only IDs, observation hex, envelopes, fixtures and the two signature strings
entered the projection. No values of name, note, rule, expect, reject_reason,
suite metadata or supplied constant answers were inspected before the freeze.
The derivation process receives the Markdown and this projection only. Its
branches depend on input structure and values, with IDs used for alignment.

I froze the projection, derivation and output by SHA-256 after reproducing the
output in both Python modes. I then inspected the expected values and wrote
the comparison. The hashes identify the frozen bytes. They provide no
independent evidence of timing. I did not inspect or run the contents of
verify.mjs, run_vectors.mjs, ObservationCommitment.sol or
IObservationCommitment.sol. After the freeze the integrity checks processed
their raw bytes for length, SHA-256 and Git blob identity only.

## Findings and interpretation

### F1. Receipt identity in vector 31

Extraction step 1
([L135](https://github.com/ethereum/ERCs/blob/0986f3adf0f888f07df8d5be05e8a44c5bc38558/ERCS/erc-8281.md#L135))
requires the verifier to fetch a receipt for `tx_hash` and fail if none
is returned. It contains no assertion that the returned receipt belongs
to the requested transaction. L160 states that the procedure authenticates
`tx_hash` relative to the endpoint.

Vector 31 supplies a non-null receipt whose `transactionHash` consists of
32 bytes of 0xab. The requested `tx_hash` starts with 0x2ad1a7bb.

* **Indexed lookup.** The fixture holds one receipt indexed by its decoded
  transaction hash. The requested key has no entry. Extraction fails at
  L135 and L158 requires rejection.
* **Direct response.** The supplied receipt is the endpoint's answer to
  the request. The status, log and block checks succeed. All assertions
  pass under L146-L154.

An explicit assertion in step 1 that the receipt's `transactionHash`
matches the requested `tx_hash` would make vector 31 decidable from the
text alone. Both readings would yield rejection.

### F2. Optional field and unknown fields. Vectors 12, 22 and 30

A reading confined to the required object at L90-L104 would ignore every
other key, including block_hash. That would let 12 and 30 pass. Reading
the complete schema includes the optional field at L119-L127 and the
explicit comparison at L142. Those specific requirements decide the two
rejections. Vector 22 passes either way because x_note remains unknown.
This wording issue is resolved by the later clauses.

### F3. Address padding. No distinguishing vector

L140 places the address in the low 20 bytes of a 32-byte topic. A decoder
can take those bytes alone or require the high 12 bytes to be zero as a
canonical encoding check. The text gives no explicit high-byte rejection
test. The calculation takes the low 20 bytes. Every selected committer
topic reaching that step has zero high bytes. A nonzero high byte would
separate these readings.

### F4. Rejection diagnostics. Vectors 09 and 30

L158 determines rejection without specifying error names or a priority
among multiple defects. The record checks envelope syntax before the
invariant, then follows the extraction order. Vector 09 fails status at
L135 and has no selectable log at L136. Vector 30 fails length at L127
before a 32-byte comparison at L142 is possible. Reporting all defects
or the first failure can change diagnostics. Neither changes the verdict.
The reason mapping in compare.py translates predicates by meaning. It is
independent of vector IDs.

## Calculation boundary

* The script implements erc8281/1 only (L129). It applies ERC-55 as invoked
  at L110 and L117, hashing the lowercase hexadecimal address without its
  prefix. It decodes fixture quantities as hex and envelope integers as
  decimal. The observations are the exact bytes decoded from observation_hex.
* Keccak-256 uses a local Keccak-f[1600] implementation, a 136-byte rate
  and the Keccak 0x01 suffix. Every run checks the empty message, event
  topic (L62) and four-byte selector (L66) with explicit failures that
  remain active under optimization. Vector 14 computes both signatures
  separately. The comparison checks the vector and suite literals.
* SHA-256 and BLAKE2b with digest_size=32 use hashlib. For 03 and 03b the
  same bytes produce the same H_prime. The digest in 03b equals the first
  32 bytes of BLAKE2b-512, which L84 excludes. L149 decides rejection.
* Selection uses the receipt array. In 15, position zero works despite
  logIndex 0x7. In 20 the second log cannot rescue the first, even though
  both carry logIndex 0x0 (L115, L136). L138 excludes data from the check
  in 21. No live chain, finality, caller identity or contract behavior was
  verified (L154-L160). This record covers the pinned cases only.

## Reproduction

Use a POSIX shell and Python 3.8 or later with the standard library.
Run from the extracted candidate directory. Supply the original input ZIP
or the extracted directory containing PINS.txt. The input archive is
separate from this candidate.

```sh
sh reproduce.sh --test ERC-8281-INPUTS-v1.zip normal
sh reproduce.sh -O --test ERC-8281-INPUTS-v1.zip optimized
cmp normal/output.json optimized/output.json
cmp normal/comparison.json optimized/comparison.json
```

The first invocation uses python3 -I and the second uses python3 -I -O
throughout. Without a destination the script checks both files in memory
against the distributed bytes. With a destination it also saves identical
copies and refuses to replace differing files. Omit `--test` for a plain
replay. A pin failure exits 2 with empty stdout. The full replay authenticates
the manifest and all six files, plus the archive itself in ZIP mode.

To inspect the separation directly with the extracted inputs, run

```sh
src=ERC-8281-INPUTS-v1
sh reproduce.sh --project "$src/assets/test-vectors.json" > inputs.json
python3 -I derive.py "$src/erc-8281.md" inputs.json > derived.json
python3 -I compare.py "$src/assets/test-vectors.json" derived.json > checked.json
cmp derived.json output.json
cmp checked.json comparison.json
```

The standalone `--project` experiment accepts an object ending in a closing
brace with at most one final LF. It pins the canonical projection only.
Use this mode with a copy whose expected values have been replaced, then
run derive.py and compare its output byte for byte. Full replay and
compare.py require the original suite. The projection uses sorted keys,
two-space indentation, ASCII escapes and one final LF.

The built-in tests replace expectations, labels, annotations, suite metadata
and the two supplied constant answers with unrelated JSON values. They
also append an LF to each of the two inputs to each Python script in turn
and require exit 2 with empty stdout. Additional checks before packaging
covered the ZIP, the seven extracted files, the standalone projection
source and the four Python argument positions. Each was tested with one
appended NUL, LF, space and ASCII x in both modes (104 executions).
All authored files use ASCII and LF. SHA256SUMS covers the six other files.
