# Independent runs

Independent readings of test vectors and reference material published
with IETF drafts and related specifications, by Tiago Pinto.

Each run pins its target (repository, commit, file, size, SHA-256),
uses a reader written separately from the target, and says what was
checked and what was not. Nothing from the target is executed unless a
run says so.

| Date | Run | Target | Result |
|---|---|---|---|
| 2026-12-04 | [common-layer cti vector](runs/2026-12-04-common-layer-cti-vector/) | titan-capital-forensics/scitt-common-layer-interop @ b39f802 | 16 of 16 checks pass |
| 2026-12-05 | [ERC-8373 recovery vectors](runs/2026-12-05-erc-8373-recovery-vectors/) | ethereum/ERCs @ b9ec119 | 3 of 3 observations reproduced |

Each run folder has a `SHA256SUMS` file for its contents.

License: MIT, see `LICENSE`.

https://donttrustverify.pt
