Official repo of VISHVPlus.
The VISHVPlus website is live at: https://vishvplus.github.io/VISHVPlus/

## Updating the website

The pages are generated. Edit the generator, not the `.html` files:

- `tools/build_site.py`: page layouts, product details (apps and websites), navigation and footer.
- `tools/content/`: text that must stay word for word (privacy policy, terms, support form and FAQs).
- `assets/style.css` and `assets/main.js`: styles and the small script.

Then rebuild from the repository root:

```
python3 tools/build_site.py
```

This regenerates every page, minifies the CSS and JavaScript (needs Node.js for `npx esbuild`;
without it the files are copied unminified) and updates the `?v=` cache-busting value.

It also writes `404.html`, `sitemap.xml` and `robots.txt`. If the site moves to another address,
change `SITE_URL` at the top of `tools/build_site.py` and rebuild.

When VisaryPDF 2.8 is in the Microsoft Store, set `VISARYPDF_2_8 = True` in `tools/build_site.py` and rebuild.
That switches its page to the version 2.8 text.

Share images (1200x630) are in `assets/social/`.

## Brand and fonts

- Logos are in `assets/brand/` (colour wordmark, white wordmark, sunrise mark).
- The font is PT Sans (regular and bold), self-hosted and trimmed to Latin characters in `assets/fonts`,
  under the SIL Open Font License (see `assets/fonts/LICENSE.txt`).
