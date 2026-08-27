# Brand assets

Drop the R Academy logo here as **`r-academy.svg`** (SVG preferred — it stays
crisp at any size and can be recoloured with CSS; a 2x PNG also works).

Once the file exists, swap the CSS-drawn placeholder for the real mark in
`src/layouts/Base.astro`:

```diff
-<span class="brandbar__biz"><span class="brandbar__r">R</span>&nbsp;Academy</span>
+<span class="brandbar__biz">
+  <img src="/brand/r-academy.svg" alt="" class="brandbar__logo" />Academy
+</span>
```

and drop the `.brandbar__r` rule in `src/styles/global.css` in favour of:

```css
.brandbar__logo { height: 15px; width: auto; vertical-align: -2px; margin-right: 4px; }
```

Remember `BASE_PATH` on project Pages: use `import.meta.env.BASE_URL` to
prefix the src rather than a bare `/brand/...`, or the image 404s at
`ibaltz.github.io/magic_thesis/`.
