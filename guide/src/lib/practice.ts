/** The on-page practice editors: read what a student typed and decide which
 *  pre-rendered version of the thesis it produces. No statistics are computed
 *  here; numbers come from the pipeline's stats.json. Only figure numbering
 *  (document structure, not data) is worked out in the browser, the way
 *  Quarto works it out.
 */

export type Result = { state: string } | { error: string } | { unsupported: true };

const UNSUPPORTED = { unsupported: true } as const;

/** One line of R with its comment removed: a # outside quotes starts a comment. */
function stripComment(line: string): string {
  let quote = '';
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (quote) {
      if (ch === '\\') i++;
      else if (ch === quote) quote = '';
    } else if (ch === '"' || ch === "'") quote = ch;
    else if (ch === '#') return line.slice(0, i);
  }
  return line;
}

/** Lines of R with comments and blank lines removed. */
const codeLines = (code: string) =>
  code
    .split('\n')
    .map((l) => stripComment(l).trim())
    .filter((l) => l !== '');

/** Names that exist in base R, so R's error would not be "object not found". */
const BASE_NAMES = new Set(['t', 'c', 'NA', 'NULL', 'NaN', 'Inf']);

/** Exercise 1: the two switches at the top of R/00-clean-data.R. */
export function matchSwitches(code: string): Result {
  const values: Record<string, boolean> = {};
  for (const line of codeLines(code)) {
    const m = line.match(/^(exclude_waterlogged|fertilised_only)\s*(?:<-|=)\s*([A-Za-z_.][\w.]*)$/);
    if (!m || m[1] in values) return UNSUPPORTED;
    const [, name, value] = m;
    if (value === 'TRUE' || value === 'T') values[name] = true;
    else if (value === 'FALSE' || value === 'F') values[name] = false;
    else if (BASE_NAMES.has(value)) return UNSUPPORTED;
    else return { error: `object '${value}' not found` };
  }
  if (!('exclude_waterlogged' in values) || !('fertilised_only' in values)) return UNSUPPORTED;
  const w = values.exclude_waterlogged;
  const f = values.fertilised_only;
  return { state: w && f ? 'both' : w ? 'clean' : f ? 'fertilised' : 'all' };
}

/** The error as Quarto shows it when the starter's data script fails. */
export function rError(message: string): string {
  return `Error:\n! while running R/00-clean-data.R: ${message}`;
}

/** Exercise 2: the inline expression that reports mean yield, and its unit
 *  (echoed exactly as typed, even on the next line). */
export function matchFormat(
  code: string
): { state: 't' | '2dp' | 'kg'; unit: string } | { unsupported: true } {
  const m = code.match(/`\{r\}\s*([^`]+?)\s*`\s*(\S*)/);
  if (!m) return UNSUPPORTED;
  const expr = m[1].replace(/\s+/g, '');
  const states: Record<string, 't' | '2dp' | 'kg'> = {
    'round(mean(trials$yield),1)': 't',
    'round(mean(trials$yield),2)': '2dp',
    'round(mean(trials$yield)*1000)': 'kg',
    'round(1000*mean(trials$yield))': 'kg',
  };
  const state = states[expr];
  return state ? { state, unit: m[2] } : UNSUPPORTED;
}

/** Exercise 3: the accent colour in R/functions.R. Comments are ignored and,
 *  as in R, the last assignment wins. */
export function matchAccent(code: string): Result {
  let hex = '';
  for (const line of codeLines(code)) {
    const m = line.match(/^ACCENT\s*(?:<-|=)\s*["']#([0-9a-fA-F]{6})["']$/);
    if (m) hex = m[1].toLowerCase();
  }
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
 *  in the text, as Quarto does. Lines without a blank line between them form
 *  one paragraph. Unknown references print as "?@label". */
export function numberFigures(code: string, chapter = 3): { figures: NumberedFigure[]; text: string[] } {
  const figures: NumberedFigure[] = [];
  const paragraphs: string[] = [];
  let current: string[] = [];
  const endParagraph = () => {
    if (current.length) paragraphs.push(current.join(' '));
    current = [];
  };
  let inChunk = false;
  let label = '';
  let cap = '';
  for (const raw of code.split('\n')) {
    const line = raw.trim();
    if (!inChunk && /^```\s*\{r/.test(line)) {
      endParagraph();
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
      const l = line.match(/^#\|\s*label:\s*(["']?)(fig-[\w-]+)\1\s*$/);
      if (l) label = l[2];
      const quoted = line.match(/^#\|\s*fig-cap:\s*(["'])(.*)\1\s*$/);
      const plain = line.match(/^#\|\s*fig-cap:\s*(.+?)\s*$/);
      if (quoted) cap = quoted[2];
      else if (plain) cap = plain[1];
      continue;
    }
    if (line === '') endParagraph();
    else current.push(line);
  }
  endParagraph();
  const numbers = new Map(figures.map((f) => [f.label, f.n]));
  const text = paragraphs.map((p) =>
    p.replace(/@(fig-[\w-]+)/g, (_whole: string, ref: string) =>
      numbers.has(ref) ? `Figure ${numbers.get(ref)}` : `?@${ref}`
    )
  );
  return { figures, text };
}
