#!/usr/bin/env bash
# Lints test/sample.md (must have no findings) and test/flagged.md (must have exactly test/flagged.expected),
# with the tool images pinned in the workflow, and checks annotate.py against test/annotate/. Needs Docker and python3.
set -euo pipefail
# Byte order, so sort matches flagged.expected under any locale.
export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd)
rules=$(dirname "$here")
workflow="$rules/../.github/workflows/markdown-checks.yml"
pinned() { sed -n "s/^ *$1: *//p" "$workflow"; }
# Both tools run from the workflow's pinned images, with no network and the repo mounted read-only.
run() { docker run --rm --network none --read-only -v "$(dirname "$rules"):/workdir:ro" -w /workdir/markdown-checks/test "$@"; }

# Stops the script when a tool could not run, such as a broken image, so the cause is not hidden as a findings diff.
fail() { echo "::error::$1 could not run (exit $2):" >&2; echo "$3" >&2; exit 1; }

# One "file:line[:column] rule" per finding, the same for both tools.
lint() {
  local out status=0
  out=$(run -e IOMETE_MARKDOWN_RULES=/workdir/markdown-checks/markdownlint-cli2.cjs \
    "$(pinned MARKDOWNLINT_CLI2_IMAGE)" --config /workdir/markdown-checks/markdownlint-cli2.cjs "$@" 2>&1) || status=$?
  # 1 means findings; anything above means it did not run.
  [ "$status" -le 1 ] || fail markdownlint "$status" "$out"
  sed -nE 's#^([^ :]+):([0-9]+(:[0-9]+)?) (warning|error) ([^/ ]+).*#\1:\2 \5#p' <<< "$out"
  status=0
  out=$(run -e XDG_CONFIG_HOME=/workdir/markdown-checks "$(pinned VALE_IMAGE)" --output=line --no-exit "$@" 2>&1) || status=$?
  [ "$status" -eq 0 ] || fail Vale "$status" "$out"
  sed -nE 's#^([^:]+):([0-9]+:[0-9]+):([^:]+):.*#\1:\2 \3#p' <<< "$out"
}

cd "$here"
status=0
# Names.yml lists each name twice, as the exact case and as the case-insensitive match; the two must stay equal.
names() { awk -v n="$1" '/^  - .\)/{on=0} on{print} /^  - .*\(\?(!\(\?:|i:).$/{on=(++k==n)}' ../vale/IOMETE/Names.yml; }
if ! diff -u <(names 1) <(names 2); then
  echo "Names.yml: the two name lists differ (- exact case, + any case)." >&2
  status=1
fi
# Assigned first, so a tool failure stops the script here.
sample=$(lint sample.md docs/adr/team/0001-sample.md | sort -u)
flagged=$(lint flagged.md adr/0002-flagged.md | sort -u)
if [ -n "$sample" ]; then
  echo "sample.md must have no findings:" >&2
  echo "$sample" >&2
  status=1
fi
if ! diff -u flagged.expected <(echo "$flagged"); then
  echo "flagged.md findings differ from flagged.expected (- expected, + actual)." >&2
  status=1
fi
# annotate.py turns fixed findings into the expected annotations and run summary.
summary=$(mktemp)
annotations=$(cd annotate && env -i PATH="$PATH" FINDING_HINT="Hint plain." FINDING_HINT_MD=$'> [!TIP]\n> Hint md.' \
  GITHUB_SERVER_URL=https://github.com GITHUB_REPOSITORY=iomete/example GITHUB_SHA=0000000 \
  python3 -I "$rules/annotate.py" "$summary" markdownlint.txt vale.txt)
if ! diff -u annotate/expected-annotations.txt <(echo "$annotations") || ! diff -u annotate/expected-summary.txt "$summary"; then
  echo "annotate.py output differs from test/annotate/expected-* (- expected, + actual)." >&2
  status=1
fi
rm -f "$summary"
exit "$status"
