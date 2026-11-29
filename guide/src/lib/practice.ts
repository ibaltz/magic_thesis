/** The on-page practice editors: read what a student typed and decide which
 *  pre-rendered version of the thesis it produces. No statistics are computed
 *  here; numbers come from the pipeline's stats.json. Only figure numbering
 *  (document structure, not data) is worked out in the browser, the way
 *  Quarto works it out.
 */

export type Result = { state: string } | { error: string } | { unsupported: true };

const UNSUPPORTED = { unsupported: true } as const;

/** Lines of R with comments and blank lines removed. */
const codeLines = (code: string) =>
  code
    .split('\n')
    .map((l) => l.replace(/#.*$/, '').trim())
    .filter((l) => l !== '');

/** Exercise 1: the two switches at the top of R/00-clean-data.R. */
export function matchSwitches(code: string): Result {
  const values: Record<string, boolean> = {};
  for (const line of codeLines(code)) {
    const m = line.match(/^(exclude_waterlogged|fertilised_only)\s*(?:<-|=)\s*([A-Za-z_.][\w.]*)$/);
    if (!m || m[1] in values) return UNSUPPORTED;
    const [, name, value] = m;
    if (value === 'TRUE' || value === 'T') values[name] = true;
    else if (value === 'FALSE' || value === 'F') values[name] = false;
    else return { error: `object '${value}' not found` };
  }
  if (!('exclude_waterlogged' in values) || !('fertilised_only' in values)) return UNSUPPORTED;
  const w = values.exclude_waterlogged;
  const f = values.fertilised_only;
  return { state: w && f ? 'both' : w ? 'clean' : f ? 'fertilised' : 'all' };
}

/** Exercise 2: the inline expression that reports mean yield, and its unit. */
export function matchFormat(
  code: string
): { state: 't' | '2dp' | 'kg'; unit: string } | { unsupported: true } {
  const m = code.match(/`\{r\}\s*([^`]+?)\s*`[ \t]*([^\s]*)/);
  if (!m) return UNSUPPORTED;
  const expr = m[1].replace(/\s+/g, '');
  const unit = m[2].replace(/[.,;:]+$/, '');
  const states: Record<string, 't' | '2dp' | 'kg'> = {
    'round(mean(trials$yield),1)': 't',
    'round(mean(trials$yield),2)': '2dp',
    'round(mean(trials$yield)*1000)': 'kg',
    'round(1000*mean(trials$yield))': 'kg',
  };
  const state = states[expr];
  return state ? { state, unit } : UNSUPPORTED;
}

/** Exercise 3: the accent colour in R/functions.R. */
export function matchAccent(code: string): Result {
  const m = code.match(/ACCENT\s*(?:<-|=)\s*["']#([0-9a-fA-F]{6})["']/);
  if (!m) return UNSUPPORTED;
  const hex = m[1].toLowerCase();
  if (hex === '0f766e') return { state: 'teal' };
  if (hex === '9a3412') return { state: 'rust' };
  return UNSUPPORTED;
}

export interface NumberedFigure {
  label: string;
  n: string;
  cap: string;
}

/** Exercise 4: number the figures in chunk order and resolve @fig- references
 *  in the text, as Quarto does. Unknown references print as "?@label". */
export function numberFigures(code: string, chapter = 3): { figures: NumberedFigure[]; text: string[] } {
  const figures: NumberedFigure[] = [];
  const prose: string[] = [];
  let inChunk = false;
  let label = '';
  let cap = '';
  for (const raw of code.split('\n')) {
    const line = raw.trim();
    if (!inChunk && /^```\s*\{r/.test(line)) {
      inChunk = true;
      label = '';
      cap = '';
      continue;
    }
    if (inChunk) {
      if (/^```\s*$/.test(line)) {
        inChunk = false;
        if (label) figures.push({ label, n: `${chapter}.${figures.length + 1}`, cap });
        continue;
      }
      const l = line.match(/^#\|\s*label:\s*(fig-[\w-]+)/);
      if (l) label = l[1];
      const c = line.match(/^#\|\s*fig-cap:\s*["'](.*)["']\s*$/);
      if (c) cap = c[1];
      continue;
    }
    if (line !== '') prose.push(line);
  }
  const numbers = new Map(figures.map((f) => [f.label, f.n]));
  const text = prose.map((l) =>
    l.replace(/@(fig-[\w-]+)/g, (_whole: string, ref: string) =>
      numbers.has(ref) ? `Figure ${numbers.get(ref)}` : `?@${ref}`
    )
  );
  return { figures, text };
}
