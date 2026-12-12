#!/usr/bin/env python3
"""Offline verification of the pinned Receipt Gate release and node log.
No code from the evidence pack is executed or imported.
"""
import base64
import collections
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

PACK_SHA = '8937c1bd6f296e30d5811f7c1852e101c65d24cd289fd438fbc1b26274b7e142'
LOG_SHA = '02a3be3b085e5937b5261810a226c185476c1de1191165be1349e69810190068'
PACK_SIZE = 13461662
LOG_SIZE = 107110
ROOT = 'evidence-pack-start_2026-12-10-2026-12-11T083013/'
OTS_MAGIC = bytes.fromhex('004f70656e54696d657374616d7073000050726f6f6600bf89e2e884e89294')
LOG_LINE = re.compile(r'anchors/head-([1-9][0-9]*)\.json\.ots Success! Bitcoin block ([1-9][0-9]*) attests existence as of ([0-9]{4}-[0-9]{2}-[0-9]{2}) UTC')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).digest()


def digest(data):
    return 'sha256:' + sha(data).hex()


def pinned(path, size, expected):
    data = Path(path).read_bytes()
    require(len(data) == size and sha(data).hex() == expected, 'input pin mismatch')
    return data


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON member')
        result[key] = value
    return result


def reject_number(value):
    raise ValueError('unsupported JSON number: ' + value)


def parse_json(data):
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique_object,
                      parse_float=reject_number, parse_constant=reject_number)


def canonical(value):
    """RFC 8785 subset: null, bool, safe integer, string, array, object.

    UTF-16 code-unit ordering; no Unicode normalization; reject surrogates.
    Floating-point serialization is deliberately not implemented.
    """
    def encode(v):
        if v is None:
            return 'null'
        if type(v) is bool:
            return 'true' if v else 'false'
        if type(v) is int:
            require(abs(v) <= 9007199254740991, 'integer outside safe range')
            return str(v)
        if type(v) is str:
            v.encode('utf-8', errors='strict')
            return json.dumps(v, ensure_ascii=False, separators=(',', ':'))
        if type(v) is list:
            return '[' + ','.join(encode(x) for x in v) + ']'
        if type(v) is dict:
            keys = sorted(v, key=lambda x: x.encode('utf-16-be', errors='strict'))
            return '{' + ','.join(encode(k) + ':' + encode(v[k]) for k in keys) + '}'
        raise ValueError('unsupported canonical JSON type')
    return encode(value).encode('utf-8')


def hex32(value):
    require(type(value) is str and re.fullmatch('[0-9a-f]{64}', value), 'invalid hex digest')
    return bytes.fromhex(value)


def signature(value):
    require(type(value) is str and re.fullmatch('[A-Za-z0-9_-]{86}', value), 'invalid signature encoding')
    result = base64.b64decode(value + '==', altchars=b'-_', validate=True)
    require(len(result) == 64 and base64.urlsafe_b64encode(result).decode().rstrip('=') == value,
            'noncanonical signature encoding')
    return result


def verify_envelope(envelope, public, gate, record_bytes):
    sig = envelope['signature']
    require(sig['alg'] == 'Ed25519' and sig['keyId'] == gate['keyId'], 'signature metadata mismatch')
    require(envelope['record']['gateId'] == gate['gateId'], 'gate ID mismatch')
    public.verify(signature(sig['value']), record_bytes)


def split_point(n):
    require(n > 1, 'invalid tree split')
    return 1 << ((n - 1).bit_length() - 1)


def merkle_root(leaves):
    n = len(leaves)
    if n == 0:
        return sha(b'')
    if n == 1:
        return leaves[0]
    k = split_point(n)
    return sha(b'\x01' + merkle_root(leaves[:k]) + merkle_root(leaves[k:]))


def inclusion_root(leaf, index, size, path):
    """RFC 9162 tree split, consuming path bottom-up, exactly once."""
    require(0 <= index < size, 'leaf outside tree')
    it = iter(path)

    def descend(i, n):
        if n == 1:
            return leaf
        k = split_point(n)
        if i < k:
            child = descend(i, k)
            sibling = next(it, None)
            require(sibling is not None, 'short inclusion path')
            return sha(b'\x01' + child + sibling)
        child = descend(i - k, n - k)
        sibling = next(it, None)
        require(sibling is not None, 'short inclusion path')
        return sha(b'\x01' + sibling + child)

    root = descend(index, size)
    require(next(it, None) is None, 'long inclusion path')
    return root


def ots_file_digest(data):
    # DetachedTimestampFile magic, major version 1 (canonical varuint),
    # SHA-256 file hash operation tag 0x08, and its 32-byte message.
    # The timestamp operation graph following the digest is NOT evaluated.
    prefix = OTS_MAGIC + b'\x01\x08'
    require(data.startswith(prefix) and len(data) > len(prefix) + 32,
            'unsupported detached OTS header')
    return data[len(prefix):len(prefix) + 32]


