# ERC-8281 independent normative derivation

Delta for ethereum/ERCs#2402 | 2026-12-19 | Candidate v1.0

## Result

All three fixture readings agree with the head suite on **34/34 verdicts**.
Six envelopes pass, 27 fail, and ID 14 matches both constants. Head L135
settles the verdict for ID 31. The reason for rejecting IDs 31 and 34
depends on what the fixture provider returns.

| Fixture reading | Verdicts | Rejection reasons | Full agreement | Difference from suite |
| --- | --- | --- | --- | --- |
| Direct response | 34/34 | 26/27 | 33/34 | 31, reason only |
| Indexed lookup | 34/34 | 26/27 | 33/34 | 34, reason only |
| Indexed lookup with override | 34/34 | 27/27 | 34/34 | None |

Full agreement counts a case only when the verdict and any applicable
reason or constant values agree. The ERC defines assertions. The suite
supplies the diagnostic labels. The three readings have equal standing
in this record. Agreement with a label cannot establish a fixture rule.

## Text delta

Line numbers count from the first line of front matter, including blank
lines. Unqualified references below use the head blob.

| Base | Head | Change |
| --- | --- | --- |
| L133 | L133 | Adds `transactionHash` to the fields defined by the execution APIs. |
| L135 | L135 | Requires the returned receipt's `transactionHash` to equal `tx_hash` as 32 decoded bytes. A mismatch fails extraction. |
| After L231 | L232 | Adds test description 33 for a receipt belonging to another transaction. Its JSON ID is `34`. |

These are all the edits. Base L232-L261 move to head L233-L262 unchanged.
L160 still makes authentication relative to the endpoint. The new check
can detect a wrong transaction hash in the response. It cannot establish
the truth of other data supplied by the same endpoint.

## Vector delta

All 33 earlier JSON entries are unchanged. The suite includes ID `03b`.
The new entry has ID `34`, and there is no ID `33`. The two sides were
evaluated against their own Markdown and projected inputs.

| Reading | Base 31 | Head 31 | Head 34 (new) |
| --- | --- | --- | --- |
| Direct response | Accept, L154 | Reject, hash mismatch, L135 | Reject, hash mismatch, L135 |
| Indexed lookup | Reject, no receipt, L135 | Reject, no receipt, L135 | Reject, no receipt, L135 |
| Indexed lookup with override | Reject, no receipt, L135 | Reject, no receipt, L135 | Reject, hash mismatch, L135 |

Only **31 under direct response** changes among the existing cases. Base
L135 had no separate receipt hash assertion. All base checks passed under
that reading. At head the returned hash fails L135 and L158 requires
rejection. Neither indexed reading changes a shared verdict or reason.
There are no reason-only changes between revisions for a fixed reading.
The remaining 32 shared cases retain their verdicts and reasons throughout.
ID 34 has no base result.

## Findings on the fixture fields

### F1. What does `fixtures.receipt` represent?

L133 defines the source of the RPC field meanings. L135 describes a fetch
and distinguishes absence from a returned receipt with the wrong hash.
Neither specifies how an offline object becomes an endpoint response.

* In `direct`, the provider returns the receipt object as supplied.
* In `indexed`, the object is the sole entry in an index keyed by its
  decoded transaction hash. A missing key yields no receipt.
* In `indexed_with_override`, that same index applies unless the fixture
  explicitly selects direct return as described in F2.

IDs 31 and 34 request a hash starting with `0x2ad1a7bb`. The supplied
receipt's hash is 32 bytes of `0xab`. An index miss fails the absence
clause of L135. Direct return reaches the new comparison and fails the
mismatch clause of the same line. The distinction affects base 31's
verdict and head 31's and 34's diagnostics. ID 27 fails the envelope's
lowercase requirement at L111 before any lookup. Its case difference
does not exercise the new decoded comparison.

### F2. Does `fixtures.provider_mode` change the lookup?

After removing the ID and `provider_mode`, the projected inputs for 31
and 34 are identical. Only 34 carries `provider_mode: return_fixture`.
The specification does not define this field, its default or its effect.
L90 governs extra envelope fields. This field sits outside the envelope.

The direct and indexed readings each use a uniform convention. The third
reading interprets `return_fixture` as an instruction to return the object
even on an index miss. This interpretation changes the reason for 34
relative to uniform indexing. In that case the verifier actually exercises
the new comparison. Under uniform indexing neither 31 nor 34 reaches it.

The suite labels 31 as `receipt_not_found` and 34 as
`receipt_tx_hash_mismatch`. Those labels distinguish the two failure paths.
The fixture convention that produces both labels is an assumption about
the provider. L135 supplies the decision once the response is known.

## Sources and exposure

