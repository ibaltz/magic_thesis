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

test('accent: the two built-in colours, anything else unsupported', () => {
  assert.deepEqual(matchAccent('ACCENT <- "#0f766e"'), { state: 'teal' });
  assert.deepEqual(matchAccent("ACCENT <- '#9A3412'"), { state: 'rust' });
  assert.deepEqual(matchAccent('ACCENT <- "#123456"'), { unsupported: true });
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
    'Plot yields varied widely (Figure 3.1).',
    'Mean yield rose to a plateau (Figure 3.2).',
  ]);

  const after = numberFigures(`Text (@fig-yield).\n\n${yieldChunk}\n\n${distChunk}`);
  assert.deepEqual(after.figures.map((f) => [f.label, f.n]), [['fig-yield', '3.1'], ['fig-distribution', '3.2']]);
});

test('figures: an unknown reference prints ?@label, as Quarto does', () => {
  const r = numberFigures(`See @fig-nope and @fig-yield.\n\n${yieldChunk}`);
  assert.deepEqual(r.text, ['See ?@fig-nope and Figure 3.1.']);
});
