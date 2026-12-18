# markdown-checks

Shared Markdown rules for `.github/workflows/markdown-checks.yml` ([ADR-0015](https://github.com/iomete/docs/blob/main/adr/0015-lint-markdown-with-markdownlint-and-vale.md)).

## Layout

- `vale/`: `.vale.ini` and the `IOMETE` style, one rule per file.
- `markdownlint-cli2.cjs`: markdownlint config; `sentence-per-line.js` is its one custom rule.
- `annotate.py`: turns the findings on a PR's lines into annotations, titled by rule, with the false-positive hint.
- `test/`: `run.sh`, the files it lints, and `annotate/` (fixed findings and the expected `annotate.py` output).

## Changing the shared rules

- **One rule per PR, reason in the PR body.**
  No ADR is needed, so git history is the only record of why.
- **Few rules, for problems we have hit, that most repos want.**
  A rule only some repos want goes in their own config.
- **Prefer what exists, at every level:** a built-in markdownlint rule or existing Vale style, then a Vale YAML rule.
  Custom JavaScript only when the check needs the parser, as `sentence-per-line.js` does.
- **One tool per rule:** words to Vale, structure to markdownlint, and anything that must tell prose from code to markdownlint.
- **Every finding turns the job red,** but the job is not required, so it never blocks a merge.
  A new rule hits every opted-in repo on its next PR: try it on their Markdown first.
- **Back a limit with data:** run it across the repos' Markdown and put the distribution in the PR and a comment on the rule, as `vale/IOMETE/TableCellLength.yml` does.
- **Run `test/run.sh` before pushing; CI runs it on every PR.**
  `test/sample.md` must stay clean.
  `test/flagged.md` breaks each rule once and must match `test/flagged.expected`: a new rule adds a case.
- **A PR that changes the workflow or anything in this folder also changes `test/sample.md`,** so the workflow runs on the PR itself.
- **Every step after the changed-file listing carries the same `if`:** `!cancelled() && steps.files.outcome == 'success' && steps.files.outputs.count != '0'`.
  It skips when no Markdown changed or the listing failed, and one tool failing never stops the other.
- **Rules that report on a line other than the cause (`MD001`, `MD051`, `MD052`, `MD056`) check the whole changed file;** a new such rule joins that list in the workflow.
  So a PR can see an old finding in a file it touches: fix it in the same PR.
- **Many findings:** GitHub shows at most 10 annotations per step; the job summary lists up to 1000 findings.
- **Versions are pinned in the workflow's top `env:`:** Vale and markdownlint-cli2 as image digests, reviewdog under a `# renovate:` comment.
  Renovate bumps all three.

## Repo and project rules

Change shared rules only from the repo's own files.

- **Silence one false positive in place:** `<!-- markdownlint-disable-next-line IOMETE-sentence-per-line -->` before the line, or `<!-- vale IOMETE.Names = NO -->` ... `<!-- vale IOMETE.Names = YES -->` around it.
- **Use `.markdownlint-cli2.jsonc` or `.cjs`, never `.markdownlint.json`, `.jsonc` or `.yaml`:** those replace the shared config and turn on every default rule.
- **Turn off a shared rule:** `IOMETE.Names = NO` under `[*.md]` in the root `.vale.ini`, or `"config": { "MD031": false }` in `.markdownlint-cli2.jsonc`.
- **Add a markdownlint rule:** register it only in the root `.markdownlint-cli2.cjs`.
  markdownlint-cli2 replaces a parent's `customRules` with a folder's own list, so a second list drops the shared rules.
  For one project, turn it off at the root and on in that project's `.markdownlint-cli2.jsonc`.

  ```js
  const shared = require(process.env.IOMETE_MARKDOWN_RULES);
  module.exports = {
    customRules: [...shared.customRules, require("./tools/my-rule.js")],
    config: { "my-rule": false },
  };
  ```

- **Add a Vale rule:** put it in `.vale/styles/<RepoStyle>/`, named after the repo, and list `IOMETE` in every section's `BasedOnStyles`, or the shared rules stop for those files.

  ```ini
  StylesPath = .vale/styles

  [*.md]
  BasedOnStyles = IOMETE, <RepoStyle>
  ```

- **Monorepo projects:** Vale reads only the root `.vale.ini`, so give a project its own section there: `[iom-sql/**/*.md]` with `BasedOnStyles = IOMETE, IomSql`.
  markdownlint applies a project folder's `.markdownlint-cli2.jsonc` to that folder.

## Run locally

From the repo root, with the versions from the workflow's `env:` and this folder checked out at `.shared-markdown-checks/markdown-checks`, as CI does:

```bash
rules=/workdir/.shared-markdown-checks/markdown-checks/markdownlint-cli2.cjs
docker run --rm -v "$PWD:/workdir:ro" -e IOMETE_MARKDOWN_RULES="$rules" "$MARKDOWNLINT_CLI2_IMAGE" --config "$rules" path/to/file.md
docker run --rm -v "$PWD:/workdir:ro" -w /workdir -e XDG_CONFIG_HOME=/workdir/.shared-markdown-checks/markdown-checks "$VALE_IMAGE" path/to/file.md
```

Both report every line, not only the lines a PR changes.
