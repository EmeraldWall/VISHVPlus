"""Builds the VISHVPlus website.

Run from the repository root:  python3 tools/build_site.py
Page text that must stay word-for-word (privacy policy, terms, support form)
lives in tools/content/. Everything else is defined below.
Minifying CSS/JS needs Node.js (npx esbuild); without it the unminified files are used.

Do not edit the .html pages in the root and apps/ folders: this script overwrites them.
FAQs and "last updated" dates are in tools/content/meta.json. Styles are in assets/style.css.

If the repository is renamed, the site's address changes: update SITE_URL below and REPO in
tools/content/support_script.html, then rebuild. README.md has the address too.

The share images in assets/social/ (1200x630) are not made here. Replace them by hand if a
page's headline changes.
"""
import hashlib
import html
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "tools" / "content"
META = json.loads((CONTENT / "meta.json").read_text())

# Public address of the site. Change this one line if the site moves, then rebuild.
SITE_URL = "https://vishvplus.github.io/VISHVPlus/"

# Set to True once VisaryPDF 2.8 can be downloaded from the Microsoft Store, then rebuild.
VISARYPDF_2_8 = False

DC_STORE = "https://apps.microsoft.com/detail/9N9BN0W920H2?hl=en-us&gl=IN&ocid=pdpshare"
VP_STORE = "https://apps.microsoft.com/detail/9P708BJJZGDN"
HW_URL = "https://hostinwork.com/"
HW_PLANS = "https://hostinwork.com/web-hosting/compare-plans/"
LL_URL = "https://www.luvrluvr.com/"
BADGE_IMG = "https://get.microsoft.com/images/en-us%20dark.svg"
EXT = ' target="_blank" rel="noopener"'

SPECULATION = ('<script type="speculationrules">{"prefetch":[{"where":{"and":[{"href_matches":"/*"},'
               '{"not":{"selector_matches":"[target=_blank]"}}]},"eagerness":"moderate"}]}</script>')


# ---------------------------------------------------------------- assets

def build_assets():
    """Minify CSS/JS with esbuild when available; return the cache-busting version."""
    css, js = ROOT / "assets/style.css", ROOT / "assets/main.js"
    out_css, out_js = ROOT / "assets/style.min.css", ROOT / "assets/main.min.js"
    npx = shutil.which("npx")
    ok = False
    if npx:
        args = ["--minify", "--target=chrome109,firefox115", "--log-level=warning"]
        ok = all(subprocess.run([npx, "--yes", "esbuild", str(src), *args, f"--outfile={dst}"], cwd=ROOT).returncode == 0
                 for src, dst in ((css, out_css), (js, out_js)))
    if not ok:
        shutil.copyfile(css, out_css)
        shutil.copyfile(js, out_js)
    return hashlib.sha1(out_css.read_bytes() + out_js.read_bytes()).hexdigest()[:8]


VERSION = "dev"


# ---------------------------------------------------------------- page chrome

def head(title, desc, p, path, og="og-home.png", og_alt="VISHVPlus: Windows apps and web hosting"):
    """path is the page's address below SITE_URL; None means "do not index" (the 404 page)."""
    url = SITE_URL + (path or "")
    where = '<meta name="robots" content="noindex">' if path is None else f'''<link rel="canonical" href="{url}">
<meta property="og:url" content="{url}">'''
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#1d253f">
{where}
<meta property="og:type" content="website">
<meta property="og:site_name" content="VISHVPlus">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE_URL}assets/social/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{og_alt}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{p}assets/favicon-96.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png">
<link rel="preload" href="{p}assets/fonts/pt-sans-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p}assets/fonts/pt-sans-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}assets/style.min.css?v={VERSION}">
{SPECULATION}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


NAV = [("desclock", "apps/DesClock.html", "DesClock"), ("visarypdf", "apps/VisaryPDF.html", "VisaryPDF"),
       ("hosting", "index.html#hosting", "Hosting"), ("support", "support.html", "Support"),
       ("privacy", "privacy-policy.html", "Privacy")]


