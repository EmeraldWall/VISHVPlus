"""Builds the VISHVPlus website.

Run from the repository root:  python3 tools/build_site.py
Page text that must stay word-for-word (privacy policy, terms, support form)
lives in tools/content/. Everything else is defined below.
Minifying CSS/JS needs Node.js (npx esbuild); without it the unminified files are used.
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
SITE_URL = "https://emeraldwall.github.io/VISHVPlus/"

DC_STORE = "https://apps.microsoft.com/detail/9N9BN0W920H2?hl=en-us&gl=IN&ocid=pdpshare"
VP_STORE = "https://apps.microsoft.com/detail/9P708BJJZGDN"
HW_URL = "https://hostinwork.com/"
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

def head(title, desc, p, path, og="og-home.png", og_alt="VISHVPlus: focused software that puts you first"):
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
       ("websites", "index.html#websites", "Websites"), ("support", "support.html", "Support"),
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
      <h2>Our approach</h2>
      <p>We make focused software that respects your time, your attention and your data. Small tools, done properly.</p>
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
    <span>Made for Windows and the web.</span>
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
        name="DesClock", page="apps/DesClock.html", store=DC_STORE, kind="Desktop clock widget",
        icon="assets/desclock-icon-256.webp", icon_lg="assets/desclock-icon-512.webp",
        card="A digital or analog clock for your desktop in four styles, any size, styled exactly how you like. It never touches the network.",
        chips=["Microsoft Store", "Windows 10 &amp; 11", "Multi-monitor"],
    ),
    "visarypdf": dict(
        name="VisaryPDF", page="apps/VisaryPDF.html", store=VP_STORE, kind="PDF reader, editor &amp; converter",
        icon="assets/visarypdf-icon.webp", icon_lg="assets/visarypdf-icon.webp",
        card="Read, edit, sign, redact and convert PDFs, batch-process whole folders, and make scans searchable with on-device OCR.",
        chips=["Microsoft Store", "Windows 10 &amp; 11", "x64 &middot; x86 &middot; ARM64"],
    ),
}

SITES = [
    dict(name="hostinwork", url=HW_URL, domain="hostinwork.com", kind="Web hosting &amp; domains", mono="H", tone="",
         text="Affordable, fast and secure hosting for your website: shared, WordPress, VPS and dedicated plans, plus domains and installers for more than 40 web apps.",
         chips=["Web hosting", "Domains", "WordPress"]),
    dict(name="luvrluvr", url=LL_URL, domain="luvrluvr.com", kind="Online dating", mono="L", tone=" copper",
         text="A personalized online dating experience, designed to move offline once you are ready. The luvrluvr app is on its way.",
         chips=["Online dating", "App coming soon"]),
]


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
    out = head("VISHVPlus — Windows apps and online services",
               "VISHVPlus makes DesClock and VisaryPDF for Windows, and runs hostinwork.com for web hosting and luvrluvr.com for online dating.", p, "")
    out += header("", p)
    dc, vp = APPS["desclock"], APPS["visarypdf"]
    icon = lambda a: f'<img src="{p}{a["icon_lg"]}" alt="" width="160" height="160" loading="lazy" decoding="async">'
    out += f"""<main id="main">
<section class="intro">
  <div class="wrap intro-inner">
    <h1>Focused software that puts you first.</h1>
    <div class="intro-side">
      <p class="lead">VISHVPlus builds Windows apps and runs online services that are fast, dependable and simple to use.</p>
      <div class="btn-row"><a class="btn btn-ink" href="#apps">See our apps</a><a class="text-link" href="support.html">Get support</a></div>
    </div>
  </div>
</section>

<section class="wrap" aria-label="Featured">
  <a class="feature-banner" href="{vp['page']}">
    <div class="fb-text">
      <span class="kicker">New release</span>
      <h2>VisaryPDF 2.5</h2>
      <p>Batch processing, export to PowerPoint and web pages, form field detection, redaction and sanitizing, Bates numbering and a calmer reading-first layout.</p>
      <span class="tile-cta">Read about the release</span>
    </div>
    <div class="fb-art" aria-hidden="true"><img src="{p}{vp['icon_lg']}" alt="" width="200" height="200" fetchpriority="high"></div>
  </a>
</section>

