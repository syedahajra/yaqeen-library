#!/usr/bin/env python3
"""Build site/data/snapshot.json from Yaqeen Institute's public llms indexes.

Usage:  python3 scripts/snapshot.py            (full run, fetches episode pages for YouTube IDs)
        python3 scripts/snapshot.py --quick    (indexes only, no per-episode requests)

Only uses public machine-readable files Yaqeen publishes for this purpose
(https://yaqeeninstitute.org/llms.txt). Stores titles, short descriptions,
links, YouTube IDs and book PDF links. Book text itself is never stored; the
in-app reader fetches the PDF from Yaqeen's host at read time.
"""
import json, re, sys, time, urllib.request, urllib.error, datetime, pathlib
from concurrent.futures import ThreadPoolExecutor

Y = 'https://yaqeeninstitute.org'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'site' / 'data' / 'snapshot.json'
UA = {'User-Agent': 'yaqeen-library-personal/1.0'}
QUICK = '--quick' in sys.argv
EPISODES_PER_SERIES = None   # None = everything the index lists
TALKS = None
WORKERS = 8


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if 400 <= e.code < 500:          # permanent (400/404): retrying won't help
                print('  ! skip', e.code, url, file=sys.stderr)
                return ''
            if i == tries - 1:
                return ''
            time.sleep(2 * (i + 1))
        except Exception as e:  # noqa
            if i == tries - 1:
                print('  ! failed', url, e, file=sys.stderr)
                return ''
            time.sleep(2 * (i + 1))


def polite():
    time.sleep(0.1)


def split_author(rest):
    parts = rest.split('. ')
    i, au = 0, parts[0]
    while i + 1 < len(parts) and re.search(r'(^|[ ,])(Dr|Sh|Ust|Mr|Ms|Mrs|St|Jr|[A-Z])$', au):
        i += 1
        au = au + '. ' + parts[i]
    return au.strip(), '. '.join(parts[i + 1:]).strip()


def papers():
    out, topic = [], None
    for line in get(Y + '/llms-papers.txt').splitlines():
        m = re.match(r'^### (.+)', line)
        if m:
            topic = m.group(1).strip()
            continue
        m = re.match(r'^- \[(.+?)\]\((https://yaqeeninstitute\.org/read/[^)]+)\) — (.*)', line)
        if m and topic and topic not in ('Data', 'Additional Papers'):
            a, d = split_author(m.group(3))
            out.append(dict(t=m.group(1), u=m.group(2), a=a, d=d[:240], topic=topic))
    return out