def header(active, p):
    links = "\n".join(
        f'      <a href="{p}{href}"{" aria-current=" + chr(34) + "page" + chr(34) if key == active else ""}>{label}</a>'
        for key, href, label in NAV)
    return f"""<header class="header">
  <div class="wrap header-inner">
    <a class="brand" href="{p}index.html" aria-label="VISHVPlus home"><img src="{p}assets/brand/wordmark.svg" alt="VISHVPlus" width="877" height="169"></a>
    <nav class="nav" aria-label="Main">
{links}
    </nav>
    <a class="btn btn-ink btn-sm" href="{p}index.html#apps">Get the apps</a>
  </div>
</header>
"""


def footer(p):
    return f"""<footer class="footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <img src="{p}assets/brand/wordmark-white.svg" alt="VISHVPlus" width="888" height="178">
      <p>Maker of DesClock and VisaryPDF for Windows. Hosting at hostinwork.com.</p>
    </div>
    <div>
      <h2>Apps</h2>
      <a href="{p}apps/DesClock.html">DesClock</a>
      <a href="{p}apps/VisaryPDF.html">VisaryPDF</a>
    </div>
    <div>
      <h2>Websites</h2>
      <a href="{HW_URL}"{EXT}>hostinwork.com</a>
      <a href="{LL_URL}"{EXT}>luvrluvr.com</a>
    </div>
    <div>
      <h2>Company</h2>
      <a href="{p}support.html">Support</a>
      <a href="{p}privacy-policy.html">Privacy Policy</a>
      <a href="{p}terms.html">Terms of Service</a>
    </div>
  </div>
  <div class="wrap footer-bottom">
    <span>&copy; <span data-year>2026</span> VISHVPlus</span>
  </div>
</footer>
"""


def tail(p, extra=""):
    return f'<script src="{p}assets/main.min.js?v={VERSION}" defer></script>\n{extra}</body>\n</html>\n'


def badge(url, name, lazy=True):
    lz = ' loading="lazy"' if lazy else ""
    return (f'<a class="badge-link" href="{url}"{EXT}><img src="{BADGE_IMG}" alt="Get {name} from Microsoft" '
            f'width="150" height="46"{lz} decoding="async"></a>')


# ---------------------------------------------------------------- products

APPS = {
    "desclock": dict(
        name="DesClock", page="apps/DesClock.html", store=DC_STORE, kind="Clock, timer and stopwatch",
        icon="assets/desclock-icon-256.webp", icon_lg="assets/desclock-icon-512.webp",
        card="A clock, a timer and a stopwatch for your desktop. Pick a face or design your own, and place each one where you want it.",
            ),
    "visarypdf": dict(
        name="VisaryPDF", page="apps/VisaryPDF.html", store=VP_STORE, kind="PDF reader, editor and converter",
        icon="assets/visarypdf-icon.webp", icon_lg="assets/visarypdf-icon.webp",
        card="Edit text, fill and sign forms, redact, convert to Word or Excel, and make scanned pages searchable.",
        chips=["Microsoft Store", "Windows 10 &amp; 11", "x64 &middot; x86 &middot; ARM64"],
    ),
}

# Trial and uptime figures are the ones hostinwork.com advertises on its home page.
HOSTING = ["Web hosting", "WordPress hosting", "VPS", "Dedicated servers", "Domain names"]


def hosting_banner(h="h2"):
    items = "".join(f"<li>{x}</li>" for x in HOSTING)
    return f"""<div class="hosting">
  <div>
    <{h}>Need a website? Host it with hostinwork.</{h}>
    <p>Our hosting service has plans for a first site up to a dedicated server. 30-day free trial and a 99.9% uptime guarantee.</p>
    <div class="btn-row"><a class="btn btn-copper" href="{HW_PLANS}"{EXT}>Compare hosting plans</a><a class="text-link" href="{HW_URL}"{EXT}>Visit hostinwork.com</a></div>
  </div>
  <ul>{items}</ul>
</div>"""


def band(p, title, text, btn_href, btn_label):
    return f"""<section class="section band-wrap"><div class="wrap">
  <div class="band">
    <div><h2>{title}</h2><p>{text}</p></div>
    <a class="btn btn-copper" href="{p}{btn_href}">{btn_label}</a>
  </div>
</div></section>
"""


