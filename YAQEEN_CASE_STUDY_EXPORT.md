# Yaqeen Library: case study export

*Exported 20 Dec 2026 from the code in this repo (branch `main`, latest commit `88f5f8a`, content snapshot dated 19 Dec 2026). Everything below was read from the code, `CLAUDE.md`, `README.md`, the git history and the snapshot file, or observed by running the app. Where something could not be confirmed, it is in section 8.*

> Personal prototype. Not affiliated with Yaqeen Institute. All content belongs to Yaqeen Institute and links back to yaqeeninstitute.org. The app keeps a footer note saying so.

---

## 1. Overview

### What it is
A phone-first web app that redesigns how Yaqeen Institute's free content is browsed. The goal set by the owner is to *see Yaqeen's content organised*, with very low effort, "like Instagram or Netflix". Most people arrive with nothing in mind, so the app suggests content in curated rows instead of asking people to pick a topic first.

- **Phase 1 (now):** a personal app the owner uses daily.
- **Phase 2:** a polished case study to show Yaqeen (this document supports it).
- It preserves Yaqeen's identity, mission and content. Anything Yaqeen does not offer carries a visible **PROPOSED** label.

### Tech stack
| Part | What it is |
|---|---|
| App | One file, `site/index.html`: vanilla HTML, CSS and JavaScript. No framework, no build step. |
| Content | `site/data/snapshot.json`, loaded at startup. Built by `scripts/snapshot.py` (Python standard library only) from Yaqeen's public machine-readable indexes (`llms.txt` and the files it links). |
| Shorts | `scripts/shorts_seed.json` merged with YouTube's official Shorts-only RSS feed for Yaqeen's channel. |
| Book covers | `scripts/make_book_covers.js` (Node) renders page 1 of each free eBook PDF to `site/covers/<slug>.jpg`. |
| Book reader | PDF.js, self-hosted in `site/vendor/pdfjs/`. |
| Video | YouTube embeds via `youtube-nocookie.com`; thumbnails from `i.ytimg.com`. |
| PWA | `site/manifest.webmanifest` and `site/sw.js` (caches app shell and snapshot; opens offline; installable). Icons made by `scripts/make_icons.py`. |
| Hosting | GitHub Pages. `.github/workflows/refresh-and-deploy.yml` deploys on every push and refreshes the snapshot daily at 03:00 UTC. |
| Storage | Browser `localStorage` (keys start `yq.`) and two Cache buckets. No accounts, no server. |

### How to run it
The page loads `data/snapshot.json`, so opening `index.html` by double-click does **not** work. Serve the `site/` folder over HTTP:

```bash
cd site
python3 -m http.server 8000      # from README.md
```
Then open `http://localhost:8000` in a browser at phone size (the app column is capped at 480px wide), or open it on a phone on the same Wi-Fi.

- Refresh content: `python3 scripts/snapshot.py` (full, about 3–5 minutes) or `--quick` (indexes only).
- Regenerate book covers after a refresh that adds a book: `node scripts/make_book_covers.js`.
- Install on a phone: served over https (GitHub Pages) or localhost, then Share → Add to Home Screen.
- *Note for this export:* Python is not installed on the machine used here, so the screenshots were taken by serving `site/` with a small Node static server and driving Chrome headless at 390×844 (2× pixel ratio). Any static server works.

---

## 2. Screens and tabs

The app has four bottom tabs: **Home, Explore, Reels, Library**. Everything else opens on top of them as a full-screen viewer, a page or a bottom sheet. A **first-time visitor lands on Home**. After that the app remembers the last tab used on that device (`yq.tab` in `localStorage`) and reopens there, so someone who lives in Reels reopens on Reels. A link with a hash (`#home`, `#explore`, `#reels`, `#library`) overrides the remembered tab.

### Tabs

#### Home — `screenshots/01-home.png`, `02-home-scrolled.png`, `03-home-scrolled-more.png`, `24-home-with-jump-back-in.png`
How to get there: bottom tab "Home", or `#home`.
Rows, top to bottom, as built in `renderHome()`:

