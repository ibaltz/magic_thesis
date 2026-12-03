/** Text alternatives for the figures R draws, built from the same stats.json
 *  the pipeline writes, so the description cannot disagree with the figure. */
interface FigureStats {
  n: number;
  treatment_means: Record<string, number>;
}

export function figureAlt(s: FigureStats): string {
  const means = Object.entries(s.treatment_means)
    .sort((a, b) => Number(a[0]) - Number(b[0]))
    .map(([rate, y]) => `${y.toFixed(2)} at ${rate}`)
    .join(', ');
  return `Plot of grain yield against nitrogen rate for ${s.n} field plots, with the mean and 95% confidence interval at each rate. Mean yield in t/ha: ${means} kg/ha.`;
}

const escapeAttr = (s: string) =>
  s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

/** R writes axis labels with a superscript one letter at a time, which a
 *  screen reader spells out. Present the drawing as one labelled image. Both
 *  writers' SVGs are accepted (svglite's, and the R-free placeholder's, which
 *  carries its own title and description). */
export function labelSvg(svg: string, alt: string): string {
  const marked = svg.match(/>(\d+ waterlogged plots)</);
  const label = marked ? `${alt} The ${marked[1]} are marked.` : alt;
  return svg
    .replace(/<\?xml[^>]*\?>\s*/, '')
    .replace(/<title[\s\S]*?<\/title>|<desc[\s\S]*?<\/desc>/g, '')
    .replace(/<svg\b[^>]*>/, (tag) =>
      tag
        .replace(/\s(?:role|aria-[a-z]+)=(?:"[^"]*"|'[^']*')/g, '')
        .replace('<svg', () => `<svg role="img" aria-label="${escapeAttr(label)}"`)
    );
}

/** The accent colour the pipeline draws the figures in (R/functions.R). */
const ACCENT = /#0f766e/gi;

/** The figure as R would draw it with another ACCENT: that one colour is the
 *  only difference between fig-yield.svg and fig-yield-accent.svg. */
export const recolour = (svg: string, hex: string) => svg.replace(ACCENT, () => hex);