# ---------------------------------------------------------------- home

def product_tile(p, href, ext, art, kind, name, text, cta):
    target = EXT if ext else ""
    return f"""<a class="tile" href="{href}"{target}>
  <div class="tile-art {art[0]}" aria-hidden="true">{art[1]}</div>
  <div class="tile-body"><span class="kicker">{kind}</span><h3>{name}</h3><p>{text}</p><span class="tile-cta">{cta}</span></div>
</a>"""


def build_home():
    p = ""
    out = head("VISHVPlus | Windows apps and web hosting",
               "VISHVPlus makes DesClock and VisaryPDF for Windows and runs hostinwork.com, with web, WordPress and VPS hosting and domain names.", p, "")
    out += header("", p)
    dc, vp = APPS["desclock"], APPS["visarypdf"]
    icon = lambda a: f'<img src="{p}{a["icon_lg"]}" alt="" width="160" height="160" loading="lazy" decoding="async">'
    out += f"""<main id="main">
<section class="intro">
  <div class="wrap intro-inner">
    <h1>Windows apps and web hosting.</h1>
    <div class="intro-side">
      <p class="lead">We make DesClock, a clock and timer for your desktop, and VisaryPDF, a PDF editor. We also run hostinwork.com, where you can host a website or buy a domain.</p>
      <div class="btn-row"><a class="btn btn-ink" href="#apps">See the apps</a><a class="text-link" href="#hosting">See web hosting</a></div>
    </div>
  </div>
</section>

<section class="wrap" id="hosting" aria-label="Web hosting">
  {hosting_banner()}
</section>

<section class="section" id="apps">
  <div class="wrap">
    <div class="section-head split"><h2>Windows apps</h2><p>Sold on the Microsoft Store.</p></div>
    <div class="tiles">
      {product_tile(p, dc['page'], False, ("art-indigo", icon(dc)), "Desktop clock widget", "DesClock", dc['card'], "See DesClock")}
      {product_tile(p, vp['page'], False, ("art-violet", icon(vp)), "PDF reader, editor &amp; converter", "VisaryPDF", vp['card'], "See VisaryPDF")}
    </div>
  </div>
</section>

<section class="section" id="websites">
  <div class="wrap">
    <div class="section-head split"><h2>luvrluvr</h2><p>Our blog about relationships. <a class="inline-link" href="{LL_URL}"{EXT}>Read it at luvrluvr.com</a></p></div>
  </div>
</section>

<section class="section mission">
  <div class="wrap mission-inner">
    <h2>What to expect from our apps</h2>
    <div class="pillars">
      <div><h3>No account, ads or tracking</h3><p>You install the app and use it. We don't collect usage data.</p></div>
      <div><h3>Your files stay with you</h3><p>DesClock never sends anything out. VisaryPDF goes online only when you ask it to, such as to add a signature timestamp or download a language for text recognition.</p></div>
      <div><h3>Support by ticket</h3><p>Report a bug or ask a question on the support page, and follow the replies in your ticket.</p></div>
    </div>
  </div>
</section>
"""
    out += band(p, "Something not working?", "Tell us which app and what happened.", "support.html", "Get support")
    out += "</main>\n" + footer(p) + tail(p)
    (ROOT / "index.html").write_text(out)


# ---------------------------------------------------------------- app pages

def clock_svg():
    ticks = []
    for i in range(12):
        a = math.radians(i * 30)
        r1, r2 = 84, (70 if i % 3 == 0 else 76)
        ticks.append(f'<line class="tick" x1="{100 + r1 * math.sin(a):.1f}" y1="{100 - r1 * math.cos(a):.1f}" '
                     f'x2="{100 + r2 * math.sin(a):.1f}" y2="{100 - r2 * math.cos(a):.1f}"/>')
    return ('<svg class="clock-svg" viewBox="0 0 200 200" aria-hidden="true"><circle class="dial" cx="100" cy="100" r="94"/>'
            + "".join(ticks)
            + '<line class="hand hand-hour" data-clock="hour" x1="100" y1="100" x2="100" y2="58"/>'
              '<line class="hand hand-minute" data-clock="minute" x1="100" y1="100" x2="100" y2="34"/>'
              '<line class="hand hand-second" data-clock="second" x1="100" y1="112" x2="100" y2="28"/>'
              '<circle class="pivot" cx="100" cy="100" r="9"/></svg>')


