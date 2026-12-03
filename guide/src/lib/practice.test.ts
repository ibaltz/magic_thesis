import { test } from 'node:test';
import assert from 'node:assert/strict';
import { matchSwitches, matchFormat, matchAccent, numberFigures } from './practice.ts';

const sw = (a: string, b: string) =>
  `exclude_waterlogged <- ${a}  # TRUE drops the two storm-damaged plots\n` +
  `fertilised_only     <- ${b}  # TRUE analyses only plots that got nitrogen`;

test('switches: the four combinations', () => {
  assert.deepEqual(matchSwitches(sw('FALSE', 'FALSE')), { state: 'all' });
  assert.deepEqual(matchSwitches(sw('TRUE', 'FALSE')), { state: 'clean' });
  assert.deepEqual(matchSwitches(sw('FALSE', 'TRUE')), { state: 'fertilised' });
  assert.deepEqual(matchSwitches(sw('TRUE', 'TRUE')), { state: 'both' });
});

test('switches: spacing and T/F are accepted as R accepts them', () => {
  assert.deepEqual(matchSwitches('exclude_waterlogged<-T\nfertilised_only   <-\tF'), { state: 'clean' });
  assert.deepEqual(matchSwitches('exclude_waterlogged = TRUE\nfertilised_only = TRUE'), { state: 'both' });
});

test('switches: a mistyped TRUE gives R\'s own error', () => {
  assert.deepEqual(matchSwitches(sw('True', 'FALSE')), { error: "object 'True' not found" });
  assert.deepEqual(matchSwitches(sw('FALSE', 'true')), { error: "object 'true' not found" });
});

test('switches: anything else is unsupported', () => {
  assert.deepEqual(matchSwitches('exclude_waterlogged <- TRUE'), { unsupported: true });
  assert.deepEqual(matchSwitches(sw('TRUE', 'FALSE') + '\nx <- 1'), { unsupported: true });
});

const sentence = (expr: string, unit: string) =>
  `Mean grain yield across the plots analysed was\n\`{r} ${expr}\` ${unit}`;

test('format: the three expressions, unit echoed as typed', () => {
  assert.deepEqual(matchFormat(sentence('round(mean(trials$yield), 1)', 't/ha')), { state: 't', unit: 't/ha' });
  assert.deepEqual(matchFormat(sentence('round(mean(trials$yield), 2)', 't/ha')), { state: '2dp', unit: 't/ha' });
  assert.deepEqual(matchFormat(sentence('round(mean(trials$yield) * 1000)', 'kg/ha')), { state: 'kg', unit: 'kg/ha' });
  assert.deepEqual(matchFormat(sentence('round(mean(trials$yield)*1000)', 't/ha')), { state: 'kg', unit: 't/ha' });
});

test('format: other expressions are unsupported', () => {
  assert.deepEqual(matchFormat(sentence('median(trials$yield)', 't/ha')), { unsupported: true });
});

test('accent: the two pipeline colours, and any other six-digit code', () => {
  assert.deepEqual(matchAccent('ACCENT <- "#0f766e"'), { state: 'teal', hex: '#0f766e' });
  assert.deepEqual(matchAccent("ACCENT <- '#9A3412'"), { state: 'rust', hex: '#9a3412' });
  assert.deepEqual(matchAccent('ACCENT <- "#123456"'), { state: 'custom', hex: '#123456' });
});

test('accent: colour names, short codes and broken quotes are unsupported', () => {
  for (const v of ['"firebrick"', '"#123"', '"#12345g"', '"#123456', '#123456'])
    assert.deepEqual(matchAccent(`ACCENT <- ${v}`), { unsupported: true }, v);
  assert.deepEqual(matchAccent('ACCENT <- "#0f766e"\nACCENT <- "red"'), { unsupported: true });
});

const yieldChunk = '```{r}\n#| label: fig-yield\n#| fig-cap: "Grain yield by nitrogen rate."\n```';
const distChunk = '```{r}\n#| label: fig-distribution\n#| fig-cap: "Distribution of plot yields."\nhist(trials$yield)\n```';

test('figures: numbered in chunk order, references resolved', () => {
  const one = numberFigures(`Mean yield rose to a plateau (@fig-yield).\n\n${yieldChunk}`);
  assert.deepEqual(one.figures, [{ label: 'fig-yield', n: '3.1', cap: 'Grain yield by nitrogen rate.' }]);
  assert.deepEqual(one.text, ['Mean yield rose to a plateau (Figure 3.1).']);

  const before = numberFigures(
    `Plot yields varied widely (@fig-distribution).\nMean yield rose to a plateau (@fig-yield).\n\n${distChunk}\n\n${yieldChunk}`
  );
  assert.deepEqual(before.figures.map((f) => [f.label, f.n]), [['fig-distribution', '3.1'], ['fig-yield', '3.2']]);
  assert.deepEqual(before.text, [
    'Plot yields varied widely (Figure 3.1). Mean yield rose to a plateau (Figure 3.2).',
  ]);

  const after = numberFigures(`Text (@fig-yield).\n\n${yieldChunk}\n\n${distChunk}`);
  assert.deepEqual(after.figures.map((f) => [f.label, f.n]), [['fig-yield', '3.1'], ['fig-distribution', '3.2']]);
});

test('figures: an unknown reference prints ?@label, as Quarto does', () => {
  const r = numberFigures(`See @fig-nope and @fig-yield.\n\n${yieldChunk}`);
  assert.deepEqual(r.text, ['See ?@fig-nope and Figure 3.1.']);
});

// ---- final-review cases ---------------------------------------------------

import { rError } from './practice.ts';

