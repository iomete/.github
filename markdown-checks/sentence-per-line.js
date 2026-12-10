"use strict";

// The parser decides what is prose: code, HTML, tables and line markers (##, >, -, 4.) are blanked before the check.
const NOT_PROSE = new Set([
  "codeFenced", "codeIndented", "codeText", "definition", "htmlFlow", "htmlText", "table",
  "atxHeadingSequence", "blockQuotePrefix", "listItemPrefix",
]);
// Any non-space character but a dot can end a sentence, so an ellipsis (...) does not; closing markup (**, `, quotes) may follow the mark.
// A number at the start of a line is a section number, not a sentence end (## 2.1. Title).
const SENTENCE_END = /[^\s.][.?!](?<!\b(?:e\.g|i\.e|etc|vs|approx|incl|cf)\.)(?<!^\s*\d+(?:\.\d+)*\.)[*_"'`)\]]* +(?=[A-Z])/;

module.exports = {
  names: ["IOMETE-sentence-per-line"],
  description: "Start each sentence on its own line, see iomete/docs guides/markdown-prose-style.md",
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
      if (SENTENCE_END.test(line.join(""))) onError({ lineNumber: i + 1 });
    });
  },
};