<section class="section" id="apps">
  <div class="wrap">
    <div class="section-head split"><h2>Windows apps</h2><p>Paid apps on the Microsoft Store. No accounts, no ads, no telemetry.</p></div>
    <div class="tiles">
      {product_tile(p, dc['page'], False, ("art-indigo", icon(dc)), "Desktop clock widget", "DesClock", dc['card'], "Explore DesClock")}
      {product_tile(p, vp['page'], False, ("art-violet", icon(vp)), "PDF reader, editor &amp; converter", "VisaryPDF", vp['card'], "Explore VisaryPDF")}
    </div>
  </div>
</section>

<section class="section" id="websites">
  <div class="wrap">
    <div class="section-head split"><h2>Websites</h2><p>Online services run by VISHVPlus, open in any browser.</p></div>
    <div class="tiles">
      {product_tile(p, SITES[0]['url'], True, ("art-navy", '<span class="mono-big">H</span>'), SITES[0]['kind'], "hostinwork.com", SITES[0]['text'], "Visit hostinwork.com")}
      {product_tile(p, SITES[1]['url'], True, ("art-copper", '<span class="mono-big">L</span>'), SITES[1]['kind'], "luvrluvr.com", SITES[1]['text'], "Visit luvrluvr.com")}
    </div>
  </div>
</section>

<section class="section mission">
  <div class="wrap mission-inner">
    <p class="kicker">How we build</p>
    <p class="statement">Software should do one job well, stay out of your way, and never treat your data as the product.</p>
    <div class="pillars">
      <div><h3>Private by default</h3><p>Our Windows apps have no telemetry, no ads and no account to create. Your files stay on your PC.</p></div>
      <div><h3>Fast and light</h3><p>Quick to install, quick to start and easy on your computer, with nothing running that you didn't ask for.</p></div>
      <div><h3>Real support</h3><p>Open a ticket for any app and follow it to an answer. Each app also has its own privacy section.</p></div>
    </div>
  </div>
