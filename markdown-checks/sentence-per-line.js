"use strict";

// The parser decides what is prose: code, HTML, tables and line markers (##, >, -, 4.) are blanked before the check.
const NOT_PROSE = new Set([
  "codeFenced", "codeIndented", "codeText", "definition", "htmlFlow", "htmlText", "table",
  "atxHeadingSequence", "blockQuotePrefix", "listItemPrefix",
]);
// Any non-space character but a dot can end a sentence, so an ellipsis (...) does not; closing markup (**, `, quotes) may follow the mark.
// A number at the start of a line is a section number, not a sentence end (## 2.1. Title).
const SENTENCE_END = /[^\s.][.?!](?<!\b(?:e\.g|i\.e|etc|vs|approx|incl|cf|U\.S)\.)(?<!^\s*\d+(?:\.\d+)*\.)[*_"'`)\]]* +(?=[A-Z])/g;
// These also end sentences ("Snowflake Inc. IOMETE is"), so they are still flagged, with a hint.
const AMBIGUOUS = /\b(?:Dr|Mr|Mrs|Ms|Inc|Ltd|St)\.$/;

module.exports = {
  names: ["IOMETE-sentence-per-line"],
  description: "Start each sentence on its own line, see https://github.com/iomete/docs/blob/main/guides/markdown-prose-style.md",
  tags: ["prose"],
  parser: "micromark",
  function: (params, onError) => {
    const lines = params.lines.map((line) => line.split(""));
    // Inline code becomes capital letters, so a sentence may end or start at it (`make check`. Then, Done. `helm` runs).
    // Inline HTML is removed, so <kbd>Enter</kbd>. Then still counts; the rule reports lines, so columns may shift.
    const fills = { codeText: "X", htmlText: "" };
    const blank = (token) => {
      const fill = fills[token.type] ?? " ";
      for (let n = token.startLine; n <= token.endLine; n++) {
        const from = n === token.startLine ? token.startColumn - 1 : 0;
        const to = n === token.endLine ? token.endColumn - 1 : lines[n - 1].length;
        lines[n - 1].fill(fill, from, to);
      }
    };
    const walk = (tokens) => tokens.forEach((t) => (NOT_PROSE.has(t.type) ? blank(t) : walk(t.children)));
    walk(params.parsers.micromark.tokens);
    lines.forEach((line, i) => {
      const text = line.join("");
      const ends = [...text.matchAll(SENTENCE_END)].map((m) => text.slice(0, m.index + 2).match(AMBIGUOUS));
      if (ends.length === 0) return;
      const detail = ends.every(Boolean)
        ? `Possible false positive: "${ends[0][0]}" may be an abbreviation, not a sentence end. Safe to ignore, or add an escape comment.`
        : undefined;
      onError({ lineNumber: i + 1, detail });
    });
  },
};
