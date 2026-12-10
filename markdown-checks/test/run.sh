#!/usr/bin/env bash
# Lints test/sample.md (must have no findings) and test/flagged.md (must have exactly test/flagged.expected),
# with the tool images pinned in the workflow. Needs Docker.
set -euo pipefail
# Byte order, so sort matches flagged.expected under any locale.
export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd)
rules=$(dirname "$here")
workflow="$rules/../.github/workflows/markdown-checks.yml"
pinned() { sed -n "s/^ *$1: *//p" "$workflow"; }
# Both tools run from the workflow's pinned images, with no network and the repo mounted read-only.
run() { docker run --rm --network none --read-only -v "$(dirname "$rules"):/workdir:ro" -w /workdir/markdown-checks/test "$@"; }

# One "file:line[:column] rule" per finding, the same for both tools.
lint() {
  { run -e IOMETE_MARKDOWN_RULES=/workdir/markdown-checks/markdownlint-cli2.cjs \
      "$(pinned MARKDOWNLINT_CLI2_IMAGE)" --config /workdir/markdown-checks/markdownlint-cli2.cjs "$@" 2>&1 || true; } \
    | sed -nE 's#^([^ :]+):([0-9]+(:[0-9]+)?) (warning|error) ([^/ ]+).*#\1:\2 \5#p'
  run -e XDG_CONFIG_HOME=/workdir/markdown-checks "$(pinned VALE_IMAGE)" --output=line --no-exit "$@" | sed -nE 's#^([^:]+):([0-9]+:[0-9]+):([^:]+):.*#\1:\2 \3#p'
}

cd "$here"
status=0
if ! diff -u /dev/null <(lint sample.md | sort -u) > /dev/null; then
  echo "sample.md must have no findings:" >&2
  lint sample.md | sort -u >&2
  status=1
fi
if ! diff -u flagged.expected <(lint flagged.md | sort -u); then
  echo "flagged.md findings differ from flagged.expected (- expected, + actual)." >&2
  status=1
fi
exit "$status"