</section>
"""
    out += band(p, "Need help with an app?", "Open a support ticket in a minute. No email needed.", "support.html", "Get support")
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
        title="DesClock — Desktop clock widget for Windows | VISHVPlus",
        desc="A customizable digital or analog desktop clock widget for Windows: four analog faces, saved looks and multi-monitor snapping. No telemetry, no ads.",
        h1="A desktop clock that stays out of your way.",
        lead="DesClock sits quietly on your desktop: a digital or analog face in four styles, styled exactly how you like, at any size. It hides during full-screen games, never touches the network, and stays out of your taskbar.",
        meta=["Windows 10 (1809+) &amp; 11", "No network access", "No ads", "No AI"],
        visual=f'<div class="clock-card" aria-label="Live preview of the time">{clock_svg()}<div class="clock-time" data-clock="time">12:00</div><div class="clock-date" data-clock="date">Today</div></div>',
        features=[
            ("Digital or analog", "Switch faces any time. Analog comes in four styles: Classic, Minimal, Roman and Modern."),
            ("Any size", "From 50% to 300%, set in Settings or by holding Ctrl and scrolling over the clock."),
            ("Your time, your format", "12-hour or 24-hour time (with a matching 24-hour dial), seconds on or off, and any date format you like."),
            ("Type that fits", "Pick the font, size, weight and color for the time and date separately, with an optional outline around digital text."),
            ("Color every part", "Hour, minute and second hands, the numbers, the dial, and the face's fill color and opacity."),
            ("Shadow and opacity", "A drop shadow with its own strength, softness, distance and color, so the clock reads on any wallpaper."),
            ("Saved looks", "Keep your favorite styles and switch between them in one click."),
            ("Snap, on any monitor", "Drag it anywhere, or snap it to any of 9 positions on whichever monitor you choose."),
            ("Lock or click-through", "Pin it in place, or let clicks pass straight through to whatever is underneath."),
            ("Out of the way in games", "Hides itself during full-screen apps and games, then fades back in afterwards."),
            ("Respects your system", "Light, dark or match-Windows theme, with an accent-colored Settings window."),
            ("Always there", "Always-on-top and start-with-Windows toggles, and it remembers its position across shutdowns."),
        ],
        stats=[("4", "Analog clock faces"), ("300%", "Largest clock size"), ("9", "Snap positions, any monitor"), ("0", "Network requests")],
        release=("Latest update", "Four analog faces, a clock size option, seconds, saved looks, per-part analog colors, outline and shadow controls, monitor choice, lock and click-through, hiding during full-screen apps, and a position that survives restarts."),
        reqs=[("OS", "Windows 10 1809 or later, Windows 11"), ("Device", "PC"), ("Network", "None needed"), ("Language", "English (United States)")],
        note="",
    ),
    "visarypdf": dict(
        title="VisaryPDF — PDF editor and converter for Windows | VISHVPlus",
        desc="A fast, private PDF app for Windows. Read, edit, sign, redact, fill forms, convert to Word and Excel, and make scans searchable with on-device OCR.",
        h1="Every PDF task, one fast app.",
        lead="Read, edit, sign, protect, redact and convert PDFs in one lightweight Windows app. Turn scans into searchable text with on-device OCR, and process whole folders at once.",
        meta=["Windows 10 &amp; 11", "x64, x86 &amp; ARM64", "No account", "No ads", "No telemetry"],
        visual=WINDOW,
        features=[
            ("Read your way", "Tabs, four page layouts, Read mode, thumbnails, outline and your own bookmarks, plus read aloud with the voices in Windows."),
            ("Find anything", "Search with a results list and the words around each match, or search every PDF in a folder at once."),
            ("Edit and mark up", "Change text in place, add text boxes, stamps, drawings and shapes, highlight, underline and comment."),
            ("Forms", "Fill forms in place, create and edit fields, or turn a printed form into a fillable one automatically."),
            ("Sign", "Visual signatures drawn, typed or from an image, or standard digital signatures with a certificate."),
            ("Protect and redact", "Password-protect with AES-256, truly remove content with redaction, and strip hidden information."),
            ("Organize pages", "Reorder, crop, split, extract and insert pages; add watermarks, page numbers, headers, footers and Bates numbers."),
            ("Convert", "Word (as-is or structured), PowerPoint, Excel, web page, Markdown, PDF/A, text and images."),
            ("On-device OCR", "Make scanned PDFs searchable and copyable with the OCR engine built into Windows."),
            ("Batch processing", "Run OCR, watermarks, redaction and more on many PDFs at once. Originals are never changed."),
            ("Compare and check", "Compare two PDFs word by word, and check accessibility with one-click fixes."),
            ("Print and compress", "Sharp vector printing with comments and form values, and smaller copies with Compress."),
        ],
        stats=[("9", "Formats to convert to"), ("4", "Page layouts"), ("4", "Themes, incl. pure Black"), ("0", "Connections unless you opt in")],
        release=("Version 2.5", "Batch processing, export to PowerPoint and web pages, form field detection and editing, links and outline editing, an accessibility check, signature timestamps and long-term validation, redaction and sanitizing, Bates numbering, a calmer reading-first layout and sharper 4K rendering."),
        reqs=[("OS", "Windows 10 1809 or later, Windows 11"), ("Architecture", "x64, x86, ARM64"), ("OCR", "A Windows language with OCR (English on most PCs)"), ("Read aloud", "The voices built into Windows")],
        note="Good to know: VisaryPDF works offline. It only goes online if you choose to add a signature timestamp or long-term validation information when signing with a certificate. Compare checks text only, not images or formatting, and the accessibility check cannot add tags to untagged PDFs.",
    ),
}


def build_app(key):
    p = "../"
    a, d = APPS[key], APP_PAGES[key]
    other = "visarypdf" if key == "desclock" else "desclock"
    o = APPS[other]
    meta = "".join(f'<li>{m}</li>' for m in d["meta"])
    top, rest = d["features"][:3], d["features"][3:]
    highlights = "\n".join(
        f'<div class="hl-row"><span class="hl-num">{i + 1:02d}</span><div><h3>{t}</h3><p>{x}</p></div></div>'
        for i, (t, x) in enumerate(top))
    feats = "\n".join(f'<div class="feat"><h3>{t}</h3><p>{x}</p></div>' for t, x in rest)
    stats = "".join(f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in d["stats"])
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
    <div class="btn-row center">{badge(a['store'], a['name'], lazy=False)}<a class="text-link" href="#features">See all features</a></div>
    <ul class="meta-line">{meta}</ul>
  </div>
  <div class="wrap"><div class="app-stage">{d['visual']}</div></div>
</section>

<section class="section">
  <div class="wrap highlights">
    <div class="section-head"><p class="kicker">Highlights</p><h2>Why people pick {a['name']}</h2></div>
    <div>{highlights}</div>
  </div>
</section>

<section class="section section-alt" id="features">
  <div class="wrap">
    <div class="section-head split"><h2>Everything else it does</h2><p>The full feature list, without the fine print.</p></div>
    <div class="feat-grid">
{feats}
    </div>
    <div class="stats">{stats}</div>
  </div>
</section>

<section class="section">
  <div class="wrap two-col">
    <div class="panel"><p class="kicker">What's new</p><h2>{d['release'][0]}</h2><p>{d['release'][1]}</p></div>
    <div class="panel"><p class="kicker">Specs</p><h2>Requirements</h2><table class="spec">{reqs}</table>{note}</div>
  </div>
  <p class="wrap note fine">Sold on the Microsoft Store under its standard license terms and our <a class="inline-link" href="{p}terms.html">Terms of Service</a>. Read how {a['name']} handles data in the <a class="inline-link" href="{p}privacy-policy.html#{a['name']}">privacy policy</a>.</p>
</section>

<section class="section get">
  <div class="wrap get-inner">
    <img src="{p}{a['icon_lg']}" alt="" width="96" height="96" loading="lazy" decoding="async">
    <h2>Get {a['name']} for Windows</h2>
    <p>Available on the Microsoft Store.</p>
    {badge(a['store'], a['name'])}
    <p class="get-help">Questions? <a class="inline-link" href="{p}support.html">Open a support ticket</a>.</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head split"><h2>More from VISHVPlus</h2><p>Other apps and websites we make.</p></div>
    <div class="tiles tiles-3">
      {product_tile(p, p + o['page'], False, ("art-indigo" if other == "desclock" else "art-violet", f'<img src="{p}{o["icon_lg"]}" alt="" width="120" height="120" loading="lazy" decoding="async">'), o['kind'], o['name'], o['card'], "Explore " + o['name'])}
      {product_tile(p, SITES[0]['url'], True, ("art-navy", '<span class="mono-big">H</span>'), SITES[0]['kind'], "hostinwork.com", SITES[0]['text'], "Visit hostinwork.com")}
      {product_tile(p, SITES[1]['url'], True, ("art-copper", '<span class="mono-big">L</span>'), SITES[1]['kind'], "luvrluvr.com", SITES[1]['text'], "Visit luvrluvr.com")}
    </div>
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
        ("Microsoft handles payment", "Microsoft handles all purchases — we never see your payment details."),
    ])
    legal_page("privacy-policy.html", "privacy", "Privacy Policy — VISHVPlus", "Privacy Policy",
               "How VISHVPlus apps handle your information, in plain language.", META["privacy_updated"],
               intro, body, summary, "Privacy Policy for VISHVPlus apps on the Microsoft Store, including DesClock and VisaryPDF.")


def build_terms():
    body = (CONTENT / "terms_body.html").read_text()
    summary = summary_cards([
        ("Licensed via the Store", "Each app is licensed to you under the license on its Microsoft Store listing."),
        ("No warranty", "The apps are provided as is, with all faults. Keep backups and check results."),
        ("Limited liability", "Where the law allows, our liability is capped at what you paid for the app."),
        ("Your legal rights stay", "Consumer rights you have under local law are not affected."),
    ])
    legal_page("terms.html", "terms", "Terms of Service — VISHVPlus", "Terms of Service",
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
    out = head("Support — VISHVPlus", "Get support for VISHVPlus apps. Open a support ticket in a minute, no email needed.", p, "support.html")
    out += header("support", p)
    out += f"""<main id="main">
<section class="page-head"><div class="wrap">
  <h1>How can we help?</h1>
  <p>Fill in the details below. When you submit, we'll open a pre-filled support ticket for you to send — no email required.</p>
</div></section>
<section class="section"><div class="wrap support-grid">
  <div class="form-card">
    {form}
  </div>
  <div class="faq">
    <h2>Frequently asked</h2>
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
    out = head("Page not found — VISHVPlus", "This page does not exist or has moved.", p, None) + header("", p)
    out += f"""<main id="main">
<section class="page-head"><div class="wrap">
  <p class="kicker">Error 404</p>
  <h1>We can't find that page.</h1>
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