def blogs():
    """Blog posts: Yaqeen's /read/blog/ pages are listed (with metadata) in llms-full.txt, linked from llms.txt.
    Only the title, author, date, topic and a short description are kept; the text is fetched live in the app."""
    raw = get(Y + '/llms-full.txt')
    out = []
    for chunk in re.split(r'\n---\s*\nURL: ', raw)[1:]:
        url, _, rest = chunk.partition('\n')
        url = url.strip()
        if '/read/blog/' not in url:
            continue
        t = re.search(r'^# (.+)', rest, re.M)
        if not t:
            continue
        def field(name):
            m = re.search(r'^\*\*' + name + r':\*\*\s*(.*)', rest, re.M)
            return m.group(1).strip() if m else ''
        paras = [x for x in (y.strip() for y in rest.split('\n\n')) if x and not x.startswith(('#', '**', '>', '-', '---', 'URL:', '['))]
        d = paras[0] if paras else ''
        pub = field('Published')
        try:
            date = datetime.datetime.strptime(pub, '%B %d, %Y').date().isoformat()
        except ValueError:
            date = ''
        topic = field('Topics').split(',')[0].strip()
        t = re.sub(r'\s*\|\s*Blog$', '', t.group(1).strip())
        out.append(dict(t=t, u=url, a=field('Authors?'), d=re.sub(r'\[\^\d+\]', '', re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', d))[:240], topic=topic, date=date))
    out.sort(key=lambda b: b['date'], reverse=True)
    return out


def book_pdf(url):
    """Direct PDF link for a book, from Yaqeen's public books API (listed in llms.txt).
    The PDF host sends CORS headers, so the in-app reader can fetch it live; nothing is stored here."""
    raw = get(Y + '/api/v1/webmcp/books?slug=' + url.rstrip('/').rsplit('/', 1)[-1])
    polite()
    try:
        link = json.loads(raw).get('download_url') or ''
    except Exception:
        return ''
    return link if link.lower().split('?')[0].endswith('.pdf') else ''


def books():
    txt = get(Y + '/llms-books.txt')
    out = [dict(t=m.group(1), a=m.group(2).strip(), d=m.group(3).strip()[:240], u=m.group(4))
           for m in re.finditer(r'- \*\*(.+?)\*\* — (.+?)\n\s+(.+?)\n\s+URL: \[[^\]]*\]\(([^)]+)\)', txt)]
    for b in out:
        pdf = book_pdf(b['u'])
        if pdf:
            b['pdf'] = pdf
        cover = OUT.parent.parent / 'covers' / (b['u'].rstrip('/').rsplit('/', 1)[-1] + '.jpg')
        if cover.exists():                      # made by scripts/make_book_covers.js
            b['img'] = 'covers/' + cover.name
    return out


def episodes_from(md, limit):
    out = []
    for m in re.finditer(r'^\d+\. \[(.+?)\]\((https://[^)]+?)(?:\.md)?\) — (.+?) \((\d{4}-\d\d-\d\d)\)', md, re.M):
        t, sp = m.group(1), ''
        mm = re.match(r'(.+?) \| (?:Khutbah|Lecture)s? (?:by|with) (.+)', t)
        if mm:
            t, sp = mm.group(1), mm.group(2)
        out.append(dict(t=t, a=sp or m.group(3), u=m.group(2), date=m.group(4)))
        if limit and len(out) >= limit:
            break
    return out


IMG_CACHE = {}
CACHE = {}   # episode url -> fields fetched on an earlier run, so a refresh only fetches what's new


def load_cache():
    if not OUT.exists():
        return
    try:
        old = json.loads(OUT.read_text(encoding='utf-8'))
    except Exception:
        return
    eps = [e for s in old.get('series', []) for e in s.get('eps', [])] + old.get('khutbahs', []) + old.get('lectures', [])
    for sc in old.get('scholars', []):
        if sc.get('img'):
            IMG_CACHE[sc['u']] = sc['img']
    for a in old.get('papers', []) + old.get('blogs', []):
        if a.get('img'):
            IMG_CACHE[a['u']] = a['img']
    for e in eps:
        if e.get('yt') or e.get('d'):
            CACHE[e['u']] = {k: e[k] for k in ('yt', 'd', 'tags') if k in e}


def enrich(ep):
    """Fetch an episode's .md page for its YouTube ID, description and topics."""
    if QUICK:
        return ep
    if ep['u'] in CACHE:
        ep.update(CACHE[ep['u']])
        return ep
    # Yaqeen's .md endpoint answers 400 for slugs containing the percent-encoded
    # ﷺ glyph (%ef%b7%ba) in any encoding, so those episodes can't be enriched
    # from the machine-readable index. They keep a link to Yaqeen instead.
    if '%ef%b7%ba' in ep['u'].lower():
        return ep
    md = get(ep['u'] + '.md')
    polite()
    m = re.search(r'\*\*YouTube:\*\*\s*https?://(?:youtu\.be/|www\.youtube\.com/watch\?v=)([\w-]{11})', md)
    if m:
        ep['yt'] = m.group(1)
    m = re.search(r'## Description\n+(.+?)\n\n', md, re.S)
    if m:
        ep['d'] = m.group(1).strip()[:240]
    m = re.search(r'\*\*Topics:\*\*\s*(.+)', md)
    if m:
        ep['tags'] = [x.strip() for x in m.group(1).split(',')][:4]
    return ep


def original_series_eps(md):
    """Yaqeen Originals (e.g. /the-mongols) use '### Episode N: Title / URL: / Published:' plus a '## Trailer' link."""
    out = []
    for m in re.finditer(r'^### (?:Episode \d+: )?(.+?)\nURL: (\S+)\nPublished: (\w+ \d+, \d{4})', md, re.M):
        try:
            date = datetime.datetime.strptime(m.group(3), '%B %d, %Y').date().isoformat()
        except ValueError:
            date = ''
        t, sp = m.group(1).strip(), ''
        mm = re.match(r'(.+?) \| (.+?) \| (.+)', t)
        if mm:
            t, sp = mm.group(1), mm.group(3)
        out.append(dict(t=t, a=sp, u=m.group(2), date=date))
    out.reverse()                                   # newest first, like every other series
    tr = re.search(r'## Trailer\n\[(.+?)\]\((https://[^)]+)\)', md)
    if tr:
        out.append(dict(t=tr.group(1), a='', u=tr.group(2), date=''))
    pres = re.search(r'\*\*Presenter:\*\* \[(.+?)\]', md)
    for e in out:
        e['a'] = e['a'] or (pres.group(1) if pres else '')
    return out


def series():
    txt = get(Y + '/llms-video-and-audio.txt')
    out = []
    for m in re.finditer(r'^#{3,4} (.+?)\n(?:(.+?)\n)?URL: \[[^\]]*\]\((https://yaqeeninstitute\.org/[^)]+)\)', txt, re.M):
        name, desc = m.group(1).strip(), (m.group(2) or '').strip()
        if desc.startswith('URL:'):
            desc = ''
        n = re.search(r'\((\d+) episodes\)', name) or re.search(r'in (\d+) episodes', desc)
        s = dict(t=re.sub(r'\s*\(\d+ episodes\)', '', name), n=int(n.group(1)) if n else None, d=desc[:240], u=m.group(3))
        if s['u'].rstrip('/').rsplit('/', 1)[-1] in ('khutbahs', 'lecture', 'lectures'):
            continue          # handled by talks()
        out.append(s)
    for s in out:
        if '/series/' not in s['u']:
            md = get(s['u'] + '.md')
            polite()
            eps = original_series_eps(md)
            if eps:
                n = re.search(r'(\d+) episodes', md)
                if n:
                    s['n'] = int(n.group(1))
                about = re.search(r'## About\n+(.+?)\n\n', md, re.S)
                if about and not s.get('d'):
                    s['d'] = about.group(1).strip()[:240]
                with ThreadPoolExecutor(WORKERS) as ex:
                    s['eps'] = list(ex.map(enrich, eps))
                print(f"  original {s['t'][:40]}: {len(eps)} eps", file=sys.stderr)
            continue
        md = get(s['u'] + '.md')
        polite()
        n = re.search(r'\*\*Episodes:\*\*\s*(\d+)', md)
        if n:
            s['n'] = int(n.group(1))
        eps = episodes_from(md, EPISODES_PER_SERIES)
        with ThreadPoolExecutor(WORKERS) as ex:                    # YouTube IDs for all episodes
            s['eps'] = list(ex.map(enrich, eps))
        print(f"  series {s['t'][:40]}: {len(eps)} eps", file=sys.stderr)
    return out


def talks(slug, kind):
    eps = episodes_from(get(f'{Y}/series/{slug}.md'), TALKS)
    for e in eps:
        e['kind'] = 'Lecture' if '/lecture/' in e['u'] else kind
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(enrich, eps))
    return eps


def scholar_img(sc):
    """Photo URL from the profile JSON that each scholar's .md page links to (we store the URL only)."""
    if sc['u'] in IMG_CACHE:
        sc['img'] = IMG_CACHE[sc['u']]
        return sc
    if QUICK:
        return sc
    raw = get(Y + '/api/v1/webmcp/scholar?slug=' + sc['u'].rsplit('/', 1)[-1])
    polite()
    try:
        img = json.loads(raw).get('thumbnail') or ''
    except Exception:
        img = ''
    if img.startswith('https://'):
        sc['img'] = img
    return sc


SHORTS_CHANNEL = 'UC3vHW2h22WE-pNi5WJtRIjg'   # Yaqeen's YouTube channel; its Shorts-only playlist is UUSH + the rest of the id
SPEAKER = re.compile(r'^(Dr\.|Sh\.|Imam|Ust\.?|Ustadh|Ustadha|Prof\.|Mufti)\s', re.I)
ALIAS = {'Imam Tom': 'Tom Facchine', 'Imam Tom Facchine': 'Tom Facchine'}


def split_short(title):
    """'Hook line | Dr. Omar Suleiman' -> (hook line, speaker)"""
    title = re.sub(r'\s*#\w+', '', title).strip()
    if ' | ' in title:
        head, tail = title.rsplit(' | ', 1)
        tail = tail.strip()
        if SPEAKER.match(tail) and len(tail) < 40:
            return head.strip(), ALIAS.get(tail, tail)
    return title, ''


def shorts():
    """Yaqeen's YouTube Shorts: a seed list (owner's Chrome inventory, 19 Dec 2026), plus anything already in the last
    snapshot, plus the newest 15 from YouTube's official Shorts feed. Only id, title, speaker and date are stored."""
    seen = {}
    seed = pathlib.Path(__file__).with_name('shorts_seed.json')
    if seed.exists():
        for x in json.loads(seed.read_text(encoding='utf-8')):
            t, a = split_short(x['title'])
            seen[x['yt']] = dict(yt=x['yt'], t=t, a=a, date=x['date'])
    if OUT.exists():
        try:
            for x in json.loads(OUT.read_text(encoding='utf-8')).get('shorts', []):
                seen[x['yt']] = x
        except Exception:
            pass
    if not QUICK:
        feed = get(f'https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH{SHORTS_CHANNEL[2:]}')
        for m in re.finditer(r'<entry>.*?<yt:videoId>([\w-]{11})</yt:videoId>.*?<title>(.*?)</title>.*?<published>(\d{4}-\d\d-\d\d)', feed or '', re.S):
            import html
            t, a = split_short(html.unescape(m.group(2)))
            seen[m.group(1)] = dict(yt=m.group(1), t=t, a=a, date=m.group(3))
    out = sorted(seen.values(), key=lambda x: x['date'], reverse=True)[:2000]
    for x in out:
        x['u'] = 'https://www.youtube.com/shorts/' + x['yt']
    return out


def article_img(a):
    """The cover image each paper / blog page declares in its og:image tag (owner-approved exception to
    'no HTML scraping', 19 Dec 2026). Only the URL is stored, resized to 480px by Yaqeen's image host."""
    if a['u'] in IMG_CACHE:
        a['img'] = IMG_CACHE[a['u']]
        return a
    if QUICK:
        return a
    html = get(a['u'])
    polite()
    m = re.search(r'property="og:image"\s+content="([^"]+)"', html or '')
    if m:
        img = m.group(1).replace('&amp;', '&')
        if img.startswith('https://i.yaqeeninstitute.org/'):
            img = re.sub(r'([?&])w=\d+', r'\1w=480', img)
            a['img'] = img
    return a


def scholars():
    txt = get(Y + '/llms-scholars.txt')
    out = [dict(t=m.group(1), u=m.group(2), role=m.group(3) or '', n=int(m.group(4).replace(',', '')))
            for m in re.finditer(r'^- \[(.+?)\]\((https://yaqeeninstitute\.org/team/[^)]+)\): (?:(.+?), )?([\d,]+) works?', txt, re.M)]
    with ThreadPoolExecutor(WORKERS) as ex:
        return list(ex.map(scholar_img, out))


INFOGRAPHICS = [
    ("Debunked! 5 Myths About Muslim Women", "5-myths-about-women-in-islam-infographic", "Family & Community"),
    ("Taqiyya: Can Muslims Lie for the Sake of Islam?", "taqiyya-license-to-lie-infographic", "Sharia"),
    ("Age of Aisha (ra): Was She Really a “Child” When She Married?", "was-the-age-of-aisha-always-problematic-inforgraphic", "History"),
    ("Religious Tolerance or Injustice? Minorities Under the Ottoman Millet System", "tolerance-or-injustice-religious-minorities-infographic", "History"),
    ("Touched by Trauma: Your Lord Has Not Left You Alone", "part-1-touched-by-trauma-your-lord-has-not-left-you-alone", "Psychology & Mental Health"),
    ("How to Spend Your Night in Worship", "how-to-spend-your-night-in-worship-infographic", "Faith"),
    ("How to be a Mindful Muslim", "how-to-be-a-mindful-muslim-infographic", "Psychology & Mental Health"),
    ("A Miraculous Revelation", "a-miraculous-revelation-infographic", "Faith"),
    ("Hajj: Abraham's Legacy", "hajj-abrahams-legacy-infographic", "Faith"),
    ("Fruits of Charity", "fruits-of-charity", "Family & Community"),
    ("Ramadan Prep: 10 Essential Tips", "ramadan-prep-10-essential-tips", "Faith"),
    ("Stoning and Hand Cutting: Understanding the Hudud and the Shariah in Islam", "stoning-and-hand-cutting-the-hudud-and-shariah-in-islam-infographic", "Sharia"),
    ("Dhimmis and Jizya: Religious Minorities Under Muslim Rule", "religious-minorities-under-muslim-rule-infographic", "History"),
    ("The Beautiful Story of Jesus Son of Mary (peace be upon them)", "the-beautiful-story-of-jesus-son-of-mary-infographic", "Faith"),
    ("5 Steps to Mastering the Art of Worship", "5-steps-to-mastering-the-art-of-worship-infographic", "Faith"),
    ("Echoes of Abraham (as): Scenes From His Life", "echoes-of-abraham-scenes-from-his-life-infographic", "History"),
]


def main():
    print('Fetching Yaqeen indexes…', file=sys.stderr)
    load_cache()
    print(f'  {len(CACHE)} episodes cached from the last snapshot', file=sys.stderr)
    data = dict(
        generated=datetime.date.today().isoformat(),
        papers=papers(), blogs=blogs(), shorts=shorts(), books=books(), scholars=scholars(),
        infographics=[dict(t=t, u=f'{Y}/infographics/{s}', topic=tp) for t, s, tp in INFOGRAPHICS],
    )
    with ThreadPoolExecutor(WORKERS) as ex:
        data['papers'] = list(ex.map(article_img, data['papers']))
        data['blogs'] = list(ex.map(article_img, data['blogs']))
    print(f"  article images: {sum(1 for a in data['papers'] + data['blogs'] if a.get('img'))} of {len(data['papers']) + len(data['blogs'])}", file=sys.stderr)
    data['khutbahs'] = talks('khutbahs', 'Khutbah')
    data['lectures'] = talks('lecture', 'Lecture')
    data['series'] = series()
    for k, v in data.items():
        if isinstance(v, list):
            print(f'{k}: {len(v)}', file=sys.stderr)
    if len(data['papers']) < 50 or len(data['series']) < 10:
        sys.exit('Snapshot looks too small; index format may have changed. Not overwriting.')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    print('Wrote', OUT, file=sys.stderr)


if __name__ == '__main__':
    main()
