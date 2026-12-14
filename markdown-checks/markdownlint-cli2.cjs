"use strict";

// A .cjs file, not .jsonc: markdownlint-cli2 replaces a parent's customRules with a child's instead of merging them,
// so a repo config that adds its own rule spreads this file's customRules into its list (see AGENTS.md).
module.exports = {
  customRules: [require("./sentence-per-line.js")],
  config: {
    default: false,
    // Rules that catch content that renders broken or links that go nowhere.
    MD011: "warning",
    MD040: "warning",
    MD042: "warning",
    MD051: "warning",
    MD052: "warning",
    MD055: { severity: "warning", style: "leading_and_trailing" },
    MD056: "warning",
    MD058: "warning",
    // Consistency rules: MD031 only on changed lines; MD001 on the whole changed file, so a jump an edit causes is caught.
    MD001: "warning",
    MD031: "warning",
    // One sentence per line, prose only; see sentence-per-line.js.
    "IOMETE-sentence-per-line": "warning",
  },
};
