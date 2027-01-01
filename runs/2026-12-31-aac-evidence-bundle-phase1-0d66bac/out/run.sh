#!/usr/bin/env bash
# Phase 1 run of the Disclosure Bundle verifier: the draft -03 column and the
# strict README column, for the vector sets outside composed/v1.
# Fetches the verifier and the vector data at pinned commits, checks the
# published SHA256SUMS files, runs the tests, both comparisons and the probes,
# and writes everything to ./out. Nothing of the vector repository is executed:
# only vectors/bundle and the -03 text are checked out, and they are read as data.
set -u

VER_URL=https://github.com/CryptoGeekPT/disclosure-bundle-verifier.git
VER_COMMIT=13e74137f036814a3cd06e752948125fd6ec52b8
VER_TREE=b165e7243a45416009e3b42cfaa589bb9929a4c2
VEC_URL=https://github.com/action-state-group/agent-action-capsule.git
PIN=0d66bacb5af91290d0fcbf6045f46b14d8220ad3
FILES=c17d1a19c5c2dbc0a12b05451dbd1f48fa1dde13
ADDENDUM=c37f241b9d8cdd7e4d3acaeb807703b34dfa3008
DRAFT=spec/draft-mih-zhang-agent-disclosure-bundle-03.txt
DRAFT_SHA=9cf1e46de75929d8636a968b3bc94d0f82f4a25d08a8aab87a3c7e50988e1716
PY="python3 -I -B -X utf8"

stop() { echo "STOPPED: $*"; exit 1; }

cd "$(dirname "$0")" || stop "cannot enter the script folder"
for d in out verifier aac data; do
    [ -e "$d" ] && stop "./$d already exists. Run in a folder with no earlier run."
done
for p in git python3 openssl sha256sum tar gzip; do
    command -v "$p" > /dev/null || stop "program not found: $p"
done

echo "== 1. verifier"
git clone -q "$VER_URL" verifier || stop "verifier clone failed"
git -C verifier checkout -q "$VER_COMMIT" || stop "verifier commit not found"
[ "$(git -C verifier rev-parse HEAD)" = "$VER_COMMIT" ] || stop "verifier HEAD differs"
[ "$(git -C verifier rev-parse 'HEAD^{tree}')" = "$VER_TREE" ] || stop "verifier tree differs"
[ -z "$(git -C verifier status --porcelain)" ] || stop "the verifier clone is not clean"
echo "verifier at $VER_COMMIT, tree checked"

echo "== 2. vectors (vectors/bundle and the -03 text only)"
git clone -q --filter=blob:none --no-checkout "$VEC_URL" aac || stop "vector clone failed"
git -C aac sparse-checkout set --no-cone '/vectors/bundle/' "/$DRAFT" || stop "sparse-checkout"
for c in "$PIN" "$FILES" "$ADDENDUM"; do
    s=$(printf %s "$c" | cut -c1-7)
    git -C aac checkout -q "$c" || stop "vector checkout failed at $s"
    [ "$(git -C aac rev-parse HEAD)" = "$c" ] || stop "vector HEAD differs at $s"
    mkdir -p "data/$s/vectors" "data/$s/spec" || stop "mkdir data"
    cp -r aac/vectors/bundle "data/$s/vectors/bundle" || stop "vector copy failed at $s"
    [ -f "aac/$DRAFT" ] && cp "aac/$DRAFT" "data/$s/spec/"
done
P=$(printf %s "$PIN" | cut -c1-7); F=$(printf %s "$FILES" | cut -c1-7); A=$(printf %s "$ADDENDUM" | cut -c1-7)
[ "$(sha256sum "data/$P/$DRAFT" | cut -c1-64)" = "$DRAFT_SHA" ] || stop "SHA-256 of the -03 text differs"
[ "$(ls "data/$F/vectors/bundle/bundles" | wc -l)" = "14" ] || stop "expected 14 Bundle files at $F"
echo "vectors at $P, $F and $A; -03 text checked"

mkdir out || stop "mkdir out"
cp run.sh out/run.sh

echo "== 3. published SHA256SUMS files"
{
    for s in "$P" "$F" "$A"; do
        find "data/$s/vectors/bundle" -name SHA256SUMS | LC_ALL=C sort | while read -r f; do
            d=$(dirname "$f")
            ok=$( (cd "$d" && sha256sum -c SHA256SUMS 2>&1) | grep -c ': OK$')
            n=$(grep -c . "$f")
            echo "${d#data/}: $ok of $n entries match"
        done
    done
} > out/sha256sums-check.txt
SUMS_FILES=$(grep -c . out/sha256sums-check.txt)
SUMS_BAD=$(awk '{ if ($2 != $4) n++ } END { print n + 0 }' out/sha256sums-check.txt)