| Revision of ethereum/ERCs | Normative source | Fixture source |
| --- | --- | --- |
| Head `3e39794` | [Markdown](https://github.com/ethereum/ERCs/blob/3e3979472064f2135593fea18b2e458fe08d0a4a/ERCS/erc-8281.md#L32-L168) | [JSON](https://github.com/ethereum/ERCs/blob/3e3979472064f2135593fea18b2e458fe08d0a4a/assets/erc-8281/test-vectors.json) |
| Base `0986f3a` | [Markdown](https://github.com/ethereum/ERCs/blob/0986f3adf0f888f07df8d5be05e8a44c5bc38558/ERCS/erc-8281.md#L32-L168) | [JSON](https://github.com/ethereum/ERCs/blob/0986f3adf0f888f07df8d5be05e8a44c5bc38558/assets/erc-8281/test-vectors.json) |

The expected results of the 33 earlier cases were already known from
the previous record. The head JSON itself includes the expected result
for ID 34. The pull request follows finding F1 in independent-runs b8d50cc.
The operator suggested comparison over decoded bytes to the author of
ethereum/ERCs#2402 before the pull request existed. This independent
normative derivation is therefore not independent of that history.

The Markdown test descriptions, including base L230 and head L232, were
visible before the freeze. They describe intended behavior. Decisions
use the specification at L32-L168. The reference code and the pull
request page were not consulted. The calculation reuses the previous
derivation and local Keccak implementation.

Before comparison, a separate reader parsed each JSON file and retained
only IDs, observation hex, envelopes, fixtures and the two input signature
strings. The projection preserves `provider_mode`. The derivation process
receives only the two Markdown files and these projections. It evaluates
all three models before the comparison step. ID values align the records
and play no part in the verification predicates.

The derivation and its output were frozen after identical isolated and
optimized runs. Inspection of the new JSON expectation and comparison
followed the freeze. These hashes identify the bytes, without proving
the order of operations.

| Frozen material | SHA-256 |
| --- | --- |
| Base projection | `3020dfd44cec641518ed82aabcab2a491a4fc853678d0e1187d9ba1e9a09cfb8` |
| Head projection | `4192bd7d957f582913168665d2b8ca7b6bfddc1f7b0067bff144b4fe9b6e599f` |
| derive.py | `2af1d0c931857cbe639cc4be89a7e6e8c04556f922cd54baffb38a22463ed0a7` |
| output.json | `6992ccc3be748b3e22335d60cfe0161170db1536b3a542ae31d036091b27c893` |

## Reading the record

In `output.json`, each entry in `head.vectors` and `base.vectors` groups
identical decisions by model. Every decision includes a verdict, a reason,
line references for its own revision and the values reached. The first
line reference identifies the deciding check. L158 governs rejection.
The `delta` section records the text locations and changed shared cases.

The procedure checks envelope syntax first and reports the first failure
in verification order. L115 selects the receipt array position. L138
ignores log data. L110 and L117 require ERC-55. Keccak-256 uses a local
permutation and the 0x01 suffix. Each run checks the empty message, event
topic (L62) and selector (L66). SHA-256 and BLAKE2b with digest_size=32
use hashlib (L78-L84). ID 14 compares constants independently of receipt
processing. No live chain or contract behavior was tested.

In `comparison.json`, each revision has a per-model summary and per-vector
comparisons. The comparator pins the frozen output and both raw suites,
translates diagnostic codes by predicate and checks the constant values
against both JSON locations. It lists disagreements with their lines.

## Reproduction

Run in this directory using a POSIX shell and Python 3.8 or later with
only the standard library. The included input ZIP is used unchanged.
The replay checks its SHA-256 before opening it, then checks the inner
manifest, lengths, SHA-256 values and Git blob IDs against the supplied
pins. A failed ZIP pin returns exit 2 with empty stdout.

```sh
sh reproduce.sh --test inputs/ERC-8281-PR2402-INPUTS-v1.zip normal
sh reproduce.sh -O --test inputs/ERC-8281-PR2402-INPUTS-v1.zip optimized
cmp normal/output.json optimized/output.json
cmp normal/comparison.json optimized/comparison.json
```

Both commands compare the generated JSON files byte for byte with this
record. They use python3 -I and python3 -I -O respectively. Omit the
destination to check without saving copies. Omit `--test` for plain replay.
The tests replace expected values, constant answers, labels, annotations
and suite metadata in both JSON sources before projection. They rerun
derive.py and check the frozen output. They also invoke the replay on
copies of the archive with one byte appended and one byte removed.

For a separate projection experiment, run the following commands in
the same directory with fresh unpacked and projected subdirectories.

```sh
python3 -I -m zipfile -e inputs/ERC-8281-PR2402-INPUTS-v1.zip unpacked
src=unpacked/ERC-8281-PR2402-INPUTS-v1
for side in base head
do
    mkdir -p "projected/$side"
    cp "$src/$side/erc-8281.md" "projected/$side/"
    sh reproduce.sh --project "$side" "$src/$side/test-vectors.json" > "projected/$side/inputs.json"
done
python3 -I derive.py projected > derived.json
cmp derived.json output.json
python3 -I compare.py "$src/head/test-vectors.json" "$src/base/test-vectors.json" derived.json > checked.json
cmp checked.json comparison.json
```

The standalone projection accepts modified expectations while pinning
the projected bytes. Use the original suite files for compare.py.
SHA256SUMS covers the six authored files and the original input ZIP.
All authored text uses ASCII and LF.