| Row | What it shows | Shape |
|---|---|---|
| **Hero: Featured series** | A random famous series (new random order each app open). Its preview video plays muted behind the title, un-mutes if the sound preference is on. Buttons: **Watch**, **Save**, **Next** (steps to another featured series). Search icon (top right) and a sound toggle. | 4:5 full-bleed |
| **Jump back in** | Only appears once something has been opened. Large resume cards: free eBooks, papers and blogs show a progress bar and a **Continue · p. N / Continue · N%** button; other items show Watch / Open series. An ✕ removes a card. | Large landscape cards |
| **Book Club strip** | One slim card: "Book Club. One book, a chapter or two a week". Opens Library → Clubs. | Slim banner |
| **Most watched** | Ten series, with large outlined numerals 1–10 beside each card. | Numbered 16:9 cards |
| **Ongoing** | Series with a new episode in the last 45 days, captioned e.g. "Last episode 2 weeks ago". | 16:9 |
| **New khutbahs & lectures** | The 14 newest talks. See all → full list. | Compact 176px cards |
| **Walk with the Prophet ﷺ & his Companions**, **Life after death** | Curated series rows. | 16:9 |
| **Quick reads** | The 10 newest blog posts, with their own images. | Roomy square cards |
| **When your heart feels heavy**, **Understand the Qur'an**, **Real talk for modern life**, **Dr. Omar Suleiman** | Curated series rows. | 16:9 |
| **Explore by scholar** | Round portraits of up to 16 scholars; tap for a scholar page. | Round, on a white band |
| **All series (114)** | Every series, newest first, with lazy-loaded covers. | 16:9 |
| **Reels** | The first 6 reel items as portrait cards; tap jumps into the Reels tab at that item. | Portrait cards |
| **Listen** | DoubleTake (a series) and up to 6 lectures. | Wide cards |
| **Free eBooks** | All free eBooks, with FREE badge. | Book-cover cards |
| **Footer** | Snapshot date and the "not an official Yaqeen app" note. | Text |

Most rows have **See all**, which opens a full list page.

