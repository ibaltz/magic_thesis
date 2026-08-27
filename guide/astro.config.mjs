// @ts-check
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

// https://astro.build/config
export default defineConfig({
  site: process.env.SITE_URL,
  base: process.env.BASE_PATH || '/',
  integrations: [mdx()],
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [rehypeKatex],
    // Code is presented in the design's terminal windows with flat phosphor
    // text, no token colouring, so Shiki is disabled for fidelity.
    syntaxHighlight: false,
    // Smartypants rewrote "--" as a dash, so `quarto --version` and
    // `git log --oneline` rendered as broken commands wherever they appeared
    // as prose rather than inside a code block. Off: correct commands matter
    // more than curly quotes, and no dash is ever introduced automatically.
    smartypants: false,
  },
});