def parse_log(data):
    heads = {}
    for line in data.decode('ascii').splitlines():
        match = LOG_LINE.fullmatch(line)
        require(match is not None, 'unrecognized node log line')
        seq, block = map(int, match.group(1, 2))
        require(seq not in heads, 'duplicate node log head')
        heads[seq] = (block, match.group(3))
    return heads


def verify(pack_path, log_path):
    # Validate both pins before any parsing, output, or crypto work.
    pack = pinned(pack_path, PACK_SIZE, PACK_SHA)
    log = pinned(log_path, LOG_SIZE, LOG_SHA)
    log_heads = parse_log(log)
    with zipfile.ZipFile(io.BytesIO(pack)) as z:
        names = z.namelist()
        require(len(names) == len(set(names)), 'duplicate ZIP member')
        require(all(n.startswith(ROOT) for n in names), 'unexpected ZIP root')
        bundle_bytes = z.read(ROOT + 'bundle.json')
        b = parse_json(bundle_bytes)
        require(b['format'] == 'receipt-gate.evidence-pack.v0', 'bundle format')
        gate = b['gate']
        pub_bytes = hex32(gate['publicKeyHex'])
        fingerprint = digest(pub_bytes)
        require(fingerprint == gate['fingerprint'], 'bundle fingerprint mismatch')
        # The README repeats the pin. This is NOT a separate identity channel.
        readme = z.read(ROOT + 'README.txt').decode('utf-8')
        require('Gate key fingerprint (pin) ' + fingerprint in readme, 'README pin mismatch')
        require('bundle.json sha256: ' + sha(bundle_bytes).hex() in readme, 'README bundle hash mismatch')
        public = Ed25519PublicKey.from_public_bytes(pub_bytes)
        chain = b['chain']
        records = {}
        record_bytes = {}
        record_digests = {}
        previous = None
        kinds = collections.Counter()
        for seq, envelope in enumerate(chain, 1):
            r = envelope['record']
            require(type(r['sequence']) is int and r['sequence'] == seq, 'sequence mismatch')
            require(r['previousRecordDigest'] == previous, 'record link mismatch at ' + str(seq))
            raw = canonical(r)
            verify_envelope(envelope, public, gate, raw)
            previous = digest(raw)
            records[seq], record_bytes[seq], record_digests[seq] = r, raw, previous
            kinds[r['kind']] += 1
        leaves = {n: sha(b'\x00' + raw) for n, raw in record_bytes.items()}
        all_heads = {}
        previous_head = None
        previous_head_seq = None
        head_rows = []
        for seq, r in records.items():
            if r['kind'] != 'batch-head':
                continue
            h = r['head']
            bid = h['batchId']
            require(r['batchId'] == bid and bid not in all_heads, 'batch identity mismatch')
            require(h['treeHashProfile'] == 'RFC9162', 'tree profile')
            require(h['previousHeadDigest'] == previous_head, 'batch head link mismatch')
            require(r['headDigest'] == digest(canonical(h)), 'head digest mismatch')
            first, last, size = h['firstSeq'], h['lastSeq'], h['treeSize']
            require(1 <= first <= last < seq and size == last - first + 1,
                    'invalid batch interval')
            require(last == seq - 1, 'batch head not adjacent to interval')
            require(first == (previous_head_seq if previous_head_seq is not None else 1),
                    'batch range not contiguous')
            root = merkle_root([leaves[n] for n in range(first, last + 1)])
            require(digest_bytes(root) == h['root'], 'batch root mismatch')
            all_heads[bid] = (seq, h, root)
            head_rows.append({'batchId': bid, 'sequence': seq, 'treeSize': size,
                              'firstSeq': first, 'lastSeq': last, 'root': root.hex()})
            previous_head = r['headDigest']
            previous_head_seq = seq
        # All chain heads were checked above, including the 926 projected heads.
        # Check that every projected copy is byte-equivalent as canonical JSON
        # to its signed chain envelope, and verify its signature separately.
        projected = {}
        for e in b['merkle']['batchHeads']:
            r = e['record']
            bid = r['batchId']
            require(bid in all_heads and bid not in projected, 'projected batch identity')
            seq, h, root = all_heads[bid]
            require(r['sequence'] == seq and canonical(e) == canonical(chain[seq - 1]),
                    'projected head differs from chain')
            verify_envelope(e, public, gate, canonical(r))
            projected[bid] = (seq, h, root)
        scope = b['scope']['sequences']
        require(all(type(n) is int and n in records for n in scope), 'scope sequence invalid')
        require(scope == sorted(set(scope)), 'scope sequence order or duplicate')
        proofs = b['merkle']['proofs']
        require(set(proofs) == {str(n) for n in scope}, 'proof coverage differs from scope')
        used_batches = set()
        for n in scope:
            proof = proofs[str(n)]
            bid = proof['batchId']
            require(bid in projected, 'proof refers to unprojected head')
            _, h, root = projected[bid]
            path = [hex32(x) for x in proof['inclusionPath']]
            calculated = inclusion_root(leaves[n], n - h['firstSeq'], h['treeSize'], path)
            require(calculated == root, 'inclusion root mismatch at ' + str(n))
            used_batches.add(bid)
        require(used_batches == set(projected), 'unused projected batch')
        require(b['merkle']['pending'] == [], 'unexpected pending proof entries')
        # Enumerate both sets independently; match their exact sequence sets.
        heads, ots = {}, {}
        for name in names:
            match = re.fullmatch(re.escape(ROOT) + r'anchors/head-([1-9][0-9]*)\.json(\.ots)?', name)
            if match:
                n = int(match.group(1))
                (ots if match.group(2) else heads)[n] = z.read(name)
            elif name.startswith(ROOT + 'anchors/'):
                require(name == ROOT + 'anchors/', 'unexpected anchor member')
        require(set(heads) == set(ots) == set(log_heads), 'head/OTS/log coverage mismatch')
        for n, raw in heads.items():
            require(n in records and n + 1 in records, 'anchor head outside chain')
            require(raw == record_bytes[n], 'head bytes mismatch')
            require(ots_file_digest(ots[n]) == sha(raw), 'OTS detached digest mismatch')
            require(records[n + 1]['previousRecordDigest'] == digest(raw), 'following record link mismatch')
        anchor_records, confirmations = {}, {}
        for seq, r in records.items():
            if r['kind'] not in ('anchor', 'anchor-confirmed'):
                continue
            n = r['chainHeadSeq']
            require(n in heads and n < seq, 'anchor record target')
            require(r['method'] == 'opentimestamps' and r['chainHeadDigest'] == record_digests[n],
                    'anchor record digest or method mismatch')
            target = anchor_records if r['kind'] == 'anchor' else confirmations
            require(n not in target, 'duplicate anchor or confirmation')
            target[n] = (seq, r)
            if r['kind'] == 'anchor-confirmed':
                require(r['bitcoinBlockHeight'] == log_heads[n][0], 'confirmation height mismatch')
                require(r['otsProofDigest'] == digest(ots[n]), 'confirmation OTS file hash mismatch')
        require(set(anchor_records) == set(heads), 'anchor record coverage')
        for n, (seq, r) in confirmations.items():
            require(anchor_records[n][0] < seq, 'confirmation precedes submission')
        unconfirmed = sorted(set(heads) - set(confirmations))
        anchor_rows = []
        for n in sorted(heads):
            block, date = log_heads[n]
            anchor_rows.append({'sequence': n, 'head_sha256': sha(heads[n]).hex(),
                                'ots_sha256': sha(ots[n]).hex(), 'reported_bitcoin_height': block,
                                'reported_date_utc': date,
                                'confirmation_record_sequence': confirmations[n][0] if n in confirmations else None})
        # No expected counts from the external review are used in derivation.
        heights = [x[0] for x in log_heads.values()]
        return {
            'inputs': {'pack_sha256': PACK_SHA, 'node_log_sha256': LOG_SHA,
                       'bundle_sha256': sha(bundle_bytes).hex()},
            'fingerprint': fingerprint,
            'external_fingerprint_confirmation': 'NOT_CHECKED_BY_SCRIPT',
            'record_signatures_verified': len(records),
            'record_chain': {'first': min(records), 'last': max(records),
                             'non_genesis_links': len(records) - 1, 'genesis_null_previous': True,
                             'last_digest': previous},
            'record_kind_counts': dict(sorted(kinds.items())),
            'projected_batch_heads_verified': len(projected),
            'all_chain_batch_heads_verified': len(all_heads),
            'batch_head_chain': {'entries': len(all_heads), 'non_genesis_links': len(all_heads) - 1,
                                 'genesis_null_previous': True, 'last_head_digest': previous_head},
            'inclusion_proofs_verified': len(proofs), 'scope_sequences': len(scope),
            'scope_content_end': b['scope']['contentEnd'], 'proof_scope_exact_match': True,
            'canonical_anchor_heads_verified': len(heads),
            'ots_detached_file_digests_verified': len(ots), 'following_record_links_verified': len(heads),
            'node_log': {'status': 'OPERATOR_REPORTED_NOT_REVERIFIED_AGAINST_BITCOIN',
                         'success_entries': len(log_heads), 'distinct_heights': len(set(heights)),
                         'min_height': min(heights), 'max_height': max(heights)},
            'anchor_submission_records_verified': len(anchor_records),
            'anchor_confirmed_records_matching_log_and_ots': len(confirmations),
            'heads_without_bundle_confirmation': unconfirmed,
            'batch_heads': head_rows, 'anchors': anchor_rows,
        }


def digest_bytes(raw):
    return 'sha256:' + raw.hex()


def main():
    if len(sys.argv) != 3:
        print('usage: reproduce.py evidence-pack.zip ots-verify-node.log', file=sys.stderr)
        return 2
    try:
        result = verify(sys.argv[1], sys.argv[2])
    except (ValueError, KeyError, TypeError, IndexError, OSError, InvalidSignature,
            zipfile.BadZipFile, UnicodeError) as exc:
        print('verification failed: ' + (str(exc) or type(exc).__name__), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