echo "== 4. environment"
OPENSSL=$(command -v openssl)
{
    echo "date (UTC): $(date -u +%F)"
    echo "system: $(uname -sm)"
    echo "python: $(python3 --version 2>&1)"
    echo "openssl: $(openssl version 2>&1)"
    echo "ML-DSA signature algorithms listed by openssl: $(openssl list -signature-algorithms 2>/dev/null | grep -ci 'ml-dsa')"
    echo "git: $(git --version)"
    echo "verifier: CryptoGeekPT/disclosure-bundle-verifier @ $VER_COMMIT (tree $VER_TREE)"
    echo "vectors: action-state-group/agent-action-capsule"
    echo "  pin: $PIN (all sets; expected results of vectors.json)"
    echo "  Bundle files: $FILES (vectors/bundle/bundles, 14 files)"
    echo "  ML-DSA addendum: $ADDENDUM (vectors/bundle/strict)"
    echo "draft text: $DRAFT at the pin, SHA-256 $DRAFT_SHA"
} > out/environment.txt

echo "== 5. tests"
(cd verifier && $PY -m unittest discover -s tests -p 'test_*.py') > out/tests.txt 2>&1
echo "exit status $?" >> out/tests.txt

echo "== 6. draft -03 column (pin, with the 14 Bundle files)"
$PY verifier/tools/compare_phase1.py "data/$P/vectors/bundle" out/draft-column.json --detail \
    --bundle-files "data/$F/vectors/bundle/bundles" > out/draft-column.txt 2>&1
echo "exit status $?" >> out/draft-column.txt

echo "== 7. strict README column (pin)"
$PY verifier/tools/compare_readme.py "data/$P/vectors/bundle" "out/readme-column-$P.json" --detail \
    > "out/readme-column-$P.txt" 2>&1
echo "exit status $?" >> "out/readme-column-$P.txt"

echo "== 8. strict README column (ML-DSA addendum, with OpenSSL)"
$PY verifier/tools/compare_readme.py "data/$A/vectors/bundle" "out/readme-column-$A.json" --detail \
    --openssl "$OPENSSL" > "out/readme-column-$A.txt" 2>&1
echo "exit status $?" >> "out/readme-column-$A.txt"

echo "== 9. probes"
$PY verifier/tools/review_probes.py "data/$P/vectors/bundle" "out/probes-$P.json" > "out/probes-$P.txt" 2>&1
echo "exit status $?" >> "out/probes-$P.txt"
$PY verifier/tools/review_probes.py "data/$A/vectors/bundle" "out/probes-$A.json" > "out/probes-$A.txt" 2>&1
echo "exit status $?" >> "out/probes-$A.txt"

echo "== 10. closing"
[ -z "$(git -C verifier status --porcelain)" ] || stop "the verifier clone changed during the run"
H_HOME=$(grep -rlF -- "$HOME" out | wc -l)
H_USER=$(grep -rlwF -- "$(id -un)" out | wc -l)
H_HOST=$(grep -rliwF -- "$(uname -n)" out | wc -l)
(cd out && sha256sum $(ls | grep -v '^SHA256SUMS$' | LC_ALL=C sort) > SHA256SUMS) || stop "SHA256SUMS"
tar --sort=name --mtime='2026-01-01 00:00Z' --owner=0 --group=0 --numeric-owner -cf - out | gzip -n > phase1-run-out.tar.gz \
    || stop "tar"

echo
echo "================ SUMMARY ================"
cat out/environment.txt
echo "---- published SHA256SUMS files: $SUMS_FILES checked, $SUMS_BAD with a mismatch"
echo "---- tests"; tail -n 4 out/tests.txt
echo "---- draft -03 column"; cat out/draft-column.txt
echo "---- strict README column, pin"; cat "out/readme-column-$P.txt"
echo "---- strict README column, addendum"; cat "out/readme-column-$A.txt"
echo "---- probes"; tail -n 2 "out/probes-$P.txt"; tail -n 2 "out/probes-$A.txt"
echo "---- output files naming: home folder $H_HOME, user name $H_USER, machine name $H_HOST"
echo "---- package: $(wc -c < phase1-run-out.tar.gz) bytes, SHA-256 $(sha256sum phase1-run-out.tar.gz | cut -c1-64)"
echo "END"
