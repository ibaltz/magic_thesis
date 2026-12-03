/** The guide's chapters, in order. The contents grid and the chapter menu both
 *  read this list, so a title is written once. */
export interface ChapterEntry {
  id: string;
  num: string;
  title: string;
  short: string; // for the chapter menu
  progress?: string; // prefix of the saved checkboxes counted for this chapter
  gold?: boolean; // appendix accent
}

export const chapters: ChapterEntry[] = [
  { id: 'why', num: '01', title: 'Why bother? The case for reproducibility', short: 'Why bother?' },
  { id: 'install', num: '02', title: 'Installing the toolkit: one hour, once', short: 'Installing the toolkit', progress: 'install-' },
  { id: 'starter', num: '03', title: 'Get the starter thesis', short: 'Get the starter thesis' },
  { id: 'practice', num: '04', title: 'Try it on your own thesis', short: 'Try it yourself', progress: 'practice-' },
  { id: 'structure', num: '05', title: 'One folder to rule them all', short: 'Project structure' },
  { id: 'quarto', num: '06', title: 'Quarto fundamentals', short: 'Quarto fundamentals' },
  { id: 'book', num: '07', title: 'Your thesis as a Quarto book', short: 'The Quarto book' },
  { id: 'zotero', num: '08', title: 'Zotero: citations that manage themselves', short: 'Zotero and citations' },
  { id: 'pipeline', num: '09', title: 'Managing the analysis pipeline', short: 'Analysis pipeline' },
  { id: 'word', num: '10', title: 'The supervisor problem: living with Word', short: 'Living with Word' },
  { id: 'git', num: '11', title: 'Protect your work with Git (optional)', short: 'Git (optional)' },
  { id: 'workflow', num: '12', title: 'The daily workflow, assembled', short: 'Daily workflow' },
];

export const appendices: ChapterEntry[] = [
  { id: 'apx', num: 'A', title: 'Cheatsheet', short: 'Cheatsheet', gold: true },
  { id: 'apx-b', num: 'B', title: '.gitignore template', short: '.gitignore template', gold: true },
  { id: 'apx-c', num: 'C', title: 'Complete _quarto.yml template', short: '_quarto.yml template', gold: true },
  { id: 'apx-d', num: 'D', title: 'First-week setup checklist', short: 'First-week checklist', gold: true },
];
