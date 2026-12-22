# Yaqeen Library: brief for Claude Code

## What this is
This is a UX/UI redesign of the Yaqeen Institute app, built as a phone-first web app.
- **Phase 1 (now):** a personal app the owner uses every day.
- **Phase 2:** a polished case study to show Yaqeen.

It is a personal prototype and not affiliated with Yaqeen Institute. Keep the footer note that says so.

## Rules from the brief (do not break)
- Preserve Yaqeen's existing identity, mission and content.
- Do not invent features or content Yaqeen does not offer. Anything new must carry a visible **PROPOSED** label (`<span class="prop">Proposed</span>`).
- Don't copy paper or book text, or transcripts, into the repo or the snapshot. Store titles, short descriptions, links, YouTube IDs and book PDF links only. Papers are read on yaqeeninstitute.org. **Owner relaxed this for free eBooks (19 Dec 2026):** the in-app reader (`#reader` in `site/index.html`, PDF.js self-hosted in `site/vendor/pdfjs/`) fetches Yaqeen's own PDF live when a book is opened. The only things kept on the device are the reading position (`yq.read`) and an optional offline copy (Cache `yq-books`). The reader is labelled **PROPOSED**. Book covers are page 1 of each PDF, rendered to `site/covers/<slug>.jpg` by `node scripts/make_book_covers.js` (run after `snapshot.py` when Yaqeen adds a book; `snapshot.py` then sets `img`). Books without a cover file fall back to the generated star cover.
- **Owner relaxed this for papers and blog posts (19 Dec 2026):** the in-app text reader (`#preader`, `openPaper()` in `site/index.html`) fetches the page's `.md` live from yaqeeninstitute.org when opened (it sends CORS `*`) and renders it in memory. Nothing is stored except the reading position (`yq.pread`) and text size (`yq.pfs`). **Owner relaxed this further (20 Dec 2026):** a **Save offline** button in the paper reader keeps that one article's `.md` in Cache `yq-papers` (same idea as eBooks and `yq-books`); nothing is cached unless the reader taps it. The reader is labelled **PROPOSED**. Blog posts (`/read/blog/<slug>`, ~65) come from `llms-full.txt` (title, author, date, topic and a short description only, via `blogs()` in `snapshot.py`); Yaqeen has no blog index file and the `/read/blogs` page is HTML, so don't scrape it. The Library "Articles" tab and the Explore "Articles" chip list blogs first, then papers.
- **Owner-approved exception to "no HTML scraping" (19 Dec 2026):** `snapshot.py` `article_img()` reads only the `og:image` meta tag of each paper and blog page and stores the image URL (Yaqeen's image host, resized with `w=480`) as `img`. Nothing else is scraped, and no image files are stored. Blog and paper cards are square (`.card.sq`); items without an image fall back to the generated star cover.
- **Owner-approved extra source: YouTube Shorts (19 Dec 2026).** Yaqeen's Shorts aren't in its indexes. `snapshot.py` `shorts()` merges `scripts/shorts_seed.json` (the owner's Chrome inventory of 60 Shorts) with YouTube's official Shorts-only RSS feed for the channel (`playlist_id=UUSH` + channel id, newest 15), keeping id, title, speaker and date only. Reels now lead with Shorts (full-screen vertical video, muted, loops), with a khutbah or lecture every fourth card; Shorts also appear in Explore (a Shorts chip and the For you mix) and in search. To add older Shorts, append to the seed file. Instagram content is not used (no public API; embeds would leave the app).
- Content comes only from Yaqeen's public machine-readable indexes (`https://yaqeeninstitute.org/llms.txt` and its linked files, plus `.md` versions of pages). Don't scrape HTML.

## Product decisions already made by the owner (don't re-litigate)
- The main purpose is to **see Yaqeen's content organised**. It should be easy and very low effort, like Instagram or Netflix.
- Most people arrive with nothing in mind, so the app **suggests** content (curated rails) rather than asking them to pick topics first.
- **Not** a bedtime or night-time app.
- No "New to Yaqeen" section, and no Instagram link box.
- Tabs: **Home, Explore, Reels, Library**.
  - **Home:** a hero (newest series), Jump back in, Book Club card, Popular series, New khutbahs & lectures, Reels rail, Infographics, Free eBooks, a mental health row and Listen.
  - **Explore:** an Instagram-style 3-column mixed grid, with search and topic chips.
  - **Reels:** a full-screen vertical swipe feed, endless like Instagram (owner removed the "Want something longer?" stop screen on 19 Dec 2026). Sound is on by default (remembered in `yq.sound`), the next video is preloaded, tap pauses, double-tap saves with a heart, a progress bar runs along the bottom, and a Follow button sits beside the speaker.
  - **Library:** segments for Series, Scholars (Follow), Clubs and Saved.
- **Book Club** is a real Yaqeen feature (yaqeeninstitute.org/bookclub):
  - one book over a few weeks, 1–2 chapters a week
  - a private journal prompt and an optional discussion board
  - free, and runs inside Yaqeen's app
  - **Watch Club** and the local **My reflections** journal are PROPOSED.
- Saved items, follows, recently opened and the journal live in `localStorage` (keys start with `yq.`). There are no accounts.

## Home visual system (19 Dec 2026)
Rows differ in shape on purpose, like Netflix: Jump back in = large landscape resume cards (progress bar for eBooks and papers/blogs only, since video progress isn't tracked); Most watched = oversized outlined numerals 1-10 beside 16:9 cards; New khutbahs & lectures = compact 176px cards; Quick reads = roomy square cards; Explore by scholar = round portraits on a white band; other series rows stay 16:9. Spacing has three levels in `:root`: `--gut` (page gutter), `--gap` (between cards in a row), `--sec` (between sections, with `.major` for editorial rows and `.tight` for compact ones).

## Offline mode (20 Dec 2026)
When `navigator.onLine` is false the app shows a banner, replaces the Home hero with an **Available offline** list (eBooks and articles saved offline), dims anything that needs the network (videos, unsaved books and articles) and says "Needs internet" when tapped, and shows a message on Reels. Library → Saved also lists what is available offline. `offIds` is rebuilt from the two caches at startup. Videos and thumbnails are not cached.

## System Back button (21 Dec 2026)
Every overlay (item sheet, series/scholar page, book reader, article reader, Explore viewer) and every non-Home tab owns one browser-history entry (`pushLayer` / `dropLayer` / `popstate` in `site/index.html`). Back closes the top layer, then goes to Home, then leaves the app. History changes run through a queue because `history.back()` is asynchronous. Don't call `history.pushState` or `replaceState` directly; use these helpers.

## Design system
- **Fonts:** Proxima Nova is Yaqeen's main font for almost everything, loaded from Adobe Typekit on their site. Use the stack `proxima-nova, Figtree, system-ui, sans-serif`, with Figtree from Google Fonts as the stand-in. **Source Serif** (Google: Source Serif 4) is only an accent, for reading-style text such as descriptions, book titles and quotes. Headings stay sans.
- **Colours** (from Yaqeen's site CSS): brand `#004C9B`, navy `#002E5D`, primary-500 `#0052FF`, tint `#E6EDF5`, orange button `#FF8904` (accent `#FF9900`, dark `#DD821A`). Slates: `#0F172B`, `#1D293D`, `#45556C`, `#62748E`, `#90A1B9`. Background `#F3F6FA`. Use Yaqeen blues only, with no rainbow palettes. Cover palette: `#004C9B #002E5D #1C398E #0B5FB0 #1D293D #003EC4 #24507F #0F3F73`.
- **Motif:** Yaqeen's 8-pointed star, used as a subtle pattern on covers and the hero.
- Primary actions are orange pill buttons. The Reels tab uses a dark nav (`#0B1B30`).

## Code layout
- `site/index.html` is the whole app: vanilla HTML, CSS and JS, with no build step. It loads `site/data/snapshot.json` at startup.
- `scripts/snapshot.py` regenerates the snapshot using only Python's standard library. It refuses to overwrite the file if the result looks too small.
- `.github/workflows/refresh-and-deploy.yml` deploys to GitHub Pages on every push and refreshes the snapshot daily.
- Items with a `yt` field have their YouTube video play inside the item sheet (youtube-nocookie embed), with thumbnails from `i.ytimg.com`. Items without one fall back to a generated star cover and a link to Yaqeen.

## Next tasks (in order)
1. Run `python3 scripts/snapshot.py`, then serve `site/` and check every tab at 390×844 with no console errors.
2. **Series episodes:** each series in the snapshot has `eps` (latest 12). Make tapping a series open a series page that lists its episodes. Tapping an episode plays it in the sheet.
   - Enrichment for series episodes currently fails to find YouTube IDs. The URLs contain `%ef%b7%ba`, so check `enrich()` against one episode `.md` and fix it.
   - Fetch IDs for all 12 episodes if that stays under about 5 minutes.
3. **Reels with real video:** for khutbahs and lectures with `yt`, play the video muted and inline in the reel card, starting when the card scrolls into view (IntersectionObserver) and pausing when it leaves.
   - Yaqeen's short clips aren't in the indexes, so a reel is the start of the full video, and "Go deeper" plays the whole thing.
   - Don't invent clip timestamps.
4. Use real series and book cover images if the `.md` pages expose image URLs. Otherwise keep the generated covers.
5. **PWA:** add `manifest.webmanifest` (name "Yaqeen Library", theme `#002E5D`, star icon) and a small service worker that caches the app shell and the snapshot, so the app opens offline and installs to the home screen.
6. Accessibility pass: focus states, `aria-label`s on icon buttons, contrast, and reduced motion.
7. Keep the PROPOSED labels on anything Yaqeen doesn't offer.

## How the owner works
- Discuss before building when they say "discuss". Otherwise build.
- They review on a phone, so check everything at phone size.
