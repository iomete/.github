# markdown-checks

Shared Markdown rules for the reusable workflow `.github/workflows/markdown-checks.yml` ([ADR-0015](https://github.com/iomete/docs/blob/main/adr/0015-lint-markdown-with-markdownlint-and-vale.md)).

## Layout

- `vale/`: Vale config (`.vale.ini`) and the `IOMETE` style, one rule per file in `vale/IOMETE/`.
- `markdownlint-cli2.jsonc`: markdownlint config.

## Rules for changing the rules

- **One rule per PR, with the reason in the PR body.**
  Rules change here without a new ADR, so git history is the only record of why a rule was added, changed or removed.
  ADR-0015 lists only the starting rules.
- **Each tool keeps its concern.**
  A word rule goes to Vale, a structure rule to markdownlint.
  Never write a rule both tools check.
- **Every finding fails the job, at any level.**
  reviewdog shows each one as a warning and turns the job red; the job is not a required check, so it never blocks a merge.
  A new rule reaches every opted-in repo on its next PR, so try it on the repos' Markdown first.
- **Back a limit with data.**
  Before adding or changing a limit, run the rule across the repos' authored Markdown and put the distribution in the PR and in a comment on the rule, as `vale/IOMETE/TableCellLength.yml` does.
- **Few rules.**
  Add a rule for a problem we have hit, not one that might happen.
  Each rule costs every repo attention.
- **Prefer config to code.**
  A Vale YAML rule or a built-in markdownlint rule; no custom JavaScript rules.
- **Shared rules fit most repos.**
  A rule only a few repos want stays in those repos' own `.vale.ini` or `.markdownlint-cli2.jsonc`.
- **The self-test lints `test/sample.md` on every PR in this repo,** with this PR's workflow and rules.
  Keep the sample clean for every shared rule; a new rule that flags it needs the sample fixed in the same PR.
  It proves the tools install and the rules raise no false alarm on clean text; it does not catch a rule that stops firing.
- **Keep the job cheap.**
  Most PRs change no Markdown, so the workflow lists the changed `.md` files right after a two-commit checkout, and skips every later step when there are none.
  A new step that installs, downloads or lints goes after that listing and carries the same `if`, with `!cancelled()`, so one tool failing never stops the other.
- **Very large PRs:** annotations come from GitHub's PR diff API, which can fail on a very large diff.
  The job summary still lists the findings (up to 1000 lines), because it uses the local diff.
- **Versions are pinned in the workflow's top `env:`,** each under a `# renovate:` comment so Renovate bumps it.
  A Vale bump also needs the new `VALE_SHA256`: the install fails and prints it.

## Repo and project rules

A repo changes the shared rules only from its own files, never by editing this folder.

- **Turn off or change a shared rule:** `IOMETE.Names = NO` under a `[*.md]` section in the repo's root `.vale.ini`, or `"config": { "MD031": false }` in its `.markdownlint-cli2.jsonc`.
- **Add a repo rule:** put it in `.vale/styles/<RepoStyle>/`, named after the repo, never `IOMETE`.
- **Always list `IOMETE` first in `BasedOnStyles`.**
  A style list without it drops every shared rule for those files.

  ```ini
  StylesPath = .vale/styles

  [*.md]
  BasedOnStyles = IOMETE, <RepoStyle>
  ```

- **Monorepo projects:**
  - Vale reads only the root `.vale.ini`.
    Give a project its own section there, with its own style or overrides.
    For example, a `[iom-sql/**/*.md]` section in iomete-kotlin-monorepo with `BasedOnStyles = IOMETE, IomSql` adds that project's rules only there.
  - markdownlint reads a `.markdownlint-cli2.jsonc` in the project folder and applies it to that folder only.
- **A rule several repos want:** propose it here once most repos would use it.

## Run locally

From the repo to check, with this folder checked out at `$RULES`:

```bash
XDG_CONFIG_HOME="$RULES" vale path/to/file.md
npx "markdownlint-cli2@$MARKDOWNLINT_CLI2_VERSION" --config "$RULES/markdownlint-cli2.jsonc" path/to/file.md
```

Use the Vale version in the workflow's `VALE_VERSION`, and set `MARKDOWNLINT_CLI2_VERSION` from the same `env:`; other versions may report differently.
`XDG_CONFIG_HOME` loads the shared rules as Vale's global config, as CI does, so the repo's `.vale.ini` is merged on top.
Both commands report every line, not only the lines a PR changes.
