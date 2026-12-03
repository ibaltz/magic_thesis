/** Mark what differs between two pre-rendered versions of an output: numbers
 *  in the text (data-k), cells of a table (by position), and figures. */
export interface Changes {
  values: number;
  cells: number;
  figure: boolean;
}

export function markChanges(root: HTMLElement, prev: HTMLElement | null, next: HTMLElement): Changes {
  root.querySelectorAll('.is-changed').forEach((el) => el.classList.remove('is-changed'));
  const changes: Changes = { values: 0, cells: 0, figure: false };
  if (!prev || prev === next) return changes;

  const mark = (el: Element) => {
    void (el as HTMLElement).offsetWidth; // restart the animation
    el.classList.add('is-changed');
  };

  const before = new Map<string, string>();
  prev.querySelectorAll<HTMLElement>('[data-k]').forEach((el) => before.set(el.dataset.k!, el.textContent ?? ''));
  next.querySelectorAll<HTMLElement>('[data-k]').forEach((el) => {
    const old = before.get(el.dataset.k!);
    if (old !== undefined && old !== el.textContent) {
      mark(el);
      changes.values++;
    }
  });

  const oldCells = prev.querySelectorAll('.rtg-tablewrap td');
  next.querySelectorAll('.rtg-tablewrap td').forEach((cell, i) => {
    if (oldCells[i] && oldCells[i].textContent !== cell.textContent) {
      mark(cell);
      changes.cells++;
    }
  });

  const oldFigs = prev.querySelectorAll('.paperfig svg');
  next.querySelectorAll('.paperfig svg').forEach((svg, i) => {
    if (oldFigs[i] && oldFigs[i].innerHTML !== svg.innerHTML) {
      mark(svg.closest('.paperfig')!);
      changes.figure = true;
    }
  });
  return changes;
}

/** One sentence saying what changed, for sighted readers and screen readers. */
export function describeChanges({ values, cells, figure }: Changes): string {
  const parts: string[] = [];
  if (values) parts.push(`${values} value${values === 1 ? '' : 's'} in the text`);
  if (cells) parts.push(`${cells} table cell${cells === 1 ? '' : 's'}`);
  if (figure) parts.push('the figure');
  if (!parts.length) return '';
  const list = parts.length === 1 ? parts[0] : `${parts.slice(0, -1).join(', ')} and ${parts[parts.length - 1]}`;
  return `Changed: ${list}. Everything that moved is highlighted.`;
}
