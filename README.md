# Yaqeen Library (personal prototype)

A phone-first web app for browsing Yaqeen Institute's free content: series, khutbahs, lectures, papers, infographics and eBooks. Personal project, **not an official Yaqeen Institute app**. All content belongs to Yaqeen Institute and links back to yaqeeninstitute.org.

## Run it on your computer

```bash
cd site
python3 -m http.server 8000
```
Open http://localhost:8000 (use your browser's phone view, or open it on your phone on the same Wi-Fi using your computer's IP).
Opening `index.html` directly by double-click will NOT work, because the page loads `data/snapshot.json`.

## Refresh the content

```bash
python3 scripts/snapshot.py          # full refresh, ~3–5 minutes, gets YouTube IDs
python3 scripts/snapshot.py --quick  # indexes only, ~10 seconds
```

## Install it (PWA)

Served over https (GitHub Pages) or localhost, the app registers `site/sw.js`, caches the shell and snapshot, and opens offline. On a phone: Share → Add to Home Screen. Icons are drawn by `python3 scripts/make_icons.py`.

## Put it online (GitHub Pages, free)

1. Create a **public** repository on GitHub and push this folder to it (branch `main`).
2. Repo → Settings → Pages → Source: **GitHub Actions**.
3. The workflow in `.github/workflows/` deploys on every push and refreshes content daily.
4. Your app is at `https://<your-username>.github.io/<repo-name>/`. On your phone: open it, then Share → Add to Home Screen.

## Folder

```
site/index.html            the whole app (HTML, CSS, JS in one file)
site/data/snapshot.json    content snapshot (generated)
scripts/snapshot.py        builds the snapshot from Yaqeen's public llms indexes
.github/workflows/         daily refresh + deploy
CLAUDE.md                  brief and rules for Claude Code
```
