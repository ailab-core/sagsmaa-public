# Sagsmaa – public pages

Static legal pages for the Sagsmaa app, deployed with GitHub Pages. No build step needed to publish.
Mongolian is the default language; visitors can switch to English (МН / EN), or link with `?lang=en`.

| Page | Live URL | Source |
| --- | --- | --- |
| Terms and Conditions | https://ailab-core.github.io/sagsmaa-public/ | `index.html` (generated) |
| Privacy Policy | https://ailab-core.github.io/sagsmaa-public/privacy/ | `privacy/index.html` (hand-written) |

- `assets/css/style.css` – shared styles in the Sagsmaa brand colours
- `assets/js/site.js` – language switch, footer year, table-of-contents highlight
- `assets/img/` – logos; favicons, manifest and OG image sit at the root
- `.github/workflows/pages.yml` – deploys on every push to `main`

All paths are relative, so the site also works on a custom domain.

## Editing the Terms page
`index.html` is generated from the Terms and Conditions docx:

    python3 tools/build_terms.py "Sagsmaa — Terms and Conditions (Draft).docx" tools/terms-template.html index.html
    python3 tools/fill_values.py index.html privacy/index.html

Change the layout in `tools/terms-template.html`, the text in the docx. Small text fixes can also be made directly in `index.html`, but they are overwritten the next time the script runs.

## Placeholders
Text in yellow `[square brackets]` must be filled in before release. Known values (company name, address, contact) live in `tools/fill_values.py`; add new ones there and rerun it. Both pages should be reviewed by a Mongolian lawyer.

## Preview locally
    python3 -m http.server 8000
