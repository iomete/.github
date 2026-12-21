"""Reports Markdown findings already filtered to a PR's lines.

Prints one GitHub warning annotation per file and line (every rule and tool on it, the hint once) and writes a
Markdown table per rule into the summary file. Replaces reviewdog's annotations, which repeat the whole tool line
under "Raw Output".

Usage: python3 -I annotate.py SUMMARY_FILE MARKDOWNLINT_FINDINGS VALE_FINDINGS
"""

import os
import re
import sys

PATTERNS = {
    # path:line[:col] warning|error RULE/alias description
    "markdownlint": re.compile(r"^([^:]+):(\d+)(?::(\d+))? (?:warning|error) (\S+) (.*)$"),
    # path:line:col:Style.Rule:message
    "vale": re.compile(r"^([^:]+):(\d+):(\d+):([^:]+):(.*)$"),
}
GUIDE = re.compile(r"[,;]? *see (https?://\S+)")
MARKDOWNLINT_RULE = re.compile(r"^(MD\d+)/")
MAX_LINES_PER_RULE = 10


def data(s):
    return s.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def prop(s):
    return data(s).replace(":", "%3A").replace(",", "%2C")


def guide(rule, msg):
    m = GUIDE.search(msg)
    if m:
        return m.group(1)
    m = MARKDOWNLINT_RULE.match(rule)
    return f"https://github.com/DavidAnson/markdownlint/blob/main/doc/{m.group(1).lower()}.md" if m else ""


def issue(msg):
    """The message without its "see <guide URL>", which goes to its own block, ending with a period."""
    msg = GUIDE.sub("", msg).rstrip()
    return msg if msg.endswith((".", "?", "!")) else msg + "."


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def read(paths):
    """Findings as (path, line, col, rule, message), and the lines no pattern matched."""
    findings, raw = [], []
    for pattern, path in zip(PATTERNS.values(), paths):
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            for text in f.read().splitlines():
                if not text:
                    continue
                m = pattern.match(text)
                if m:
                    findings.append(tuple(g or "" for g in m.groups()))
                else:
                    raw.append(text)
    return findings, raw


def annotations(findings, hint):
    # (path, line) -> rule -> {"cols": [...], "hits": n, "msg": first message}; dicts keep the order found.
    by_line = {}
    for path, line, col, rule, msg in findings:
        entry = by_line.setdefault((path, line), {}).setdefault(rule, {"cols": [], "hits": 0, "msg": msg})
        entry["hits"] += 1
        if col:
            entry["cols"].append(col)
    out = []
    for (path, line), rules in by_line.items():
        title = ", ".join(r + (f" ({e['hits']})" if e["hits"] > 1 else "") for r, e in rules.items())
        if len(rules) == 1:
            e = next(iter(rules.values()))
            problem = (f"Col {', '.join(e['cols'])}: " if e["hits"] > 1 and e["cols"] else "") + issue(e["msg"])
        else:
            problem = "\n".join(
                r + (f", col {', '.join(e['cols'])}" if e["cols"] else "") + ": " + issue(e["msg"]) for r, e in rules.items()
            )
        guides = [
            "Guide" + (f" for {r}" if len(rules) > 1 else "") + ": " + guide(r, e["msg"])
            for r, e in rules.items()
            if guide(r, e["msg"])
        ]
        blocks = [problem] + (["\n".join(guides)] if guides else []) + ([hint] if hint else [])
        body = "\n\n".join(blocks)
        out.append(f"::warning file={prop(path)},line={line},title={prop(title)}::{data(body)}")
    return out


def summary(findings, raw, hint_md, base):
    # rule -> {"hits": n, "msg": first message, "lines": {(path, line): [cols]}}
    by_rule = {}
    for path, line, col, rule, msg in findings:
        entry = by_rule.setdefault(rule, {"hits": 0, "msg": msg, "lines": {}})
        entry["hits"] += 1
        cols = entry["lines"].setdefault((path, line), [])
        if col:
            cols.append(col)
    files = {path for path, *_ in findings}
    out = [
        f"### {plural(len(findings) + len(raw), 'finding')}, {plural(len(by_rule), 'rule')}, {plural(len(files), 'file')}",
        "",
        "| Rule | What | Hits | Where |",
        "|---|---|---|---|",
    ]
    # Most hits first; sorted() keeps the order found for equal counts.
    for rule, e in sorted(by_rule.items(), key=lambda kv: -kv[1]["hits"]):
        # Lines grouped by file: "a.md: line 3, line 7, col 13", each location linking the source view.
        groups, shown = [], list(e["lines"].items())[:MAX_LINES_PER_RULE]
        for (path, line), cols in shown:
            link = f"[line {line}{', col ' + ', '.join(cols) if cols else ''}]({base}/{path}?plain=1#L{line})"
            if groups and groups[-1][0] == path:
                groups[-1][1].append(link)
            else:
                groups.append((path, [link]))
        where = "; ".join(f"{path}: {', '.join(links)}" for path, links in groups)
        if len(e["lines"]) > MAX_LINES_PER_RULE:
            where += f"; +{len(e['lines']) - MAX_LINES_PER_RULE} more lines"
        what = re.sub(r" \[Context: .*\]", "", issue(e["msg"])).replace("|", "\\|")
        m = MARKDOWNLINT_RULE.match(rule)
        name = f"`{m.group(1) if m else rule}`"
        url = guide(rule, e["msg"])
        if url:
            name += f" <sup>[guide]({url})</sup>"
        out.append(f"| {name} | {what} | {e['hits']} | {where} |")
    if raw:
        out += ["", f"{len(raw)} finding(s) in an unexpected format, see the annotations and the job log."]
    if hint_md:
        out += ["", hint_md.rstrip("\n")]
    return out


def main():
    summary_file, paths = sys.argv[1], sys.argv[2:]
    findings, raw = read(paths)
    hint = os.environ.get("FINDING_HINT", "")
    for line in annotations(findings, hint):
        print(line)
    # A line no pattern matched is still a finding: report it whole rather than drop it.
    for text in raw:
        print(f"::warning title=Markdown finding::{data(text)}")
    if not findings and not raw:
        return
    base = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY', '')}/blob/{os.environ.get('GITHUB_SHA', '')}"
    with open(summary_file, "a", encoding="utf-8") as f:
        f.write("\n".join(summary(findings, raw, os.environ.get("FINDING_HINT_MD") or hint, base)) + "\n")


if __name__ == "__main__":
    main()
