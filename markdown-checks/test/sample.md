---
title: Sample. Front matter is not prose
---

# Sample

Clean Markdown that every shared rule accepts, linted by test/run.sh.
It runs on IOMETE with Helm, and `helm install` stays in backticks.
The Kubernetes API, a Python package and the Spark test suite are names, not commands.
Identifiers stay as written: iomete-system, values.yaml, github.com and /api/v1.
Repo references are identifiers too: kotlin#5334, [spark#12](https://github.com/apache/spark/pull/12) and kotlin#intro.

| Rule | Checks |
|---|---|
| Cell length | Short cells |

```bash
echo "a fenced block with a language"
```

```bash
# Build the image. Then push it.
```

Inline code is not prose: `a. B`.

Steps, nested and mixed:

1. Install the tools.
2. Run the check.
   - Read the summary.
     1. Fix the first finding.
	1. Nested with a tab.
10. Push the fix.

See [the sample heading](#sample).

## 2. Numbered heading

### 2.1. Nested numbered heading

> 1. A quoted step.

- 2. A bullet that starts with a number.

A fence inside a longer fence is still code:

````markdown
```bash
# Inner. Still code
```
````

    Indented code. Still code

- A list item with code:

  ```bash
  # List code. Still code
  ```

A reference link: [the docs][docs].

[docs]: https://example.com/a.b "Title. Not prose"

You go run the migration, and make test pass.

Use short forms, e.g. Helm, i.e. Spark, or Trino vs. Doris, inside one sentence.
Helm installs the chart, and npm and macOS keep their own spelling.

| Rule | Cell |
|---|---|
| Two sentences | A cell may hold two sentences. That is fine. |
| Limit | one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twentyone twentytwo twentythree twentyfour twentyfive twentysix |

<!-- markdownlint-disable-next-line IOMETE-sentence-per-line -->
A silenced line. It stays clean.

<!-- vale IOMETE.Names = NO -->
A silenced name: kubernetes.
<!-- vale IOMETE.Names = YES -->

Press <kbd>Enter</kbd> to continue, then run `helm upgrade` once.

Set `A = NO` ... `B = YES` around the lines, and wait... Then check.

The EU-U.S. Privacy Shield ended, and the U.S. General Services Administration agreed.

ADR header tags are covered by `adr/0002-flagged.md` and `docs/adr/team/0001-sample.md`.