WINDOW = """<figure style="margin:0">
  <div class="window" aria-hidden="true">
    <div class="window-bar"><b>Lease agreement.pdf</b><span>Invoice-0921.pdf</span><span>Scan 14.pdf</span></div>
    <div class="window-body">
      <div class="thumbs"><i></i><i></i><i></i></div>
      <div class="stage"><div class="page"><i></i><i></i><i></i><i class="short"></i><i></i><i class="hl"></i><i></i><i class="short"></i><i></i></div>
        <div class="rail"><i></i><i></i><i></i><i></i></div></div>
    </div>
  </div>
  <figcaption class="meta">Illustration of VisaryPDF with three documents open.</figcaption>
</figure>"""

APP_PAGES = {
    "desclock": dict(
        title="DesClock: clock, timer and stopwatch for Windows | VISHVPlus",
        desc="A clock, timer and stopwatch for your Windows desktop. Choose a face or design your own, place each one on any monitor, and time races with photos.",
        h1="A clock, timer and stopwatch for your desktop.",
        lead="Show one, two or all three on your Windows desktop. Pick a ready-made face or design your own, and set the size, place and colors of each one. They hide while you play or work in full screen.",
        meta=["Windows 10 (1809+) &amp; 11", "No account", "No ads", "No tracking"],
        visual=f'<div class="clock-card" aria-label="Live preview of the time">{clock_svg()}<div class="clock-time" data-clock="time">12:00</div><div class="clock-date" data-clock="date">Today</div><div class="clock-minis" aria-hidden="true"><div><span>Timer</span><b>25:00</b></div><div><span>Stopwatch</span><b>00:42.318</b></div></div></div>',
        features=[
            ("Three widgets", "Use the clock, timer and stopwatch separately, or group them in a row or column that moves together."),
            ("Analog faces", "Six hand shapes, six numeral styles, ticking or sweeping seconds, and a 24-hour dial."),
            ("Digital faces", "13 clock fonts are included, and you can use any font on your PC. There is also a flip clock and a face that writes the time in words."),
            ("Your own design", "Click a part of the face to change it. Undo and redo while you work, and share a face as a code or a file."),
            ("Colors", "Recolor the whole face with a theme, your Windows accent or colors from your wallpaper. Gradients and see-through backgrounds work too."),
            ("Extra information", "Show the date, weekday, week number, battery level, a second time zone or your own text."),
            ("Timer", "Save presets and see the time left as a bar or ring. A sound, a flash and a Windows notification tell you when time is up."),
            ("Stopwatch", "Times to the thousandth of a second, with laps and split times. Runs are saved and can be exported to a spreadsheet."),
            ("Shortcuts and schedules", "Start or stop from any app with a keyboard shortcut, or set a date and time for it to start by itself."),
            ("Race timing", "Stop the clock with a camera, a timing gate, a foot switch or a network signal. Each finisher gets a place and a time, and a photo if you use the camera."),
            ("Size and position", "Set each widget from 50% to 300%, drag it anywhere or snap it to an edge or corner, on any monitor."),
            ("Out of the way", "Widgets can fade when you point at them, let clicks pass through, and hide during full-screen apps, games and Focus sessions."),
        ],
        release=("What's new in 4.2.1", "A glass background that shows your wallpaper softly blurred, 13 clock fonts, and four new faces: flip cards, two-color digits, the time in words and a 24-hour dial. You can recolor a face in one click, change a part by clicking it, and undo your changes."),
        reqs=[("OS", "Windows 10 1809 or later, Windows 11"), ("Processor", "x64, x86, ARM64"), ("Race timing", "A webcam, timing gate, foot switch or network signal, if you want automatic timing")],
        note="",
    ),
    "visarypdf": dict(
        title="VisaryPDF: PDF editor and converter for Windows | VISHVPlus",
        desc="A fast, private PDF app for Windows. Read, edit, sign, redact, fill forms, convert to Word and Excel, and make scans searchable with on-device OCR.",
        h1="Read, edit and convert PDFs on Windows.",
        lead="Change text, fill and sign forms, remove sensitive content, and convert to Word, Excel or PowerPoint. Your files are processed on your PC and never uploaded.",
        meta=["Windows 10 &amp; 11", "Free trial", "Pay once", "No account", "No ads"],
        visual=WINDOW,
        features=[
            ("Reading", "Open files in tabs, view one page or two side by side, add bookmarks, and have a document read aloud. Each file reopens where you left off."),
            *([("Books and Markdown", "Read EPUB books in your own text size, font and spacing, and Markdown files as finished pages. Both can be exported as a PDF.")] if VISARYPDF_2_8 else []),
            ("Search", "See every result with the words around it, or search all the PDFs in a folder."),
            ("Editing and comments", "Correct text in place, and add text, notes, highlights, drawings, shapes, stamps and links."),
            ("Forms", "Fill in forms, add and edit fields, or turn a printed form into one you can fill in."),
            ("Signing", "Draw or type your signature, use a picture of it, or sign with a certificate."),
            ("Passwords and redaction", "Lock a file with an AES-256 password. Redaction takes the text and pictures out of the file instead of covering them."),
            ("Pages", "Move, rotate, crop, split, extract and insert pages. Add page numbers, headers, footers, watermarks and Bates numbers."),
            ("Convert", "Export to Word, Excel, PowerPoint, a web page, Markdown, text, images or PDF/A, and make PDFs from photos."),
            ("Text recognition", "Make scanned pages searchable on your PC. English is included, and you can add more than 100 other languages for free."),
            ("Many files at once", "Run text recognition, watermarks, redaction and other jobs on a whole set of PDFs."),
            ("Compare and check", "Compare the text of two PDFs word by word, and check a document for accessibility problems."),
            *([] if VISARYPDF_2_8 else [("Printing", "See each page as it will print, with your comments and form entries, before you print it.")]),
        ],
        release=(("What's new in 2.8", "A simpler window: one row at the top, the page below it, and the editing tools only when you press Edit. You can now read EPUB books and Markdown files. The start page shows what you were reading and how far you got.") if VISARYPDF_2_8 else
                 ("What's new in 2.7", "Clearer menus, word and character counts in document properties, and presenting from any page. Your name on comments starts blank, so your Windows name isn't shared by accident.")),
        reqs=[("OS", "Windows 10 1809 or later, Windows 11"), ("Processor", "x64, x86, ARM64"), ("Text recognition", "Built in on x64 and x86. On ARM64 it uses the languages installed in Windows"), ("Read aloud", "The voices built into Windows")],
        note="Comparing looks at text only, not images or formatting.",
    ),
}


