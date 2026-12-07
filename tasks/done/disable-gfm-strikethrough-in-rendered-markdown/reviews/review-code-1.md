# Code review 1: disable-gfm-strikethrough-in-rendered-markdown (b7db910)

Verdict: APPROVED

## Checked (agents/REVIEW_CODE.md)
- Comments: only the template history block (v101) was added. OK. The test file has a module docstring only.
- Magic constants: delimiter is a named constant `STRIKETHROUGH_DELIMITER`; test timeouts are named constants.
- Docs: agents/ui-inventory.md updated. agents/architecture.md, CONTEXT.md and coop-api.md have no strikethrough or renderer text, and no API or flag changed, so in sync.
- Test name `test_0051_strikethrough_disabled.py` matches ADR 0051 (sanitized markdown). Template version 101 noted; the merge agent renumbers if needed.
- XSS (ADR 0051): `del` returns `~` plus `this.parser.parseInline(token.tokens)` plus `~`. Inline tokens are rendered by marked (text escaped), and the output still goes through `sanitizeHtml()` in `renderMarkdown()`. No raw text goes into innerHTML. Hostile-HTML test passes and fails without the fix.

## Findings (non-blocking)
1. `STRIKETHROUGH_DELIMITER.repeat(2)` uses a bare `2` twice (double-tilde length). Name it, e.g. `DOUBLE_TILDE_LENGTH`, or define `STRIKETHROUGH_DELIMITER_DOUBLE = "~~"`. Also compute it once instead of twice.
2. No fallback for the old marked `del(text)` signature (see feature review finding 1); `code` has one.
