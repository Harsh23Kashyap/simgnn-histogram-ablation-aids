# UI spec: SimGNN graph similarity study

## Audience and job
A graph learning researcher (and Wei Wang's group) who wants to see, in one visit, what SimGNN set out to do, how close our local reimplementation came, and the concrete labelled pairs behind it. Job: read the question and the paper's result, see that our run stopped at its own ordering check, then open a real validation pair of molecules, check its exact graph edit distance, compare it with a second pair and export a record that a checker accepts.

## Direction
- Product: a study page for a neural graph similarity model and a bench for the exact edit distance labels it learns from.
- Character: exact, patient, a little chemical.
- World: the bench notebook of a chemist, skeletal formulas drawn in ink, atoms written as element letters.
- Moment: the pair bench, where two real AIDS molecules are drawn from their own file coordinates with atom letters.
- Signature: the edit tally, a row of short ink strokes, one per edit operation in the exact GED, drawn under each pair.

## Type pairing
Baskerville for headings (weight 400 and 500, sentence case), Avenir Next for text and controls, Menlo for atom letters, graph ids and figures with tabular numerals. All system stacks, no web fonts.

## Palette with contrast
Declared in palette.json and checked there. Light: paper #f5f3ee, raised #fbfaf7, ink #1d1f1c (text), muted #545850 (secondary text), hairline #d6d2c8, accent #ba5e5e (oxygen red from ball and stick colouring, used for marks, the tally strokes and one chart highlight), accent ink #8a3838 for accent text. Dark: paper #17191a, raised #1f2223, ink #e8e6e0, muted #a9aca5, accent #d98b8b. Accent appears at most twice per screen.

## Spacing
4px grid. Page edge 24 (mobile) to 32. Card padding 20. Gaps inside a group 8 to 12, between groups 32 to 48. Controls 44px tall.

## Layout archetype
Lab notebook split. First screen: question, the paper result and our finding on the left, one saved validation pair drawn as two molecules on the right, with one action (open the pair bench). Then the paper half beside our half under headings that name their own setting. Then the pair bench (pair list, evidence sheet, compare picker, export). Then one measured chart. Then closed disclosures (methods, limits, evidence, sources and licences).

## Signature visualisation
Two skeletal molecule graphs drawn in SVG from the GXL x and y coordinates: hairline bonds, atoms as element letters in Menlo, carbon shown as a small dot so heteroatoms read first. Under the pair, the edit tally: GED strokes in accent.

## Chart
One chart: validation mse x 10^-3 for the 9 runs (3 seeds x full, no-histogram s1, SimpleMean), dots on one horizontal axis per seed, muted grid, mono labels, accent only on the SimpleMean dot that the ordering check reads. Values from data.json, which the projection check compares back to results/rerun.json.

## Control states
Buttons and selects: rest (hairline), hover (raised surface step), focus (2px ink outline, 2px offset), pressed (no scale), disabled (muted text). Selected pair in the list: ink left rule and raised surface.

## Motion
One user-started, finite step-through on the pair bench: it reveals the tally strokes one by one (one step per edit), pausable, stops when the tab is hidden; under reduced motion the play control is hidden and the full tally shows at once. No load animations.

## Copy tone
Plain and specific, numbers with denominators, sentence case, no exclamation marks. The first screen leads with the question and what the paper showed; our stop sits in the study section as a difference in setup and outcome.

## References used
1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided quiet chrome, one accent, sentence-case labels and no glow.
2. Skeletal formula convention in chemistry texts: decided carbon as an unlabelled vertex and heteroatoms as letters.
3. CPK colouring of atoms: decided the oxygen red accent.
4. The SimGNN paper's Table 3 layout: decided to show the three paper numbers as one short list, not a big stat row.