def build_app(key):
    p = "../"
    a, d = APPS[key], APP_PAGES[key]
    other = "visarypdf" if key == "desclock" else "desclock"
    o = APPS[other]
    meta = "".join(f'<li>{m}</li>' for m in d["meta"])
    feats = "\n".join(f'<div class="feat"><h3>{t}</h3><p>{x}</p></div>' for t, x in d["features"])
    reqs = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in d["reqs"])
    note = f'<p class="note">{d["note"]}</p>' if d["note"] else ""
    out = head(d["title"], d["desc"], p, a["page"], f"og-{key}.png", f"{a['name']}: {d['h1']}") + header(key, p)
    out += f"""<main id="main" class="app-page app-{key}">
<section class="app-hero">
  <div class="wrap">
    <img class="app-hero-icon" src="{p}{a['icon_lg']}" alt="" width="128" height="128" fetchpriority="high">
    <p class="app-hero-name">{a['name']} <span>&middot; {a['kind']}</span></p>
    <h1>{d['h1']}</h1>
    <p class="lead">{d['lead']}</p>
    <div class="btn-row center">{badge(a['store'], a['name'], lazy=False)}<a class="text-link" href="#features">Features</a></div>
    <ul class="meta-line">{meta}</ul>
  </div>
  <div class="wrap"><div class="app-stage">{d['visual']}</div></div>
</section>

<section class="section section-alt" id="features">
  <div class="wrap">
    <div class="section-head"><h2>Features</h2></div>
    <div class="feat-grid">
{feats}
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap two-col">
    <div class="panel" id="whats-new"><h2>{d['release'][0]}</h2><p>{d['release'][1]}</p></div>
    <div class="panel"><h2>Requirements</h2><table class="spec">{reqs}</table>{note}</div>
  </div>
  <p class="wrap note fine">Sold on the Microsoft Store under its standard license terms and our <a class="inline-link" href="{p}terms.html">Terms of Service</a>. Read how {a['name']} handles data in the <a class="inline-link" href="{p}privacy-policy.html#{a['name']}">privacy policy</a>.</p>
</section>

<section class="section get">
  <div class="wrap get-inner">
    <img src="{p}{a['icon_lg']}" alt="" width="96" height="96" loading="lazy" decoding="async">
    <h2>Get {a['name']}</h2>
    {badge(a['store'], a['name'])}
    <p class="get-help">Questions? <a class="inline-link" href="{p}support.html">Open a support ticket</a>.</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>Also from VISHVPlus</h2></div>
    {hosting_banner("h3")}
    <a class="other-app" href="{p}{o['page']}"><img src="{p}{o['icon']}" alt="" width="72" height="72" loading="lazy" decoding="async"><span><b>{o['name']}</b><span>{o['card']}</span></span></a>
  </div>
</section>
</main>
"""
    out += footer(p) + tail(p)
    (ROOT / a["page"]).write_text(out)


