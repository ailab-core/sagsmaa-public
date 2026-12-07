# Sagsmaa – public pages

Static Terms and Conditions page for Sagsmaa, ready for GitHub Pages. No build step.

- `index.html` – the Terms and Conditions page
- `assets/css/style.css` – styles using the Sagsmaa brand colours
- `assets/img/` – logos; favicons, manifest and OG image sit at the root
- `.github/workflows/pages.yml` – deploys on every push to `main`

All paths are relative, so the site works at `https://<org>.github.io/<repo>/` and on a custom domain.

## Deploy
1. Push to `main`.
2. In the repo: Settings → Pages → Source: **GitHub Actions** (one time).

## Preview locally
    python3 -m http.server 8000
