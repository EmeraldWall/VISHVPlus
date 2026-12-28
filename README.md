# VISHVPlus website

Product pages, support form, privacy policy and terms for DesClock and VisaryPDF.

Live at https://vishvplus.github.io/VISHVPlus/

## Making changes

Don't edit the `.html` files. A script writes them, and your changes would be lost on the next build.

| To change | Edit |
| --- | --- |
| App pages, home page, menu, footer | `tools/build_site.py` |
| Privacy policy, terms, support form | the `.html` files in `tools/content/` |
| FAQs and "last updated" dates | `tools/content/meta.json` |
| Styles | `assets/style.css` |
| Script used on every page | `assets/main.js` |

Then run this from the top folder and commit everything it changed:

```
python3 tools/build_site.py
```

You need Python 3. With Node.js installed, the CSS and JavaScript are minified too.

## When VisaryPDF 2.8 is in the Store

The page text for 2.8 is already written. Set `VISARYPDF_2_8 = True` in `tools/build_site.py` and build.

## If the address changes

Renaming this repository changes the site's address. Update `SITE_URL` in `tools/build_site.py` and `REPO` in
`tools/content/support_script.html`, then build. Otherwise links and support tickets go to the wrong place.

## Images and font

- `assets/brand/`: logos
- `assets/social/`: pictures shown when a page is shared, 1200 x 630. They are not made by the build, so replace them by hand if a page's headline changes.
- `assets/fonts/`: PT Sans, under the SIL Open Font License (`LICENSE.txt` is in the folder)