test('accent: commented-out lines are ignored and the last assignment wins, as in R', () => {
  assert.deepEqual(matchAccent('# ACCENT <- "#0f766e"\nACCENT <- "#9a3412"'), { state: 'rust', hex: '#9a3412' });
  assert.deepEqual(matchAccent('ACCENT <- "#0f766e"\nACCENT <- "#9a3412"'), { state: 'rust', hex: '#9a3412' });
  assert.deepEqual(matchAccent('ACCENT <- "#9a3412"  # was "#0f766e"'), { state: 'rust', hex: '#9a3412' });
});

test('switches: t, NA and NULL are not reported as missing objects', () => {
  assert.deepEqual(matchSwitches(sw('t', 'FALSE')), { unsupported: true });
  assert.deepEqual(matchSwitches(sw('NA', 'FALSE')), { unsupported: true });
  assert.deepEqual(matchSwitches(sw('FALSE', 'NULL')), { unsupported: true });
});

test('switches: the error reads as the starter prints it', () => {
  assert.equal(
    rError("object 'True' not found"),
    "Error:\n! while running R/00-clean-data.R: object 'True' not found"
  );
});

test('format: a unit on the next line, and punctuation kept as typed', () => {
  assert.deepEqual(matchFormat('was\n`{r} round(mean(trials$yield) * 1000)`\nkg/ha'), { state: 'kg', unit: 'kg/ha' });
  assert.deepEqual(matchFormat('was `{r} round(mean(trials$yield), 1)` t/ha.'), { state: 't', unit: 't/ha.' });
});

test('figures: quoted labels and unquoted captions, as Quarto reads them', () => {
  const r = numberFigures('See @fig-a.\n\n```{r}\n#| label: "fig-a"\n#| fig-cap: Unquoted caption.\n```');
  assert.deepEqual(r.figures, [{ label: 'fig-a', n: '3.1', cap: 'Unquoted caption.' }]);
  assert.deepEqual(r.text, ['See Figure 3.1.']);
});

test('figures: lines without a blank line between them form one paragraph', () => {
  const r = numberFigures(`Plot yields varied widely (@fig-yield).\nMean yield rose to a plateau.\n\nNext paragraph.\n\n${yieldChunk}`);
  assert.deepEqual(r.text, ['Plot yields varied widely (Figure 3.1). Mean yield rose to a plateau.', 'Next paragraph.']);
});

// ---- equivalent edits, unit notes, figures --------------------------------

import { readFileSync } from 'node:fs';
import { unitNote } from './practice.ts';
import { recolour, labelSvg, figureAlt } from './figures.ts';

test('format: other ways of writing the same R', () => {
  for (const e of [
    'round(1000 * mean(trials$yield))',
    'round(mean(trials$yield) * 1000, 0)',
    'round(mean(trials$yield * 1000))',
    'round(mean(trials$yield) * 1e3, digits = 0)',
    'round(mean(trials[["yield"]]) * 1000)',
    'round(mean(trials$yield, na.rm = TRUE) * 1000)',
    '(mean(trials$yield) * 1000) |> round()',
  ])
    assert.deepEqual(matchFormat(sentence(e, 'kg/ha')), { state: 'kg', unit: 'kg/ha' }, e);
  assert.deepEqual(matchFormat(sentence('mean(trials$yield) |> round(1)', 't/ha')), { state: 't', unit: 't/ha' });
  assert.deepEqual(matchFormat(sentence('round(mean(trials$yield), digits = 2)', 't/ha')), { state: '2dp', unit: 't/ha' });
});

test('format: edits that print a different number are not claimed', () => {
  for (const e of [
    'round(mean(trials$yield))',
    'round(mean(trials$yield) * 1000, 1)',
    'round(mean(trials$yield), 1) * 1000',
    'mean(trials$yield) * 1000 |> round()', // the pipe binds to 1000
    'round(mean(trials$yield) * 10000)',
    'constructor',
  ])
    assert.deepEqual(matchFormat(sentence(e, 'kg/ha')), { unsupported: true }, e);
});

test('format: a note when the number and its unit disagree', () => {
  assert.match(unitNote('kg', 't/ha'), /Change the unit to kg\/ha/);
  assert.match(unitNote('kg', 't/ha.'), /Change the unit/);
  assert.match(unitNote('t', 'kg/ha'), /Multiply the mean by 1000/);
  assert.match(unitNote('2dp', 'kg/ha'), /Multiply/);
  assert.equal(unitNote('kg', 'kg/ha'), '');
  assert.equal(unitNote('t', 't/ha'), '');
});

const generated = (f: string) => readFileSync(new URL(`../generated/${f}`, import.meta.url), 'utf8');

test('figures: recolouring gives exactly the figure the pipeline draws', () => {
  const same = (s: string) => s.toLowerCase();
  assert.equal(
    same(recolour(generated('figures/fig-yield.svg'), '#9a3412')),
    same(generated('figures/fig-yield-accent.svg'))
  );
});

test('figures: one labelled image, whichever writer drew it', () => {
  const alt = figureAlt(JSON.parse(generated('stats.json')).all);
  const out = labelSvg(generated('figures/fig-yield.svg'), alt);
  assert.match(out, /^<svg role="img" aria-label="Plot of grain yield[^"]*2 waterlogged plots are marked\."/);
  const mirror = labelSvg(
    '<svg viewBox="0 0 1 1" role="img" aria-labelledby="t d"><title id="t">A</title><desc id="d">B</desc></svg>',
    'x "y"'
  );
  assert.equal(mirror, '<svg role="img" aria-label="x &quot;y&quot;" viewBox="0 0 1 1"></svg>');
});
