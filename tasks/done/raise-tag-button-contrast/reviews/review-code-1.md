# Code review 1: raise-tag-button-contrast (9ac4032)

Checked
- Code comments: only the template version-history block (v88 entry) was added. The test has none. OK.
- Magic constants in test: widths, timeout, ratio and selector are named constants. 0.2126/0.7152/0.0722, 0.03928, 12.92, 1.055, 0.055, 2.4 are the WCAG definition, acceptable.
- Docs: agents/ui-inventory.md has the new +tag colour line. In sync. coop-api.md and architecture.md flags not affected.
- Test naming: test_0051_ prefix with ADR 0051 in the docstring; the commit says "adr: none", consistent with the sibling tag tests.
- Version: v88 on branch; non-blocking per instructions.
- Luminance helper: linear(), luminance() and contrast_ratio() match WCAG 2.x relative luminance (sorted lighter/darker, +0.05). Correct for opaque colours.

Findings
1. (Minor, non-blocking) Alpha is not resolved. The JS takes the first ancestor background whose alpha is > 0 and treats it as opaque, so a semi-transparent background would not be blended with what is behind it. The text colour alpha is dropped. Correct for the current opaque white page, but the helper does not do "alpha/background resolution" in general. Suggest blending (c = a*fg + (1-a)*bg) walking up the ancestors.
2. (Minor, non-blocking) The parse regex assumes rgb()/rgba() output. If Chromium returns color(srgb ...) or oklch, channels would be wrong (0-1 floats). Passes now (rgb output).
3. (Minor, non-blocking) Only the +tag button is covered; hover state and Cancel are not tested.

APPROVED
