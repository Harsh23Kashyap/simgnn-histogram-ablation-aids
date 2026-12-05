# Unslop review

Checklist: unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screenshots looked at as images: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png (3 of 3 allowed).

## Audit, group by group
- Surfaces and color: no gradients, glows, blobs or glass. One warm paper ramp, one accent (#ba5e5e, oxygen red) used on the tally strokes, oxygen letters and the SimpleMean dot. No sign found.
- Type: headings in Baskerville at 400 and 500, sentence case, no uppercase tracked labels, no italics for emphasis, figures in Menlo with tabular numerals. No sign found.
- Icons: none used; no emoji. No sign found.
- Spacing: 4px steps throughout; sibling cards share 20px padding. No sign found.
- Copy: no greeting, no exclamation marks, no hype words; buttons have no trailing periods. No sign found.
- Components: one chart, one series per model, muted grid and mono labels, accent on one series only. No badges or pills. No sign found.
- Landing and hero: no badge above the headline; the headline is the research question in this study's own nouns; one primary action. No sign found.
- Visuals: the one visual is real data, two IAM AIDS molecules drawn from their own coordinates. No sign found.
- Motion: no load animation; the edit step-through is user-started and finite. No sign found.

## Fixed after looking at the screenshots
- Desktop: chart labels rendered at roughly twice their intended size because the SVG scaled to the full column. Capped the chart at 760px wide; QA rerun passed (38 of 38).
- Earlier QA rounds (kept in qa/history): a hidden status line read as squeezed text at 200% and 250%, a long heading word pushed the phone page to 448px at 250% text, and layout shift came from the footer moving when results loaded. Fixed by hiding the status line, shortening the heading, and giving main a full-viewport minimum height.

## Remaining, not fixed
- At 200% text the native pair selects cut the option label short; the full label shows when the list opens.
- The phone 250% screenshot is 25402px tall and shrinks to about 31px wide on screen, so this review could not read it line by line. Overflow and squeeze checks passed at that size in QA.