# ---------------------------------------------------------------- legal pages

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", html.unescape(re.sub(r"<[^>]+>", "", text)).lower()).strip("-")


def with_toc(body):
    """Give every h2 an id (keeping existing ones) and return (body, toc html)."""
    items = []

    def fix(m):
        attrs, inner = m.group(1), m.group(2)
        idm = re.search(r'id="([^"]+)"', attrs)
        hid = idm.group(1) if idm else slug(inner)
        if not idm:
            attrs = f' id="{hid}"' + attrs
        label = re.sub(r"^\d+\.\s*", "", re.sub(r"<[^>]+>", "", inner)).replace("App-Specific Section: ", "")
        items.append(f'<li><a href="#{hid}">{label}</a></li>')
        return f"<h2{attrs}>{inner}</h2>"

    body = re.sub(r"<h2([^>]*)>(.*?)</h2>", fix, body, flags=re.S)
    return body, f'<nav class="toc" aria-label="On this page"><b>On this page</b><ol>{"".join(items)}</ol></nav>'


def clean_legal(body):
    body = body.replace('<p class="note">', '<p class="note">')
    body = re.sub(r'<hr[^>]*>', "<hr>", body)
    return body


def summary_cards(items):
    return '<div class="cards summary">' + "".join(
        f'<article class="card feature"><h3>{t}</h3><p>{x}</p></article>' for t, x in items) + "</div>"


def legal_page(file, key, title, h1, lead, updated, intro, body, summary, desc):
    p = ""
    body, toc = with_toc(clean_legal(body))
    out = head(title, desc, p, file) + header(key, p)
    out += f"""<main id="main">
<section class="page-head"><div class="wrap">
  <h1>{h1}</h1>
  <p>{lead}</p>
  <p class="updated">{updated}</p>
</div></section>
<div class="wrap doc">
  {toc}
  <article class="prose">
    {intro}
    <h2 id="short-version">The short version</h2>
    {summary}
    <p class="note">This summary is for convenience only. The full text below is what governs.</p>
    {body}
  </article>
</div>
</main>
"""
    out += footer(p) + tail(p)
    (ROOT / file).write_text(out)