#### Explore — `04-explore.png`, `05-explore-search-suggestions.png`, `06-explore-search-results.png`, `07-explore-articles-chip.png`, `08-explore-viewer.png`
How to get there: bottom tab, or the search icon on the Home hero.
- A sticky header with a search box and chips: **For you, Shorts, Series, Khutbahs, eBooks, Articles, Infographics**.
- Below it an Instagram-style **3-column mixed grid** (some tiles tall). "For you" is a shuffled mix of episodes, talks, Shorts, eBooks, and an article every 9 tiles; it loads more as you scroll (endless). Pull down at the top for a fresh shuffle ("Fresh picks" toast).
- **Search:** tapping the box shows recent searches, suggested searches (Jannah, Judgment Day, Prophet, Trauma, Qur'an, Ramadan, Fajr, Doubt, Marriage, Mongols) and top scholars. Typing shows results grouped as Scholars, Series, Videos, Articles, Free eBooks, with "Show more". If nothing matches, a link to Yaqeen's own search appears.
- **Tapping a tile:** videos, talks, Shorts, books and articles open a **full-screen Explore viewer** (see below) positioned on that tile, so you keep scrolling the feed. A series tile opens the series page instead.

#### Reels — `09-reels.png`
How to get there: bottom tab (the bottom bar turns dark `#0B1B30` on this tab), or a card in Home's Reels row.
- Full-screen vertical swipe feed, endless. It leads with Yaqeen's YouTube **Shorts** (the newest 300), with a khutbah or lecture after every fourth Short (24 talks used). **Pull down** on the first reel (90px or more) for a fresh shuffle of all Shorts ("Fresh reels" toast); the first open is always newest first.
- Video plays automatically when a card is mostly in view (60%), pauses and is removed when it leaves; the next card is preloaded. Sound is on by default (remembered as `yq.sound`).
- Gestures and buttons: **tap** to pause/play; **double-tap** to save (a heart appears); right-hand buttons **Save, Sound on/Muted, Share**; the speaker name opens that scholar's page; **Follow** beside the speaker (only shown when the speaker is in the scholars list); a thin **progress bar** runs along the bottom. Khutbahs and lectures also get a "Watch the full khutbah/lecture" button. Shorts do not.

#### Library — `10-library-series.png` … `16-library-reading-empty.png`, `23-library-saved.png`
How to get there: bottom tab. A scrolling segmented control has **seven** segments:

| Segment | What it shows | Screenshot |
|---|---|---|
| **Reading** | Everything opened recently, with saved place and a ✕ to remove. When empty, suggests quick reads, Most watched and free eBooks. | `16-library-reading-empty.png` |
| **Series** | Search plus filter chips (All plus the curated rows below) over a 2-column grid of all 114 series. | `10-library-series.png`, `11-library-series-filtered.png` |
| **Scholars** | Search plus a list of 171 scholars with photo, role, number of works and a **Follow** button. | `12-library-scholars.png` |
| **Articles** | Papers and blog posts together. Search, kind chips (All / Papers / Blogs, with counts), topic chips (only topics with 5+ items), description, author, date and reading progress ("42% read", "✓ Read"). | `13-library-articles.png` |
| **Infographics** | Grid of infographic cards (title and topic); each opens on Yaqeen. | `14-library-infographics.png` |
| **Clubs** | Book Club explainer, "See this season" link to yaqeeninstitute.org/bookclub, a four-step "How it works", **My reflections** journal (PROPOSED), **Watch Club** (PROPOSED), and a row of free eBooks. | `15-library-clubs.png` |
| **Saved** | Counts (Saved / Opened / Following) and saved items grouped by type. | `23-library-saved.png` |

### Layers that open on top of the tabs

| Screen | What it shows and does | How you get there | Screenshot |
|---|---|---|---|
| **Series page** | Cover art, description, **Play from the start** (or **Play latest** if the full list isn't loaded), **Save**, open-on-Yaqeen icon, and an episode list (newest first, 30 at a time, "Show more"). Tapping an episode plays it in a sheet. Episodes with no YouTube ID open on Yaqeen. | Tap any series card or hero title | `17-series-page.png` |
| **Item sheet** (bottom sheet) | Embedded YouTube player (for items with a video; vertical for Shorts) or a generated cover; title, byline, description (serif); primary action (Watch on Yaqeen / Read here / Get the free eBook / View infographic), **Save**, **Share**. Swipe down, tap outside or press Esc to close. | Tap an episode, khutbah, lecture, blog, paper, book, infographic | `18-item-sheet-episode-player.png`, `21-book-sheet.png` |
| **Scholar page** | Round portrait, role, number of works, **Follow**, "All works on Yaqeen", counts, then rails: Series, Latest videos, Khutbahs & lectures, Writing, Free eBooks, More scholars. | Tap a scholar anywhere (Home, Explore, Library, a Reel's speaker name) | `19-scholar-page.png` |
| **"See all" list page** | Title, subtitle and a list (40 at a time) for a row, topic, talks, reads, books, etc. | "See all" on a Home row | — (not captured) |
| **Explore viewer** | Full-screen cards for every kind of tile: video plays like a reel; books show the cover and **Read it free**; articles show their image and **Read here**; series show **Open**. Save and Share on each. Back arrow returns to the grid. | Tap a non-series tile in Explore | `08-explore-viewer.png` |
| **Book reader** (PROPOSED) | PDF.js reader: title, "Page N of M", progress bar, zoom −/+ (100–250%), **Save offline**. Fetches Yaqeen's PDF live; resumes at your last page. | "Read here" on a free eBook | `22-book-reader.png` |
| **Paper / blog text reader** (PROPOSED) | Clean serif article, footnotes as tappable popups, text-size A− / A+ (85–150%), progress %, **Save offline**, and an **Original** link to Yaqeen. Fetches the page's `.md` live unless you saved it offline. | "Read here" on a paper or blog | `20-paper-reader.png` |

*Screenshot notes:* screenshot 24 was taken with test state set in the browser (a recently opened book and blog) so that Jump back in had something to show; screenshot 23 has one article saved for the same reason. The others used a fresh, empty browser profile. Screenshot 09 (Reels) was taken in headless Chrome; see section 8 about two things worth checking on a real phone.

---

### Offline mode — `25-offline-home.png`, `26-offline-paper-reader.png`, `27-offline-reels.png`, `28-offline-library-saved.png`
When the phone has no connection: a peach banner reads "You're offline. Saved books and articles still open."; Home swaps the hero for an **Available offline** list (saved books and articles); cards that need the network are dimmed and show "Needs internet" when tapped; the Reels tab says it needs a connection; and Library → Saved lists the offline items first. This is PROPOSED and not yet labelled in the app. It was tested in Chrome with the network switched off.

### Back button
The phone's Back button (or swipe) closes the top layer first: an open sheet, then a series or scholar page, reader or Explore viewer. From Reels, Explore or Library it then goes to Home, and from Home it leaves the app. The on-screen ✕ and arrows do the same thing and stay in step with it. This was added after Back was found to leave the app from anywhere.

## 3. Key user flows

**Flow A — First open, nothing in mind**
1. App opens on **Home**. The hero previews a featured series; tap **Watch** to play its first available episode, or the title to open the series page.
2. Scroll the Netflix-style rows (Most watched, Ongoing, New khutbahs & lectures …) and tap any card.
3. For something quicker, tap **Reels** (dark nav). A Yaqeen Short starts playing with sound. Swipe up for the next; double-tap to save one; tap the speaker's name to see their page, or tap **Follow**. Pull down on the first reel for a fresh shuffle.
4. Next time the app opens on whichever tab was used last.

**Flow B — Finding something to read**
*(The brief you gave mentioned "before bed". The owner's decision in `CLAUDE.md` is that this is **not** a bedtime or night-time app, and the code has no bedtime mode. This is the closest real flow.)*
1. Home → **Quick reads** (newest blog posts), or Library → **Articles**.
2. In Articles, search, switch between Papers and Blogs, and pick a topic chip (for example Faith, Psychology & Mental Health).
3. Tap an article → item sheet with description → **Read here**.
4. The text reader opens. Change the text size with A− / A+. Optionally tap **Save offline** to keep the article for reading without internet. Close it; your place is saved (`yq.pread`).
5. The article now appears in **Jump back in** (Home) and **Library → Reading**, with "% read".

**Flow C — Reading a free eBook**
1. Home → **Free eBooks**, or Explore → **eBooks** chip.
2. Tap a book → sheet → **Read here**. The app fetches Yaqeen's PDF and shows progress.
3. Zoom, scroll; optionally **Save offline** (kept in the browser Cache `yq-books`).
4. Reopen later: **Continue · p. N** from Jump back in or Library → Reading.

**Flow D — Saving to the library**
1. On a Reel: tap **Save** or double-tap the video. On a card's sheet, series page or Explore viewer: tap **Save**.
2. A toast says "Saved to your library".
3. Library → **Saved** shows it, grouped by type, with counts. Saved items live only on this phone.

**Flow E — Following a scholar**
1. Library → **Scholars** (or a scholar page, or the Follow button on a Reel).
2. Tap **Follow**; the button becomes **Following**. Follows are stored locally (`yq.follows`) and counted in Library → Saved.
3. *Follows do not yet change what any feed shows* (see section 8).

**Flow F — Binge a series**
1. Library → Series, choose a chip (for example "Quick watches" or "Binge-worthy"), or tap a Home row card.
2. Series page → **Play from the start**, or tap any episode. The video plays in a sheet; close it and tap the next episode.

**Flow G — Search**
1. Explore → tap the search box. Pick a recent or suggested search, or type.
2. Results group by Scholars, Series, Videos, Articles, Free eBooks. Tap any result.
3. No match: "Search on yaqeeninstitute.org" link.

**Flow H — Joining Yaqeen's Book Club**
1. Home → Book Club strip → Library → Clubs.
2. Read how it works; **See this season** opens yaqeeninstitute.org/bookclub.
3. Get the book from the free-eBooks row, read it in the in-app reader, and (PROPOSED) write in **My reflections**.

---

## 4. Features

**Tag meaning.** **EXISTING** = Yaqeen offers it today (content or a service Yaqeen runs). **PROPOSED** = a new idea added by this redesign. The code only prints a visible PROPOSED label in some places (marked ✔ below). Where a feature is new but has **no label in the app yet**, I have tagged it PROPOSED and marked it "unlabelled" so you can decide whether to add a label. Whether Yaqeen's own app already has a given interface feature (for example Save or Follow) cannot be checked from this code, so that is my reading, not a confirmed fact.

### Content Yaqeen already offers
| Feature | Tag | Problem it solves |
|---|---|---|
| Series with episodes (114 series, 2,044 episodes listed) | EXISTING | Long series are hard to follow; the series page lists every episode in order and plays them in place. |
| Khutbahs and lectures with YouTube video | EXISTING | Finding a recent talk without hunting across the site. |
| YouTube Shorts from Yaqeen's channel | EXISTING (owner-approved extra source; not in Yaqeen's indexes) | Gives short, low-effort entry points to Yaqeen's ideas. |
| Research papers and blog posts | EXISTING | Reading is buried in the site; Articles groups and filters it. |
| Free eBooks (15, PDF) | EXISTING | Free books are easy to miss. |
| Infographics (16) | EXISTING | Quick visual summaries in one place. |
| Scholar profiles (171) | EXISTING | Find everything by a teacher you trust. |
| Book Club (one book, 1–2 chapters a week, private journal prompt, optional discussion board, free, in Yaqeen's app) | EXISTING | Reading a whole book is hard alone. The app links to Yaqeen's own page. |

### Interface and reading features added by this redesign
| Feature | Tag | Problem it solves |
|---|---|---|
| In-app **book reader** with PDF.js, zoom, resume page, Save offline | PROPOSED ✔ (labelled in the item sheet) | Yaqeen offers the PDF only as a download; reading it in place removes friction and keeps your page. |
| In-app **paper and blog text reader**, text size, footnote popups, resume position | PROPOSED ✔ (labelled in the item sheet) | Articles open away from the app on a website; a calm reader keeps people in flow. |
| **My reflections** journal (local) | PROPOSED ✔ | Gives the Book Club's private-journal idea a home on the phone. |
| **Watch Club** (idea card only) | PROPOSED ✔ | Extends the Book Club idea to a video series. Nothing works behind it yet. |
| "Women's voices" series grouping | PROPOSED ✔ (chip in Library → Series) | One place for series featuring women's voices. |
| **Home with curated rows** (Most watched, Ongoing, themed rows, Quick reads, etc.) | PROPOSED, unlabelled | People arrive with nothing in mind; the app suggests instead of asking them to choose a topic. |
| **Featured-series hero** with preview video and Next | PROPOSED, unlabelled | A strong, effortless first suggestion. |
| **Jump back in** and Library → Reading (progress bars) | PROPOSED, unlabelled | Resume what you were doing; video progress is not tracked, only eBooks and articles. |
| **Explore 3-column mixed grid**, endless, pull-to-reshuffle | PROPOSED, unlabelled | Browsing across formats without choosing one. |
| **Explore full-screen viewer** | PROPOSED, unlabelled | Keep scrolling the feed after opening an item. |
| **Search** with recents, suggestions, grouped results | PROPOSED, unlabelled | Find content by topic, title or speaker across all types in one box. |
| **Reels tab**: vertical swipe feed, autoplay, preload, double-tap save, progress bar, sound toggle | PROPOSED, unlabelled | Low-effort discovery on a phone, familiar from Instagram. |
| **Save** (bookmarks) and **Follow** (scholars), stored on the phone | PROPOSED, unlabelled | Keep things for later; mark favourite teachers. |
| **Scholar pages** (rails per scholar) | PROPOSED, unlabelled | See all of one scholar's series, talks, writing and books together. |
| **Library → Articles filters** (kind, topic, search) | PROPOSED, unlabelled | Narrow ~280 papers and posts quickly. |
| **Share** (system share sheet or copy link) | PROPOSED, unlabelled | Pass an item to a friend. |
| **PWA**: install, open offline (shell and snapshot) | PROPOSED, unlabelled | Daily use from the home screen, even with poor signal. Videos and article/book text still need a connection unless a book was saved offline. |

---

## 5. Design system

### Colours (from `:root` and Yaqeen's site CSS, per `CLAUDE.md`)
| Role | Hex |
|---|---|
| Brand blue | `#004C9B` |
| Navy (nav, hero, theme colour) | `#002E5D` |
| Primary-500 blue | `#0052FF` |
| Tint | `#E6EDF5` |
| Orange button | `#FF8904` (dark `#DD821A`; accent `#FF9900` is used for focus outlines) |
| Ink / slates | `#0F172B`, `#1D293D`, `#45556C`, `#5A6B84` (text on the page background; chosen slightly deeper than `#62748E` to pass 4.5:1), `#90A1B9` in the brief |
| Lines | `#DCE3EC` |
| Page background | `#F3F6FA` (outside the 480px column: `#DDE5EF`) |
| Reels nav (dark) | `#0B1B30` (border `#16304F`) |
| Book reader background | `#D5DEE9`; paper reader `#FBFCFE` |
| PROPOSED badge | text `#8A4B00` on `#FFE7CC` |
| Cover palette (generated covers, chosen by hashing the title) | `#004C9B #002E5D #1C398E #0B5FB0 #1D293D #003EC4 #24507F #0F3F73` |

Yaqeen blues only; no rainbow palettes.

### Typography
- Stack: `proxima-nova, Figtree, system-ui, -apple-system, sans-serif`. Proxima Nova is Yaqeen's main font, but the app does not load it (see section 8), so **Figtree** (Google Fonts, weights 400–800) is what actually renders.
- **Source Serif 4** (Google Fonts) is an accent for reading-style text: descriptions, book titles, quotes, and the whole article reader. Headings stay sans.
- Sizes seen in the code: hero title 34px/800; section heads 19px/800; page title 26px/800; sheet title 23px/800; card title 15px/700; meta text 12px; article text 18px (scales 85–150%).

### Motif
Yaqeen's 8-pointed star (a square, the same square rotated 45°, and a circle), drawn as an inline SVG. It is a subtle pattern on generated covers and the hero, used in the logo lockup, and in the Book Club card.

### Layout and spacing
- App column max-width 480px, centred; bottom nav height 64px (`--nav`).
- Three spacing levels in `:root`: `--gut:20px` (page gutter), `--gap:10px` (between cards in a row), `--sec:26px` (between sections). Section modifiers: `.major` (38px top, editorial rows) and `.tight` (18px top, compact rows).
- Explore grid: 3 columns, 128px rows, 4px gaps.
- Row shapes differ on purpose, like Netflix: large landscape resume cards, numbered 16:9 cards, compact 176px talk cards, roomy 168px square reads, round scholar portraits on a white band, 16:9 series cards elsewhere.

### Components
- **Buttons:** pill-shaped, 44px high. Primary = orange `#FF8904` with navy text; ghost = translucent white on dark; line = white with border; blue = brand blue.
- **Cards:** series (16:9), talk, compact talk, square blog, book (spine shadow), infographic, numbered card, resume card, scholar (round).
- **Covers:** real images where available (YouTube thumbnails, article images, book covers). Otherwise a generated cover: palette colour, star pattern, bottom gradient.
- **Chips and segmented control:** pill chips (selected = navy); a scrolling segmented control for Library.
- **Sheet:** bottom sheet with 22px top corners, grab bar, swipe-down to close. **Page:** full-screen overlay with a back button. **Toast:** short status message.
- **PROPOSED badge:** `<span class="prop">Proposed</span>`.
- **Icons:** inline SVG, 2px strokes.

### Modes: light, dark, bedtime
- **Light only.** There is no dark mode, no `prefers-color-scheme` rule and no theme switch.
- **No bedtime or night mode.** The owner decided this is not a bedtime app.
- Dark surfaces exist only as fixed design choices: the Reels tab (dark bottom nav `#0B1B30`, black video background) and the navy hero and Book Club card.
- **Reduced motion:** honoured. Transitions and animations are switched off, and the hero and Reels do not autoplay video.

### Accessibility in the code
Visible focus ring (`:focus-visible`, 3px `#FF9900`); `aria-label` on icon buttons; `aria-pressed` on toggles and chips; `aria-current` on the active tab; closed overlays are `inert`; sheets and readers are `role="dialog"` and return focus on close; progress bars have `role="progressbar"`; live regions for toasts and counts. No formal accessibility audit has been run (section 8).

---

## 6. Content model

### Content types used (snapshot of 19 Dec 2026)
| Type | Count | Fields stored | Where it comes from |
|---|---|---|---|
| Series | 114 | title, episode count, description, link, episodes (title, link, date, speaker, YouTube ID) | Yaqeen indexes plus episode pages. 2,044 episodes listed, 2,028 with a YouTube ID. |
| Khutbahs | 314 entries | title, speaker, link, date, kind, YouTube ID, description, tags | Yaqeen indexes |
| Lectures | 90 entries | same as khutbahs | Yaqeen indexes |
| YouTube Shorts | 1,471 | YouTube ID, title, speaker, date | Owner's seed file plus YouTube's Shorts RSS feed |
| Papers | 213 | title, authors, description, topic, link, image URL | `llms-papers.txt` |
| Blog posts | 65 | title, authors, date, topic, short description, image URL | `llms-full.txt` |
| Free eBooks | 15 | title, author, description, link, PDF link, cover | `llms-books.txt` plus Yaqeen's books API |
| Infographics | 16 | title, link, topic | Yaqeen indexes |
| Scholars | 171 | name, role, link, number of works, photo URL | Yaqeen indexes |

Shorts are not in Yaqeen's indexes; they are an owner-approved extra source. Blog and paper images come from reading only the `og:image` tag of each page (owner-approved exception). No paper, book or transcript text is stored in the repo. The readers fetch it live when opened.

### How content is grouped
- **By format** (the `KIND` labels): Series, Episode, Khutbah, Lecture, Short, Paper, Blog, Free eBook, Infographic. Explore's chips and Library's segments follow these.
- **By topic**, from Yaqeen's own labels on papers, blogs and infographics: Faith (67), Politics & Practical Theology (46), Psychology & Mental Health (36), History (32), Sharia (29), Family & Community (23), Allah (21), Acts of Worship (17), Nature & Science (9), General Psychology (4), plus very small ones (Education 2, Islamophobia, Islam in the West, Epistemology, Afterlife: 1 each). Two names are shortened in the UI ("Mental Health", "Politics"). Counts are for papers and blogs combined; infographic topics are also in the snapshot. Library → Articles shows topic chips only where there are 5 or more items. Khutbahs and lectures carry a `tags` field in the snapshot, but the app does not use it.
- **By curated row, for series.** These groupings are the app's own, not Yaqeen's tags. Some rows list series by title in a chosen order; others are computed from the data:

| Row | How it is built |
|---|---|
| Most watched | Listed by title, following total playlist views on Yaqeen's YouTube channel (owner's inventory, Dec 2026) |
| Ongoing | Computed: new episode in the last 45 days |
| Life after death; Walk with the Prophet ﷺ & his Companions; When your heart feels heavy; Understand the Qur'an; Real talk for modern life; Know your Lord; Build a daily habit; Doubts, answered; History that still matters | Listed by title |
| Women's voices | Listed by title (PROPOSED) |
| Ramadan & Dhul Hijjah | Computed from the title |
| Dr. Omar Suleiman; Imam Tom Facchine; Sh. Abdullah Oduro; Sh. Mohammad Elshinawy | Computed from the presenter (the most frequent speaker in the series' episodes) |
| Binge-worthy | Computed: 30 episodes or more |
| Quick watches | Computed: 7 episodes or fewer |

- **By time to read: not modelled.** There is no reading-time, length or duration field in the snapshot or the code. The only time-related signals are episode counts on series, "Binge-worthy" (30+) and "Quick watches" (≤7), dates, and your own reading progress (page of a book, % of an article). Video length and "minutes to read" are not shown.

### What is stored on the device
| Key / store | Holds |
|---|---|
| `yq.saved` | Saved item IDs |
| `yq.recent` | Recently opened (last 12), drives Jump back in and Library → Reading |
| `yq.follows` | Followed scholars |
| `yq.journal` | "My reflections" entries |
| `yq.read` | eBook page positions |
| `yq.pread`, `yq.pfs` | Article reading position and text size |
| `yq.sound`, `yq.heroSound` | Sound preferences for Reels and the hero |
| `yq.qrecent` | Recent searches |
| Session storage `yq.tab` | Current tab |
| Cache `yq-books` | Optional offline book copies (only when you tap Save offline) |
| Cache `yq-papers` | Optional offline article text (only when you tap Save offline in the article reader) |
| Cache `yq-v1` | App shell and snapshot |

---

## 7. Changes from the earlier prototype, and why

"Earlier prototype" means the first commit (`385f9b4`, "phone-first redesign prototype") compared with the current code. The reasons come from commit messages and `CLAUDE.md`; where the reason is not written down, I say so.

| Change | Why (as recorded) |
|---|---|
| **Reels now lead with Yaqeen's YouTube Shorts** (full-screen vertical, muted→sound-on, loops) instead of only khutbah/lecture clips. Shorts also appear in Explore (a Shorts chip and the For you mix) and in search. Seed grew from 60 (per CLAUDE.md) to 1,471 Shorts (commit `1862e70`); Reels use the newest 300. | Yaqeen's Shorts aren't in its indexes; the owner approved YouTube's Shorts feed plus their own inventory as a source. |
| **Reels became Instagram-style:** fills the screen, preloads the next video, sound on by default, double-tap to save, Follow beside the speaker, progress bar. The "Want something longer?" stop screen and the Next button were removed. | Owner decision, 19 Dec 2026: the feed should be endless like Instagram. |
| **App opens on Home for new visitors, then remembers the last tab used** (it briefly opened on Reels for everyone). | Owner wanted Reels first for themselves only; there are no accounts, so the app remembers the last tab per device. |
| **Explore rebuilt:** endless feed, search with recent and suggested searches, grouped results, cleaner grid, full-screen viewer for every item type. Added Shorts chip. | Commit `418ed0b` and `a3375a4`. Supports the "easy, low-effort, like Instagram" goal. |
| **Series page:** tapping a series lists its episodes and plays them in place; hero shows a "Play from the start / Play latest" button. | Next-task 2 in `CLAUDE.md`. |
| **Scholar pages** with follow and rails. | Commit `733b25a`. |
| **In-app paper and blog reader**, plus 65 blog posts and article images, **Library → Articles** with filters. | Owner relaxed the "no paper text" rule on 19 Dec 2026, on the basis that text is fetched live and not stored. Labelled PROPOSED. |
| **In-app book reader** with real book covers rendered from each PDF. | Owner relaxed the rule for free eBooks on 19 Dec 2026, same basis. Labelled PROPOSED. |
| **New Home visual system:** rows with different shapes, three spacing levels, numbered "Most watched", compact talks, square "Quick reads", round scholar portraits, large resume cards. | Commit `4af4f3b`; modelled on Netflix pacing. |
| **Library → Reading** tab shows suggestions when empty. | Commit `733b25a`. |
| **PWA, real series covers, real episode video in reels**, and an accessibility pass (focus ring, labels, reduced motion) are in the code. | These were next-tasks 3–6 in `CLAUDE.md`. See section 8 on the doc being out of date. |

The first-commit file already had the four tabs, Jump back in, a Reels tab with a stop screen (`REEL_STOP=8`), the in-app readers and the curated series rows, so those are not new changes.

---

## 8. Unfinished or uncertain

### Things I could not confirm, or that conflict
1. **`CLAUDE.md` is out of date in several places.** It says the Library has segments "Series, Scholars, Clubs and Saved"; the code has seven (Reading, Series, Scholars, Articles, Infographics, Clubs, Saved). It lists an Infographics row on Home; the code has none on Home (infographics live in Library and Explore). It says the Shorts seed holds 60; the seed and snapshot now hold 1,471. Its "Next tasks" 2–6 appear to be done already (series page, inline reel video, real covers, PWA, an accessibility pass in the code). I did not edit `CLAUDE.md`.
2. **Proxima Nova is not actually loaded.** The font stack names it first, but there is no Typekit link anywhere in `index.html`, so it only appears if installed on the device. Figtree renders for everyone else. The brief says the real font loads from Yaqeen's Typekit.
3. **Bedtime.** You asked for a "before bed" flow and bedtime mode. `CLAUDE.md` says the owner decided this is not a bedtime app, and I found no bedtime or dark-theme code. Section 3 flow B and section 5 reflect that. If the case study needs a bedtime angle, it would be a new proposal.
4. **No "time to read" data** exists (see section 6).
5. **EXISTING vs PROPOSED for interface features** (Home rows, Reels, Explore, Save, Follow, Share, search, scholar pages, Jump back in, PWA) is my judgement. The brief only names Book Club as a real Yaqeen feature and Watch Club, My reflections and the readers as PROPOSED. I could not check what Yaqeen's own app offers.
6. **Several new features carry no visible PROPOSED label in the app**, although the brief says every new feature should (see section 4). The labelled ones are: the two readers, My reflections, Watch Club and the "Women's voices" chip.
7. **The series rows** (for example "Women's voices", "Doubts, answered") and the "Most watched" ranking are the owner's own curation, not Yaqeen's taxonomy.

### Known gaps in the build
- **Follow does nothing beyond a button and a count.** Following a scholar is stored but does not change Home, Explore or Reels.
- **Video progress is not tracked**, so Jump back in has progress bars only for eBooks, papers and blogs.
- **Watch Club** is a description only.
- **Book Club** is a link to Yaqeen's page plus a how-it-works summary; no real club features (no schedule, no discussion).
- **Offline:** the shell and snapshot open offline, and books and articles you saved with Save offline can be read (see the Offline mode section). Videos, Reels, thumbnails, and any book or article you did not save need a connection. The app detects offline from the browser's online/offline signal, so a Wi-Fi connection with no real internet may not trigger offline mode.
- **Snapshot freshness:** content is a daily snapshot (generated 19 Dec 2026). 16 of 2,044 listed episodes have no YouTube ID and open on Yaqeen instead. Series without a cover image or video get a generated cover.
- **Scholars** without a photo show initials on a colour.
- **Reels shows 300 Shorts and 24 talks at a time**, though the snapshot holds 1,471 Shorts. On first open these are the newest; pulling down on the first reel draws a random 300.
- **Dead code:** the `REEL_STOP` constant (from the removed stop screen) is still declared in `index.html` but no longer used.

### Things to check on a real phone
In the headless-Chrome screenshot of Reels (`09-reels.png`):
- the **"Reels" title overlaps the YouTube embed's own title bar** at the top left, so the two read as one run of text;
- **YouTube's transport controls (previous / pause / next)** were visible over the video, though the embed is configured with `controls=0`.
These may be artefacts of headless Chrome (no real touch or autoplay state), but they should be looked at on a device before showing Yaqeen.

### Not done
- No automated tests exist in the repo.
- No formal accessibility audit or contrast check beyond the colour note in `:root`.
- The screenshots cover phone size only (390×844). No tablet or desktop layout was checked. The app is simply a centred 480px column there.
- "See all" list pages and the Explore tile-to-sheet for non-video items were not captured.
- Instagram content is intentionally not used (no public API, and embeds would leave the app).

---

## Screenshots

Saved in [`screenshots/`](screenshots/) at 390×844 (retina 780×1688 PNGs), taken 20 Dec 2026 from the running app. The console reported **no errors** during the capture run.

| File | Screen |
|---|---|
| `01-home.png` | Home, top (hero, Book Club strip, Most watched) |
| `02-home-scrolled.png` | Home, scrolled |
| `03-home-scrolled-more.png` | Home, further down |
| `24-home-with-jump-back-in.png` | Home with Jump back in (test state set) |
| `04-explore.png` | Explore, For you grid |
| `05-explore-search-suggestions.png` | Explore, search focused (recent / suggested) |
| `06-explore-search-results.png` | Explore, grouped results for "jannah" |
| `07-explore-articles-chip.png` | Explore, Articles chip (image tiles; only some show a title) |
| `08-explore-viewer.png` | Explore full-screen viewer (an episode; its video was still buffering when captured) |
| `09-reels.png` | Reels |
| `10-library-series.png` | Library → Series |
| `11-library-series-filtered.png` | Library → Series, "Life after death" chip |
| `12-library-scholars.png` | Library → Scholars |
| `13-library-articles.png` | Library → Articles |
| `14-library-infographics.png` | Library → Infographics |
| `15-library-clubs.png` | Library → Clubs |
| `16-library-reading-empty.png` | Library → Reading (empty state) |
| `23-library-saved.png` | Library → Saved |
| `25-offline-home.png` | Home while offline (banner, Available offline) |
| `26-offline-paper-reader.png` | Saved article reading offline |
| `27-offline-reels.png` | Reels while offline |
| `28-offline-library-saved.png` | Library → Saved while offline |
| `17-series-page.png` | Series page |
| `18-item-sheet-episode-player.png` | Item sheet with episode player |
| `19-scholar-page.png` | Scholar page |
| `20-paper-reader.png` | Paper / blog text reader |
| `21-book-sheet.png` | Free eBook sheet |
| `22-book-reader.png` | Free eBook reader |
