# Flagged

Each block below breaks a shared rule; test/run.sh expects exactly the findings in test/flagged.expected.

### Heading level skipped

Link in the wrong order: (text)[https://example.com].

```
a fence without a language
```

An empty link: [nothing]().

A link to a missing heading: [gone](#no-such-heading).

A reference with no definition: [text][missing].

One sentence. Two on the same line.

Ask kubectl get pods in plain text.

Run on iomete and helm.

Call the kubernetes api from a python package.

Then helm install the chart.

| A | B |
|---|---|
| one | two | three |

| No | pipes
|---|---|
| a | b |

| Cell length |
|---|
| one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twentyone twentytwo twentythree twentyfour twentyfive twentysix twentyseven |
- A list item.
```bash
echo "fence right after a list, no blank line"
```

Is it done? Yes, it is.

It works! Ship it.

**Done.** Next step.

Run `make check`. Then push.

> A quote. Two sentences.

- A list item. Two sentences.

Write postgresql in prose.

Run git --version here.

Install the chart. `helm upgrade` changes it.

Press <kbd>Enter</kbd>. Then wait.

Ask Mr. Jones first.

- **Tags:** spark outside an ADR is still flagged.

A space breaks a repo reference, so kotlin #5334 is still flagged.