def build_privacy():
    intro = (CONTENT / "privacy_intro.html").read_text()
    body = (CONTENT / "privacy_body.html").read_text()
    summary = summary_cards([
        ("No account needed", "No VISHVPlus account, sign-in, or personal info required to use any app."),
        ("Stored on your device", "Settings and preferences are stored locally on your device, not our servers."),
        ("Never sold", "We never sell personal information to anyone, under any circumstances."),
        ("Microsoft handles payment", "Microsoft handles all purchases. We never see your payment details."),
    ])
    legal_page("privacy-policy.html", "privacy", "Privacy Policy | VISHVPlus", "Privacy Policy",
               "What our apps do, and don't do, with your information.", META["privacy_updated"],
               intro, body, summary, "Privacy Policy for VISHVPlus apps on the Microsoft Store, including DesClock and VisaryPDF.")


def build_terms():
    body = (CONTENT / "terms_body.html").read_text()
    summary = summary_cards([
        ("Licensed via the Store", "Each app is licensed to you under the license on its Microsoft Store listing."),
        ("No warranty", "The apps are provided as is, with all faults. Keep backups and check results."),
        ("Limited liability", "Where the law allows, our liability is capped at what you paid for the app."),
        ("Your legal rights stay", "Consumer rights you have under local law are not affected."),
    ])
    legal_page("terms.html", "terms", "Terms of Service | VISHVPlus", "Terms of Service",
               "The rules for using VISHVPlus apps, this website and our support.", META["terms_updated"],
               "", body, summary, "Terms of Service for VISHVPlus apps on the Microsoft Store, including DesClock and VisaryPDF, and for this website and support.")


# ---------------------------------------------------------------- support

def build_support():
    p = ""
    form = (CONTENT / "support_form.html").read_text()
    script = (CONTENT / "support_script.html").read_text()
    faqs = META["faqs"] + [[
        "I need help with hostinwork.com or luvrluvr.com",
        f'Those websites are separate services. Please use the contact options on <a href="{HW_URL}"{EXT}>hostinwork.com</a> '
        f'or <a href="{LL_URL}"{EXT}>luvrluvr.com</a>.']]
    items = "\n".join(f"<details><summary>{q}</summary><p>{re.sub(r' style=\"[^\"]*\"', '', a)}</p></details>" for q, a in faqs)
    out = head("Support | VISHVPlus", "Report a bug, ask a question or request a feature for DesClock or VisaryPDF.", p, "support.html")
    out += header("support", p)
    out += f"""<main id="main">
<section class="page-head"><div class="wrap">
  <h1>Support</h1>
  <p>Fill this in and we'll open a ticket with your details, ready for you to send.</p>
</div></section>
<section class="section"><div class="wrap support-grid">
  <div class="form-card">
    {form}
  </div>
  <div class="faq">
    <h2>Common questions</h2>
{items}
  </div>
</div></section>
</main>
"""
    out += footer(p) + tail(p, script + "\n")
    (ROOT / "support.html").write_text(out)


# ---------------------------------------------------------------- 404, sitemap, robots

def build_404():
    # Served for any missing address at any depth, so links must be absolute.
    p = SITE_URL
    out = head("Page not found | VISHVPlus", "This page does not exist or has moved.", p, None) + header("", p)
    out += f"""<main id="main">
<section class="page-head"><div class="wrap">
  <h1>Page not found</h1>
  <p>The address may be mistyped, or the page may have moved.</p>
  <div class="btn-row"><a class="btn btn-ink" href="{p}">Go to the home page</a><a class="text-link" href="{p}support.html">Get support</a></div>
</div></section>
</main>
"""
    out += footer(p) + tail(p)
    (ROOT / "404.html").write_text(out)


def build_crawler_files():
    paths = ["", APPS["desclock"]["page"], APPS["visarypdf"]["page"], "support.html", "privacy-policy.html", "terms.html"]
    urls = "".join(f"  <url><loc>{SITE_URL}{x}</loc></url>\n" for x in paths)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n")


if __name__ == "__main__":
    VERSION = build_assets()
    build_home()
    build_app("desclock")
    build_app("visarypdf")
    build_privacy()
    build_terms()
    build_support()
    build_404()
    build_crawler_files()
    print("Built site, assets version", VERSION)
