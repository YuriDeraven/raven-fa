#!/usr/bin/env python3
"""Static site generator for Raven Football Academy.

Run from the project root:   python3 tools/build.py
Reads  tools/data.json  (edit tools/data.js, then run  node tools/export.js )
Writes every page into the project root (index.html, academy.html, ... players/*.html, news/*.html).
No dependencies beyond the Python standard library.
"""
import json, math, os, html, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "tools", "data.json"), encoding="utf-8"))
DIRS = json.load(open(os.path.join(ROOT, "tools", "photodirs.json")))
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")   # e.g. https://ravenfa.vercel.app (optional, adds canonical + absolute OG image)
A = D["academy"]
e = lambda s: html.escape(str(s), quote=True)

# ------------------------------------------------------------------ helpers
def photo(pid, thumb=False, base=""):
    return f"{base}assets/{DIRS[pid]}/{pid}{'-t' if thumb else ''}.jpg"

def arrow(cls=""):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" class="{cls}"><path d="M7 17L17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def arrow_r():
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def btn(label, href, cls="", knob=True, extra=""):
    k = f'<span class="btn__knob">{arrow()}</span>' if knob else ""
    return f'<a class="btn {cls}" href="{href}" {extra}><span>{label}</span>{k}</a>'

PAGES = [("index", "Home"), ("academy", "Academy"), ("programs", "Programs"), ("squad", "Squad"), ("news", "News"), ("gallery", "Gallery"), ("contact", "Contact")]
def href(name, base=""):
    return f"{base}{name}.html" if name != "index" else f"{base}index.html"

ICONS = {
    "Instagram": '<path d="M7 3h10a4 4 0 014 4v10a4 4 0 01-4 4H7a4 4 0 01-4-4V7a4 4 0 014-4zm5 4.5A4.5 4.5 0 1016.5 12 4.5 4.5 0 0012 7.5zm0 2A2.5 2.5 0 1114.5 12 2.5 2.5 0 0112 9.5zM17.2 6.3a1.1 1.1 0 100 2.2 1.1 1.1 0 000-2.2z" fill="currentColor"/>',
    "Facebook": '<path d="M13.5 21v-8h2.7l.5-3.2h-3.2V7.9c0-.9.4-1.7 1.8-1.7h1.5V3.4S15.1 3 13.9 3C11.3 3 9.6 4.6 9.6 7.5v2.3H7v3.2h2.6v8z" fill="currentColor"/>',
    "X": '<path d="M17.8 3h3.1l-6.7 7.7L22 21h-6.2l-4.8-6.3L5.4 21H2.3l7.2-8.2L2 3h6.3l4.4 5.8zm-1.1 16.2h1.7L7.4 4.7H5.6z" fill="currentColor"/>',
    "YouTube": '<path d="M21.6 7.2a2.5 2.5 0 00-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 002.4 7.2C2 8.8 2 12 2 12s0 3.2.4 4.8a2.5 2.5 0 001.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 001.8-1.8c.4-1.6.4-4.8.4-4.8s0-3.2-.4-4.8zM10 15V9l5.2 3z" fill="currentColor"/>',
}
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 00-8.6 15l-1.3 4.8 4.9-1.3A10 10 0 1012 2zm5.2 14c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .5l-.3.5-.4.5c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.1 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.8-1c.2-.3.4-.2.6-.1l2 1c.3.1.5.2.5.3.1.2.1.8-.1 1.3z"/></svg>'

def initials_pos(p):
    return " / ".join(p["positions"])

# --- seo / shell ---------------------------------------------------------------
def head(title, desc, base="", og=None, extra=""):
    full = f"{title} | {A['name']}" if title != A["name"] else A["name"]
    ogimg = (SITE_URL + "/" if SITE_URL else base) + (og or "assets/img/og.jpg")
    canon = ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#12041b">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(A['name'])}">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(ogimg)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{base}assets/img/favicon.png">
<link rel="apple-touch-icon" href="{base}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Manrope:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="{base}css/site.css">
<script>document.documentElement.classList.add("js");try{{if(Date.now()<new Date(2027,0,9).getTime())document.documentElement.classList.add("has-notice")}}catch(e){{}}try{{var t=localStorage.getItem("rfa-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="notice" id="notice" role="region" aria-label="Holiday break announcement"><a href="{href('index', base)}#break"><span class="notice__tag">Holiday break</span><span class="notice__t"><b>Training pauses 20 December</b> · We resume <b>Saturday 9 January</b></span><span class="notice__go">Details →</span></a></div>
'''

def nav(active, base=""):
    links = "".join(f'<a href="{href(n, base)}"{" aria-current=page" if n == active else ""}>{l}</a>' for n, l in PAGES)
    menu = "".join(f'<a href="{href(n, base)}"{" aria-current=page" if n == active else ""}>{l}</a>' for n, l in PAGES)
    return f'''<header class="nav" id="nav">
  <div class="nav__pill">
    <a class="brand" href="{href('index', base)}" aria-label="{e(A['name'])}, home">
      <img src="{base}assets/logos/logo-gold.png" alt="" width="30" height="48">
      <span class="brand__t">Raven<small>Football Academy</small></span>
    </a>
    <nav class="nav__links" aria-label="Primary">{links}</nav>
    <div class="nav__right">
      <button class="theme-toggle" id="themeToggle" type="button" aria-label="Switch between dark and light mode" title="Dark / light mode"><svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.9 1.9M16.8 16.8l1.9 1.9M18.7 5.3l-1.9 1.9M7.2 16.8l-1.9 1.9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 119.5 4a7 7 0 0010.5 10.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg></button>
      {btn("Book a trial", href("trials", base), "btn--sm nav__cta")}
      <button class="nav__toggle" id="navToggle" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="menu" id="menu">{menu}{btn("Book a trial", href("trials", base), "")}</div>
'''

def footer(base=""):
    soc = "".join(f'<a href="{e(s["url"])}" target="_blank" rel="noopener" aria-label="{e(s["name"])}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS.get(s["name"], "")}</svg></a>' for s in A["social"])
    phones = "".join(f'<p><a href="tel:{p["tel"]}">{e(p["label"])}</a></p>' for p in A["phones"])
    mail = f'<p><a href="mailto:{e(A["email"])}">{e(A["email"])}</a></p>' if A.get("email") else ""
    cols = "".join(f'<li><a href="{href(n, base)}">{l}</a></li>' for n, l in PAGES[1:])
    return f'''<footer class="foot">
  <div class="foot__big" aria-hidden="true">RAVEN</div>
  <div class="wrap foot__grid">
    <div class="foot__brand">
      <img src="{base}assets/logos/logo-gold.png" alt="{e(A['name'])} crest" width="74" height="117" loading="lazy">
      <p>{e(A['tagline'])}. Training Saturdays and Sundays at {e(A['ground'])}, {e(A['city'])}.</p>
      <ul class="social">{''.join(f"<li>{x}</li>" for x in []) }</ul>
      <div class="social">{soc}</div>
    </div>
    <nav aria-label="Footer"><h4>Explore</h4><ul>{cols}<li><a href="{href('trials', base)}">Book a trial</a></li></ul></nav>
    <nav aria-label="Programs"><h4>Programs</h4><ul>{''.join(f'<li><a href="{href("programs", base)}#{p["id"]}">{e(p["tier"])}: {e(p["name"])}</a></li>' for p in D["programs"])}</ul></nav>
    <div class="foot__c"><h4>Visit &amp; call</h4>
      <p>{e(A['ground'])}<br>{e(A['city'])}, Nigeria</p>{phones}{mail}
      <p><a href="https://wa.me/{A['whatsapp']}" target="_blank" rel="noopener">WhatsApp us</a></p>
    </div>
  </div>
  <div class="wrap foot__bar"><span>© {2026} {e(A['legal'])} · {e(A['rc'])}</span><a href="#top">Back to top ↑</a></div>
</footer>
<a class="wa-float" href="https://wa.me/{A['whatsapp']}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{WA_ICON}</a>
'''

def lightbox():
    return '''<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Photo viewer">
  <span class="lb__c" id="lbCount"></span>
  <figure><img id="lbImg" alt=""><figcaption id="lbCap"></figcaption></figure>
  <button class="lb__b lb__x" id="lbClose" type="button" aria-label="Close"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg></button>
  <button class="lb__b lb__p" id="lbPrev" type="button" aria-label="Previous photo"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
  <button class="lb__b lb__n" id="lbNext" type="button" aria-label="Next photo"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
</div>
'''

def tail(base=""):
    cfg = json.dumps({"whatsapp": A["whatsapp"], "brackets": D["brackets"]})
    return f'''{lightbox()}<script>window.RFA_CFG={cfg};</script>
<script src="{base}js/site.js" defer></script>
</body>
</html>
'''

def page(name, title, desc, body, base="", og=None, extra=""):
    out = head(title, desc, base, og, extra) + nav(name if name in dict(PAGES) else "", base) + '<main id="main">\n' + body + '\n</main>\n' + footer(base) + tail(base)
    return out

def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)

def phead(title, crumb, lede="", bg=None, base=""):
    bgi = f'<img class="phead__bg" src="{bg}" alt="" loading="eager" decoding="async">' if bg else ""
    return f'''<section class="phead">{bgi}<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{href('index', base)}">Home</a><span>/</span>{crumb}</nav>
  <h1>{title}</h1>{f'<p class="lede">{lede}</p>' if lede else ''}
</div></section>'''

def chip(t):
    return f'<span class="chip">{t}</span>'

# --- components ---------------------------------------------------------------
def result_of(m):
    rv = m.get("ravenAway", False)
    r, o = (m["as"], m["hs"]) if rv else (m["hs"], m["as"])
    return "W" if r > o else "L" if r < o else "D"

def scoreline(m):
    r = result_of(m)
    word = {"W": "Full time · Win", "L": "Full time · Loss", "D": "Full time · Draw"}[r]
    return f'''<div class="score" data-r="{r}"><span class="t">{e(m['home'])}</span><span class="res">{m['hs']} – {m['as']}</span><span class="t">{e(m['away'])}</span><span class="ft"><i></i>{word}</span></div>'''

def ncard(a, base="", feature=False):
    thumb = photo(a["photo"], True, base)
    full = photo(a["photo"], False, base) if feature else thumb
    n = len(a.get("gallery", []))
    cnt = f'<span class="count"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="11" r="2" fill="currentColor"/><path d="M4 18l5-4 4 3 3-2 4 3" fill="none" stroke="currentColor" stroke-width="2"/></svg>{n} photos</span>' if n > 1 else ""
    sc = scoreline(a["match"]) if a.get("match") else ""
    url = f'{base}news/{a["id"]}.html'
    return f'''<a class="ncard{' ncard--feature' if feature else ''}" href="{url}" data-cat="{e(a['category'])}">
  <div class="ncard__img"><span class="tagc" data-c="{e(a['category'])}">{e(a['category'])}</span><img src="{full}" alt="{e(a['alt'])}" loading="lazy" decoding="async">{cnt}</div>
  <div class="ncard__body"><h3>{e(a['title'])}</h3><p>{e(a['excerpt'])}</p>{sc}<span class="more">Read more {arrow_r()}</span></div>
</a>'''

def pcard(p, base="", pre="players/"):
    stats = "".join(f'<div><b>{e(v)}</b><span>{e(k)}</span></div>' for k, v in p["front"])
    return f'''<a class="pcard reveal" href="{base}{pre}{p['id']}.html" data-pos="{p['pos']}" data-hue="{p['hue']}" aria-label="{e(p['name'])}, view profile">
  <span class="pcard__num" aria-hidden="true">{p['number']}</span>
  <span class="pcard__tag">{p['pos']}</span>
  <img class="pcard__img" src="{base}assets/players/{p['photo']}.webp" alt="Portrait of {e(p['name'])}" loading="lazy" decoding="async">
  <div class="pcard__info"><h3>{e(p['name'])}</h3><p>Age {p['age']} · {e(initials_pos(p))}</p><div class="pcard__stats">{stats}</div></div>
</a>'''

def radar(attrs, size=360):
    keys = list(attrs.keys()); n = len(keys); c = size / 2; R = size * .33
    def pt(i, r):
        ang = -math.pi / 2 + i * 2 * math.pi / n
        return c + r * math.cos(ang), c + r * math.sin(ang)
    grid = "".join('<polygon class="grid" points="' + " ".join("%.1f,%.1f" % pt(i, R * k / 4) for i in range(n)) + '"/>' for k in (1, 2, 3, 4))
    axes = "".join('<line class="axis" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % ((c, c) + pt(i, R)) for i in range(n))
    poly = " ".join("%.1f,%.1f" % pt(i, R * attrs[k] / 100) for i, k in enumerate(keys))
    dots = "".join('<g class="pt"><circle class="hit" cx="%.1f" cy="%.1f" r="16"/><circle class="dot" cx="%.1f" cy="%.1f" r="4"/><text class="val" x="%.1f" y="%.1f" text-anchor="middle">%d</text><title>%s %d</title></g>' % (pt(i, R * attrs[k] / 100) + pt(i, R * attrs[k] / 100) + (pt(i, R * attrs[k] / 100)[0], pt(i, R * attrs[k] / 100)[1] - 12, attrs[k], e(k), attrs[k])) for i, k in enumerate(keys))
    labels = ""
    for i, k in enumerate(keys):
        x, y = pt(i, R + 26)
        anc = "middle" if abs(x - c) < 8 else ("start" if x > c else "end")
        labels += '<text x="%.1f" y="%.1f" text-anchor="%s" dominant-baseline="middle">%s</text>' % (x, y, anc, e(k[:3].upper()))
    return f'<svg class="radar" viewBox="0 0 {size} {size}" role="img" aria-label="Attribute radar chart">{grid}{axes}<polygon class="poly" points="{poly}"/>{dots}{labels}</svg>'

def sidebar(base=""):
    sched = "".join(f'<li>{e(s["group"])}<span>{e(s["time"])}</span></li>' for s in D["schedule"])
    br = "".join(f"<li>{e(b)}</li>" for b in D["brackets"])
    ph = "".join(f'<a href="tel:{p["tel"]}">{e(p["label"])}</a><br>' for p in A["phones"])
    return f'''<aside class="side" aria-label="Academy information">
  <div class="side__card"><h3>Academy info</h3>
  <dl class="info">
    <div class="info__row"><dt>Training ground</dt><dd>{e(A['ground'])}<br>{e(A['city'])}, Nigeria<br><a href="{base}contact.html" style="color:var(--gold-text,var(--gold));font-weight:700">Directions →</a></dd></div>
    <div class="info__row"><dt>Training days &amp; hours</dt><dd><div class="sched__days"><span>Saturday &amp; Sunday</span><span>2 days a week</span></div><ul class="sched">{sched}</ul></dd></div>
    <div class="info__row"><dt>Age brackets</dt><dd><ul class="pills">{br}</ul></dd></div>
    <div class="info__row"><dt>Contact</dt><dd>{ph}<a href="https://wa.me/{A['whatsapp']}" target="_blank" rel="noopener" style="color:var(--gold-text,var(--gold));font-weight:700">WhatsApp us →</a></dd></div>
  </dl></div>
  <div class="side__card side__card--book"><span class="chip">Next trial</span><strong data-next-trial>Sat &amp; Sun</strong><p>Ages U-5s – 8s to U-16. Register now and arrive 15 minutes early.</p>{btn("Book a trial", base + "trials.html", "btn--dark btn--block")}</div>
</aside>'''

def cta(base=""):
    return f'''<section class="section section--dark" style="padding-top:0"><div class="wrap"><div class="cta reveal">
  <div><h2>Ready to <br>try out?</h2><p>Trials run every Saturday and Sunday at Apo Resettlement, Abuja. Register in two minutes, then arrive 15 minutes early with boots, shin guards and water.</p>{btn("Book a trial", base + "trials.html", "btn--dark")}</div>
  <div class="cta__side"><div class="cta__next"><small>Next session</small><strong data-next-trial>Sat &amp; Sun</strong><span>U-16 at 2 PM · U-10 to U-14 at 4 PM · U-5s – 8s at 5 PM</span></div>{btn("WhatsApp us", "https://wa.me/" + A["whatsapp"], "btn--wa btn--sm", True, 'target="_blank" rel="noopener"')}</div>
</div></div></section>'''

def sec_head(chip_t, h2, lede="", extra=""):
    return f'<div class="sec-head reveal"><div>{chip(chip_t)}<h2 class="h2">{h2}</h2></div>{f"<p class=lede>{lede}</p>" if lede else ""}{extra}</div>'

# ------------------------------------------------------------------ data tweaks
for a in D["activities"]:
    if a["id"] == "a2":
        a["title"] = "Open trials every weekend"
        a["excerpt"] = "Boys and girls from U-5s – 8s up to U-16 are welcome. Arrive 15 minutes early with boots, shin guards and a bottle of water."
ACTS = D["activities"]
BY_ID = {a["id"]: a for a in ACTS}
PLAYERS = D["players"]
STATS = [  # only facts we can stand behind; edit freely
    {"value": 2019, "suffix": "", "label": "Founded in Abuja"},
    {"value": 4, "suffix": "", "label": "Age brackets, U-5s to U-16"},
    {"value": 2, "suffix": "", "label": "Training days a week"},
    {"value": len(PLAYERS), "suffix": "", "label": "Player profiles online"},
]

# ================================================================== HOME
def build_home():
    latest = ACTS[0]
    hero = f'''<section class="hero" id="top">
  <div class="hero__stage" aria-hidden="true">
    <img class="hero__bg" src="assets/img/hero-bg.webp" alt="" fetchpriority="high" decoding="async">
    <div class="hero__word">{"".join(f'<span class="ltr" style="--i:{i}">{c}</span>' for i, c in enumerate("RAVEN"))}</div>
    <img class="hero__people" src="assets/img/hero-people.webp" alt="" decoding="async">
  </div>
  <div class="hero__top"></div><div class="hero__fade"></div><div class="hero__grain"></div>
  <div class="hero__ui"><div class="wrap">
    <h1 class="sr" style="position:absolute;left:-9999px">Raven Football Academy: youth elite football development in Abuja</h1>
    <div class="hero__row">
      <div class="hero__copy">
        <p class="hero__kicker rise"><i></i>Est. {A['est']} · Apo Resettlement, Abuja</p>
        <p class="hero__lead rise">Youth elite football development for players from <b>U-5s to U-16</b>. Real coaching, real matches and a clear pathway to the next level.</p>
        <div class="hero__cta rise">{btn("Book a trial", "trials.html")}{btn("Explore programs", "programs.html", "btn--ghost")}</div>
      </div>
      <a class="hero__card rise" href="news/{latest['id']}.html">
        <img src="{photo(latest['photo'], True)}" alt="" loading="eager">
        <div><small>Latest from the pitch</small><strong>{e(latest['title'])}</strong><span>Read the match report →</span></div>
      </a>
    </div>
  </div></div>
  <span class="hero__scroll" aria-hidden="true"></span>
</section>'''
    ticker_words = ["Technique", "Tactics", "Fitness", "Mindset", "Match play", "Leadership", "Teamwork", "Discipline"]
    tk = "".join(f"<span>{w}</span>" for w in ticker_words * 2)
    ticker = f'<div class="ticker" aria-hidden="true"><div class="ticker__track">{tk}</div></div>'


    brk = f'''<section class="holiday" id="break"><div class="wrap"><div class="holiday__box reveal">
  <div class="holiday__l"><span class="chip">Season break</span><h2>We're on <em>holiday</em>.</h2><p>Raven Football Academy closes for the year on <b>20 December</b>. Training starts again on <b>Saturday 9 January</b>. Rest up, stay active and come back ready.</p></div>
  <div class="holiday__dates"><div><small>Last day</small><strong>20 Dec</strong></div><i aria-hidden="true">→</i><div class="go"><small>Back on the pitch</small><strong>9 Jan</strong></div></div>
  <div class="holiday__r">{btn("Book your January trial", "trials.html")}{btn("WhatsApp us", "https://wa.me/" + A["whatsapp"], "btn--wa btn--sm", True, 'target="_blank" rel="noopener"')}</div>
</div></div></section>'''
    intro = f'''<section class="section section--light"><div class="wrap">
  <div class="sec-head reveal"><div>{chip("The academy")}<h2 class="h2">Where raw talent becomes disciplined, <em>confident</em> footballers.</h2></div>
  <div><p class="lede">Structured sessions, honest feedback and a culture where effort is the standard, from the first drill to the final whistle.</p><div class="mt-s">{btn("See our pathways", "programs.html", "btn--dark")}</div></div></div>
  <div class="bento">
    <a class="tile tile--photo b-1 reveal" href="academy.html"><img src="{photo('n-blue-2')}" alt="Raven players and a coach in navy kit on the training pitch" loading="lazy"><span class="knob">{arrow()}</span><div class="tile__cap"><small>Squads U-5s to U-16</small>Built for pressure, trained with care.</div></a>
    <div class="tile tile--stat tile--gold b-2 reveal" style="--d:80ms"><span class="tag">Since</span><div class="num" data-count="{A['est']}">{A['est']}</div><div class="lbl">Developing young footballers in Abuja</div></div>
    <div class="tile tile--stat tile--dark b-3 reveal" style="--d:160ms"><span class="tag">Pathway</span><div style="display:flex;align-items:flex-end;justify-content:space-between;gap:10px"><div class="num" data-count="4">4</div><div class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i></div></div><div class="lbl">Age brackets, one clear pathway</div></div>
    <a class="tile tile--photo b-4 reveal" href="news/a3.html" style="--d:120ms"><img src="{photo('n-little-play')}" alt="Young children playing a small-sided game" loading="lazy"><span class="knob">{arrow()}</span><div class="tile__cap"><small>Saturdays &amp; Sundays</small>Football through play for our youngest Ravens.</div></a>
  </div></div></section>'''

    steps = ""
    cls = ["", "", "", "step--gold"]
    for i, p in enumerate(D["programs"]):
        li = "".join(f"<li>{e(f)}</li>" for f in p["focus"][:2])
        steps += f'''<a class="step {cls[i]} reveal" style="--d:{i*90}ms" href="programs.html#{p['id']}"><span class="st">Stage 0{i+1}</span><div class="big">{e(p['tier'])}</div><h3>{e(p['name'])}</h3><p>{e(p['blurb'])}</p><ul>{li}</ul><span class="go"><span>Explore stage</span><span class="knob" style="position:static;width:32px;height:32px">{arrow()}</span></span></a>'''
    path = f'''<section class="section section--plum"><div class="wrap">
  <div class="sec-head sec-head--center reveal">{chip("The pathway")}<h2 class="h2">A pathway that <em>climbs</em> with you.</h2><p class="lede">Four stages, one coaching philosophy. Every player knows what comes next.</p></div>
  <div class="path">{steps}</div></div></section>'''

    pill = "".join(f'<div class="pillar reveal" style="--d:{i*80}ms"><b>0{i+1}</b><strong>{e(t)}</strong><p>{e(x)}</p></div>' for i, (t, x) in enumerate(D["method"]))
    pillars = f'''<section class="section section--dark" style="padding-top:0"><div class="wrap"><div class="pillars reveal">
  <img src="{photo('p-wide')}" alt="" loading="lazy">
  <div>{chip("The Raven method")}<h2 class="mt-s">Four pillars.<em>One standard.</em></h2></div>
  <div class="pillars__grid">{pill}</div></div></div></section>'''

    squad = f'''<section class="section section--light"><div class="wrap">
  {sec_head("The squad", "Meet the <em>Ravens</em>", "The first batch of player profiles. Tap a card for the full profile.", btn("View full squad", "squad.html", "btn--dark"))}
  <div class="squad">{"".join(pcard(p) for p in PLAYERS[:4])}</div></div></section>'''

    news = f'''<section class="section section--plum"><div class="wrap">
  {sec_head("News &amp; activities", "On the pitch <em>this season</em>", "Matchdays, training sessions and community days from around the academy.", btn("All news", "news.html", "btn--ghost"))}
  <div class="news">{"".join(ncard(a) for a in [ACTS[0], ACTS[3], ACTS[4]] )}</div></div></section>'''

    stat_row = "".join(f'<div class="tile tile--stat tile--plum reveal" style="--d:{i*70}ms;min-height:170px"><div class="num" data-count="{s["value"]}" data-suffix="{s["suffix"]}">{s["value"]}{s["suffix"]}</div><div class="lbl">{e(s["label"])}</div></div>' for i, s in enumerate(STATS))
    loc = f'''<section class="section section--dark" style="padding-top:0"><div class="wrap">
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:60px" class="statrow">{stat_row}</div></div></section>'''
    body = hero + brk + ticker + intro + path + pillars + squad + news + loc + cta()
    jsonld = {"@context": "https://schema.org", "@type": "SportsOrganization", "name": A["name"], "sport": "Football", "foundingDate": str(A["est"]),
              "address": {"@type": "PostalAddress", "streetAddress": A["ground"], "addressLocality": A["city"], "addressCountry": "NG"},
              "telephone": A["phones"][0]["tel"]}
    extra = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>\n<link rel="preload" as="image" href="assets/img/hero-bg.webp">\n'
    write("index.html", page("index", A["name"], "Raven Football Academy: youth elite football development in Apo Resettlement, Abuja. Trials open every Saturday and Sunday for U-5s – 8s, U-10, U-13 and U-16.", body, extra=extra))

# ================================================================== ACADEMY
def build_academy():
    f1 = f'''<section class="section section--light"><div class="wrap"><div class="feat">
  <div class="feat__media reveal"><img src="{photo('n-squad-coach')}" alt="Raven squad with their coach" loading="eager"><div class="feat__badge"><small>Since {A['est']}</small>{e(A['legal'])}</div></div>
  <div class="feat__copy reveal">{chip("Who we are")}<h2 class="h2">A home for young footballers in <em>Abuja</em>.</h2>
  <p class="lede">{e(A['name'])} develops players from U-5s to U-16 at {e(A['ground'])}. Sessions run every Saturday and Sunday, and our teams play regular fixtures against local academies such as Elite Boys and Triumphant.</p>
  <ul class="ticks"><li>Age-specific coaching in four brackets</li><li>Weekly training and regular matchdays</li><li>A code of conduct built on respect, discipline and sportsmanship</li></ul>
  {btn("Book a trial", "trials.html", "btn--dark")}</div></div></div></section>'''
    pill = "".join(f'<div class="pillar reveal" style="--d:{i*80}ms"><b>0{i+1}</b><strong>{e(t)}</strong><p>{e(x)}</p></div>' for i, (t, x) in enumerate(D["method"]))
    meth = f'''<section class="section section--dark"><div class="wrap"><div class="pillars reveal"><img src="{photo('n-band-drill')}" alt="" loading="lazy"><div>{chip("How we coach")}<h2 class="mt-s">Learn it. Test it.<em>Play it. Review it.</em></h2></div><div class="pillars__grid">{pill}</div></div></div></section>'''
    f2 = f'''<section class="section section--plum"><div class="wrap"><div class="feat feat--rev">
  <div class="feat__media reveal"><img src="{photo('p-wide')}" alt="The Raven training pitch with goal and players" loading="lazy"><div class="feat__badge"><small>Home ground</small>Apo Resettlement, Abuja</div></div>
  <div class="feat__copy reveal">{chip("Facilities")}<h2 class="h2">The pitch at <em>Apo</em>.</h2>
  <p class="lede">A fenced grass pitch at {e(A['ground'])}, with full-size goals and room for small-sided games across age groups.</p>
  <ul class="ticks"><li>Warm-ups and age-appropriate conditioning every session</li><li>Small-sided games for the U-5s – 8s</li><li>Full-size matches for older brackets</li></ul>
  {btn("Get directions", "contact.html", "")}</div></div></div></section>'''
    cond = "".join(f'<div class="cond reveal" style="--d:{i*70}ms"><b>0{i+1}</b><h3>{e(c["title"])}</h3><p>{e(c["text"])}</p></div>' for i, c in enumerate(D["conduct"]))
    conduct = f'''<section class="section section--dark"><div class="wrap">{sec_head("Code of conduct", "How every <em>Raven</em> plays", "The standards every player and parent agrees to when they register.")}<div class="conduct">{cond}</div></div></section>'''
    kit = "".join(f'<figure class="reveal" style="--d:{i*80}ms"><img src="{photo(k["photo"].split("/")[-1].replace(".jpg", ""))}" alt="{e(k["alt"])}" loading="lazy"><figcaption>{e(k["label"])}</figcaption></figure>' for i, k in enumerate(D["kit"]))
    kits = f'''<section class="section section--light"><div class="wrap">{sec_head("The kit", "Wear the <em>crest</em>", "Every player wears the official Raven jersey on matchdays and in training. Boots and shin guards complete the kit. Concept renders shown.")}<div class="kit">{kit}</div></div></section>'''
    body = phead("The <em>academy</em>", "<span>Academy</span>", "Youth elite football development in Apo Resettlement, Abuja.", photo("n-squad-grid")) + f1 + meth + f2 + conduct + kits + cta()
    write("academy.html", page("academy", "Academy", "About Raven Football Academy: our ground in Apo Resettlement, coaching method, code of conduct and kit.", body))

# ================================================================== PROGRAMS
def build_programs():
    steps = ""
    for i, p in enumerate(D["programs"]):
        li = "".join(f"<li>{e(f)}</li>" for f in p["focus"])
        steps += f'''<article class="step {'step--gold' if i == 3 else ''} reveal" id="{p['id']}" style="--d:{i*90}ms"><span class="st">Stage 0{i+1}</span><div class="big">{e(p['tier'])}</div><h3>{e(p['name'])}</h3><p>{e(p['blurb'])}</p><ul>{li}</ul><p style="margin-top:6px"><b>Sessions:</b> {e(p['sessions'])}<br><b>Outcome:</b> {e(p['outcome'])}</p></article>'''
    pathway = f'''<section class="section section--plum"><div class="wrap">{sec_head("Training programs &amp; pathways", "Four stages, <em>one pathway</em>", "Each age bracket has its own coaching plan. Players move up as their football grows.")}<div class="path">{steps}</div></div></section>'''
    rows = "".join(f'<tr><td>{e(s["group"])}</td><td>{e(s["days"])}</td><td class="time">{e(s["time"])}</td></tr>' for s in D["schedule"])
    tt = f'''<section class="section section--dark"><div class="wrap">{sec_head("Timetable", "Two days, <em>every week</em>", "Arrive at least 15 minutes before your session starts.")}<div class="reveal"><table class="timetable"><thead><tr><th>Age group</th><th>Days</th><th>Kick-off</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>'''
    fees = "".join(f'<div class="fee {"fee--gold" if i == 1 else ""} reveal" style="--d:{i*80}ms"><b>₦{f["amount"]:,}</b><h3>{e(f["item"])}</h3><p>{e(f["note"])}</p></div>' for i, f in enumerate(D["fees"]))
    fee = f'''<section class="section section--light"><div class="wrap">{sec_head("Fees", "Clear, <em>simple</em> fees", "No payment is taken on this website. Fees are paid at the academy.")}<div class="fees">{fees}</div></div></section>'''
    docs = "".join(f'<div class="doc reveal" style="--d:{i*60}ms"><i>{i+1}</i>{e(d)}</div>' for i, d in enumerate(D["documents"]))
    dsec = f'''<section class="section section--paper"><div class="wrap">{sec_head("Registration", "What to bring when you <em>register</em>")}<div class="docs">{docs}</div><div class="mt-m">{btn("Book a trial", "trials.html", "btn--dark")}</div></div></section>'''
    faqs = [
        ("What age groups do you take?", "We coach four brackets: U-5s – 8s, U-10, U-13 and U-16. Boys and girls are welcome."),
        ("When are training sessions?", "Every Saturday and Sunday. U-16 trains at 2 PM, U-10 to U-14 at 4 PM and U-5s – 8s at 5 PM."),
        ("Where do you train?", f"At {A['ground']}, {A['city']}. Find the map and directions on the contact page."),
        ("What should my child bring?", "Football boots, shin guards and a bottle of water. Arrive at least 15 minutes before the session. Players wear the official Raven jersey once registered."),
        ("How much does it cost?", "Registration is ₦5,000 (one-time), the monthly training fee is ₦15,000 per child and the official kit is ₦15,000. Prices can change with vendor rates."),
        ("How do I book a trial?", "Fill in the trial form on the website. Your details open in WhatsApp so a coach can confirm your slot. You can also call or message us directly."),
    ]
    fq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    faq = f'''<section class="section section--light" style="padding-top:0"><div class="wrap">{sec_head("FAQ", "Questions <em>parents ask</em>")}<div class="faq reveal">{fq}</div></div></section>'''
    body = phead("Programs &amp; <em>pathways</em>", "<span>Programs</span>", "Age-specific coaching from U-5s to U-16.", photo("n-little-lineup")) + pathway + tt + fee + dsec + faq + cta()
    write("programs.html", page("programs", "Programs", "Training programs at Raven Football Academy: four age brackets, timetable, fees and registration documents.", body))

# ================================================================== SQUAD + PLAYER PAGES
def build_squad():
    order = ["FWD", "MID", "DEF", "GK"]; names = {"FWD": "Forwards", "MID": "Midfielders", "DEF": "Defenders", "GK": "Goalkeepers"}
    chips = f'<button class="fchip" type="button" data-v="all" aria-pressed="true">All <small>{len(PLAYERS)}</small></button>' + "".join(
        f'<button class="fchip" type="button" data-v="{k}" aria-pressed="false">{names[k]} <small>{sum(1 for p in PLAYERS if p["pos"] == k)}</small></button>' for k in order if any(p["pos"] == k for p in PLAYERS))
    note = ''
    body = phead("The <em>squad</em>", "<span>Squad</span>", "Meet the Ravens. Tap a card to open the full profile.", photo("n-squad-line")) + f'''<section class="section section--plum"><div class="wrap">
  <div class="chips" data-filter-group="#squadGrid" data-key="pos" role="group" aria-label="Filter players by position">{chips}</div>
  <div class="squad" id="squadGrid">{"".join(pcard(p) for p in PLAYERS)}</div>{note}</div></section>''' + cta()
    write("squad.html", page("squad", "Squad", "Meet the Raven Football Academy players: profiles, positions and statistics.", body))

def build_players():
    for i, p in enumerate(PLAYERS):
        prev, nxt = PLAYERS[i - 1], PLAYERS[(i + 1) % len(PLAYERS)]
        base = "../"
        meta = [("No.", p["number"]), ("Age", p["age"]), ("Group", p["bracket"]), ("Foot", p["foot"]), ("Height", p["height"]), ("Weight", p["weight"])]
        metas = "".join(f'<li><b>{k}</b>{e(v)}</li>' for k, v in meta)
        hl = "".join(f"<li>{e(h)}</li>" for h in p["highlights"])
        bars = "".join(f'<div class="bar" style="--v:{v}%;--i:{j}"><span>{e(k)}</span><i></i><b>{v}</b></div>' for j, (k, v) in enumerate(p["attrs"].items()))
        season = "".join(f'<div><b>{e(v)}</b><span>{e(k)}</span></div>' for k, v in p["season"])
        note = ""
        others = [q for q in PLAYERS if q["id"] != p["id"]][:4]
        body = f'''<section class="pp"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{base}index.html">Home</a><span>/</span><a href="{base}squad.html">Squad</a><span>/</span><span>{e(p['name'])}</span></nav>
  <div class="pp__grid">
    <div class="pp__fig"><span class="pp__no" aria-hidden="true">{p['number']}</span><img src="{base}assets/players/{p['photo']}.webp" alt="Portrait of {e(p['name'])}"></div>
    <div class="pp__copy">{chip(e(p['pos']) + " · " + e(" / ".join(p['positions'])))}<h1 class="mt-s">{e(p['name'].split()[0])}<span>{e(' '.join(p['name'].split()[1:]))}</span></h1>
      <ul class="pp__meta">{metas}</ul><p class="pp__bio">{e(p['bio'])}</p><ul class="pp__hl">{hl}</ul>{note}
      <div class="btns mt-m">{btn("Book a trial", base + "trials.html")}{btn("Back to squad", base + "squad.html", "btn--ghost")}</div></div>
  </div></div></section>
<section class="section section--dark"><div class="wrap"><div class="pstats">
  <div class="pbox reveal"><h3>Attributes</h3>{radar(p['attrs'])}</div>
  <div class="pbox reveal" style="--d:100ms"><h3>Stat bars</h3>{bars}<h3 style="margin-top:34px">Season breakdown</h3><div class="season">{season}</div></div>
</div></div></section>
<section class="section section--light"><div class="wrap">
  <div class="sec-head reveal"><div>{chip("Teammates")}<h2 class="h2">More <em>Ravens</em></h2></div><div class="pnav">{btn("← " + e(prev['name']), f"{prev['id']}.html", "btn--ghost btn--sm btn--plain", False)}{btn(e(nxt['name']) + " →", f"{nxt['id']}.html", "btn--dark btn--sm btn--plain", False)}</div></div>
  <div class="squad">{"".join(pcard(q, base) for q in others)}</div></div></section>'''
        write(f"players/{p['id']}.html", page("squad", p["name"], f"{p['name']}, {p['bracket']} {' / '.join(p['positions'])} at Raven Football Academy: profile, attributes and season breakdown.", body, base, og=f"assets/players/{p['photo']}.webp"))

# ================================================================== NEWS + ARTICLES
def build_news():
    cats = ["Matchday", "Training", "Trials", "Community"]
    chips = f'<button class="fchip" type="button" data-v="all" aria-pressed="true">All <small>{len(ACTS)}</small></button>' + "".join(f'<button class="fchip" type="button" data-v="{c}" aria-pressed="false">{c} <small>{sum(1 for a in ACTS if a["category"] == c)}</small></button>' for c in cats if any(a["category"] == c for a in ACTS))
    cards = ncard(ACTS[0], "", True).replace('class="ncard ncard--feature"', 'class="ncard ncard--feature"') + "".join(ncard(a) for a in ACTS[1:])
    body = phead("News &amp; <em>activities</em>", "<span>News</span>", "Matchdays, training sessions and community days from around the academy.", photo("p-tackle-close")) + f'''<section class="section section--dark"><div class="wrap"><div class="split">
  <div><div class="chips" data-filter-group="#newsGrid" data-key="cat" data-more="#newsMore" data-step="7" role="group" aria-label="Filter news">{chips}</div>
  <div class="news news--2" id="newsGrid">{cards}</div><div class="mt-m" style="text-align:center"><button class="btn btn--ghost" id="newsMore" type="button" hidden><span>Show more activities</span><span class="btn__knob">{arrow()}</span></button></div></div>
  {sidebar()}</div></div></section>''' + cta()
    write("news.html", page("news", "News", "Latest news from Raven Football Academy: match reports, training sessions and community days.", body))

def build_articles():
    for i, a in enumerate(ACTS):
        base = "../"
        g = a["gallery"]
        items = "".join(f'<figure data-full="{photo(pid, False, base)}" data-alt="{e(a["title"])}"><button type="button" aria-label="Open photo {j+1} of {len(g)}"><img src="{photo(pid, True, base)}" alt="{e(a["title"])}, photo {j+1}" loading="lazy"></button></figure>' for j, pid in enumerate(g))
        sc = f'<div class="art__score">{scoreline(a["match"])}</div>' if a.get("match") else ""
        paras = "".join(f"<p>{e(x)}</p>" for x in a.get("body", []))
        related = [x for x in ACTS if x["id"] != a["id"]]
        related = sorted(related, key=lambda x: (x["category"] != a["category"],))[:3]
        body = f'''<section class="art__hero"><img src="{photo(a['photo'], False, base)}" alt="" loading="eager"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{base}index.html">Home</a><span>/</span><a href="{base}news.html">News</a><span>/</span><span>{e(a['category'])}</span></nav>
  <span class="tagc ncard" style="position:static;display:inline-block;border:0;padding:7px 11px;border-radius:999px;background:var(--gold);color:#1a0b26;font:800 10px/1 var(--sans);letter-spacing:.14em;text-transform:uppercase" data-c="{e(a['category'])}">{e(a['category'])}</span>
  <h1>{e(a['title'])}</h1><p class="art__lede">{e(a['excerpt'])}</p>{sc}</div></section>
<section class="section section--light"><div class="wrap">
  {f'<div class="art__body reveal" style="margin-bottom:46px">{paras}</div>' if paras else ''}
  <div class="sec-head reveal"><div>{chip("Photo gallery")}<h2 class="h2">{len(g)} {"photo" if len(g) == 1 else "photos"} from the day</h2></div></div>
  <div class="gal" data-lb>{items}</div></div></section>
<section class="section section--plum"><div class="wrap">{sec_head("Keep reading", "More from the <em>academy</em>", "", btn("All news", base + "news.html", "btn--ghost"))}<div class="news">{"".join(ncard(x, base) for x in related)}</div></div></section>'''
        write(f"news/{a['id']}.html", page("news", a["title"], a["excerpt"], body, base, og=f"assets/{DIRS[a['photo']]}/{a['photo']}.jpg"))

# ================================================================== GALLERY
def build_gallery():
    seen, items = set(), []
    for a in ACTS:
        for pid in a["gallery"]:
            if pid not in seen:
                seen.add(pid); items.append((pid, a))
    cats = ["Matchday", "Training", "Trials", "Community"]
    chips = f'<button class="fchip" type="button" data-v="all" aria-pressed="true">All <small>{len(items)}</small></button>' + "".join(f'<button class="fchip" type="button" data-v="{c}" aria-pressed="false">{c} <small>{sum(1 for _, a in items if a["category"] == c)}</small></button>' for c in cats if any(a["category"] == c for _, a in items))
    figs = "".join(f'<figure data-cat="{e(a["category"])}" data-full="{photo(pid)}" data-alt="{e(a["title"])}"><button type="button" aria-label="Open photo: {e(a["title"])}"><img src="{photo(pid, True)}" alt="{e(a["title"])}" loading="lazy"></button></figure>' for pid, a in items)
    body = phead("Photo <em>gallery</em>", "<span>Gallery</span>", "Moments from matchdays, training and community days.", photo("n-squad-parents")) + f'''<section class="section section--plum"><div class="wrap">
  <div class="chips" data-filter-group="#galGrid" data-key="cat" role="group" aria-label="Filter photos">{chips}</div>
  <div class="gal gal--page" id="galGrid" data-lb>{figs}</div></div></section>''' + cta()
    write("gallery.html", page("gallery", "Gallery", "Photos from Raven Football Academy matchdays, training sessions and community days.", body))

# ================================================================== TRIALS
def build_trials():
    steps = '''<ol class="steps3"><li><b>Register</b><span>Fill in the form. It takes about two minutes.</span></li><li><b>Confirm on WhatsApp</b><span>Send your details so a coach can confirm your slot.</span></li><li><b>Come and play</b><span>Arrive 15 minutes early with boots, shin guards and water.</span></li></ol>'''
    sched = "".join(f'<tr><td>{e(s["group"])}</td><td class="time">{e(s["time"])}</td></tr>' for s in D["schedule"])
    left = f'''<div class="reveal">{chip("How it works")}<h2 class="h2" style="margin:16px 0 24px">Three steps to <em>your trial</em></h2>{steps}
  <table class="timetable mt-m"><thead><tr><th>Group</th><th>Saturday &amp; Sunday</th></tr></thead><tbody>{sched}</tbody></table>
  <p class="lede mt-s" style="font-size:.95rem">Registration is ₦5,000 (one-time). Monthly training is ₦15,000 and the official kit is ₦15,000. Nothing is paid on this website.</p></div>'''
    form = '''<div class="formcard reveal" id="formCard" style="--d:100ms">
  <form id="trialForm" novalidate>
    <fieldset><legend>Player</legend><div class="grid2">
      <div class="field field--full"><label for="playerName">Player's full name</label><input id="playerName" name="playerName" type="text" autocomplete="off" required><p class="err" data-err="playerName"></p></div>
      <div class="field"><label for="age">Age</label><input id="age" name="age" type="number" inputmode="numeric" min="4" max="17" required><p class="err" data-err="age"></p></div>
      <div class="field"><label for="bracket">Age bracket</label><select id="bracket" name="bracket" required><option value="">Select bracket</option></select><p class="err" data-err="bracket"></p></div>
      <div class="field"><label for="gender">Gender</label><select id="gender" name="gender" required><option value="">Select</option><option>Male</option><option>Female</option></select><p class="err" data-err="gender"></p></div>
      <div class="field"><label for="foot">Preferred foot</label><select id="foot" name="foot" required><option value="">Select</option><option>Right</option><option>Left</option><option>Both</option></select><p class="err" data-err="foot"></p></div>
      <div class="field field--full"><span class="label" id="posLabel">Preferred position</span><div class="seg" role="radiogroup" aria-labelledby="posLabel"><label><input type="radio" name="position" value="Goalkeeper"><span>GK</span></label><label><input type="radio" name="position" value="Defender"><span>DEF</span></label><label><input type="radio" name="position" value="Midfielder"><span>MID</span></label><label><input type="radio" name="position" value="Forward"><span>FWD</span></label></div><p class="err" data-err="position"></p></div>
      <div class="field field--full"><label for="club">Previous club or school team <span class="opt">optional</span></label><input id="club" name="club" type="text" autocomplete="off"></div>
    </div></fieldset>
    <fieldset><legend>Parent or guardian</legend><div class="grid2">
      <div class="field field--full"><label for="guardian">Full name</label><input id="guardian" name="guardian" type="text" autocomplete="name" required><p class="err" data-err="guardian"></p></div>
      <div class="field"><label for="phone">Phone / WhatsApp</label><input id="phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="0816 000 0000" required><p class="err" data-err="phone"></p></div>
      <div class="field"><label for="email">Email <span class="opt">optional</span></label><input id="email" name="email" type="email" autocomplete="email"><p class="err" data-err="email"></p></div>
      <div class="field field--full"><label for="slot">Preferred trial date</label><select id="slot" name="slot" required><option value="">Select a date</option></select><p class="hint">Sessions run Saturday and Sunday. U-16 at 2 PM, U-10 to U-14 at 4 PM, U-5s – 8s at 5 PM.</p><p class="err" data-err="slot"></p></div>
    </div></fieldset>
    <button class="btn btn--block" type="submit" id="submitBtn"><span>Book my trial</span><span class="btn__knob">''' + arrow() + '''</span></button>
    <p class="fine">We do not store anything from this form. Your details go straight to the academy when you choose to send them on WhatsApp.</p>
  </form>
  <div class="done" id="done" hidden tabindex="-1">
    <div class="done__check" aria-hidden="true"><svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="24" fill="none" stroke="currentColor" stroke-width="3"/><path d="M15 27l8 8 14-17" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
    <h3 class="h3">Trial request ready</h3><p class="done__ref">Reference <strong id="doneRef"></strong></p><dl class="done__sum" id="doneSum"></dl>
    <p class="done__note">One last step: send these details to the academy on WhatsApp so a coach can confirm your slot.</p>
    <a class="btn btn--block btn--wa" id="waBtn" href="#" target="_blank" rel="noopener"><span>Send on WhatsApp</span><span class="btn__knob">''' + arrow() + '''</span></a>
    <button class="btn btn--ghost btn--block" style="--fg:#1a0b26;box-shadow:inset 0 0 0 1.5px rgba(26,11,38,.3)" type="button" id="againBtn"><span>Register another player</span></button>
  </div></div>'''
    docs = "".join(f'<div class="doc reveal" style="--d:{i*60}ms"><i>{i+1}</i>{e(d)}</div>' for i, d in enumerate(D["documents"]))
    body = phead("Book a <em>trial</em>", "<span>Trials</span>", "Open to all players in the U-5s – 8s, U-10, U-13 and U-16 brackets.", photo("n-squad-coach")) + f'''<section class="section section--plum"><div class="wrap regwrap">{left}{form}</div></section>
<section class="section section--light"><div class="wrap">{sec_head("Bring to registration", "Documents <em>checklist</em>")}<div class="docs">{docs}</div></div></section>'''
    write("trials.html", page("trials", "Book a trial", "Book a trial at Raven Football Academy in Abuja. Open to U-5s – 8s, U-10, U-13 and U-16.", body))

# ================================================================== CONTACT
def build_contact():
    I = lambda p: f'<i><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg></i>'
    call = I('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A15 15 0 013 6a2 2 0 012-2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>')
    wa = I('<path d="M12 3a9 9 0 00-7.7 13.6L3 21l4.5-1.2A9 9 0 1012 3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>')
    pin = I('<path d="M12 21s7-6.2 7-11.5A7 7 0 005 9.5C5 14.8 12 21 12 21z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="9.5" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/>')
    ph = "".join(f'<a href="tel:{p["tel"]}"><b>{e(p["label"])}</b></a><br>' for p in A["phones"])
    cards = f'''<div class="cgrid">
  <div class="ccard reveal">{call}<h3>Call us</h3>{ph}<p>Mon to Sun, between sessions and in the evening.</p></div>
  <a class="ccard reveal" style="--d:80ms" href="https://wa.me/{A['whatsapp']}" target="_blank" rel="noopener">{wa}<h3>WhatsApp</h3><b>+234 816 465 5997</b><p>The fastest way to reach a coach.</p></a>
  <a class="ccard reveal" style="--d:160ms" href="#find">{pin}<h3>Visit the ground</h3><b>Apo Resettlement</b><p>{e(A['ground'])}, {e(A['city'])}.</p></a></div>'''
    mapq = "8.977373,7.503014"
    loc = f'''<section class="section section--plum" id="find"><div class="wrap">{sec_head("Find us", "Come and <em>train with us</em>", "Our home ground is at Government Senior Secondary School, Apo Resettlement, Abuja.")}
  <div class="loc reveal"><div class="loc__map"><a class="loc__fb" href="https://www.google.com/maps/search/?api=1&amp;query={mapq}" target="_blank" rel="noopener" aria-label="Open the training ground in Google Maps">
    <svg class="loc__art" viewBox="0 0 800 520" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <rect width="800" height="520" fill="#1d0b2c"/>
      <path d="M0 360 C140 330 220 400 360 380 S620 300 800 340 V520 H0Z" fill="#26103a"/>
      <rect x="470" y="70" width="230" height="150" rx="26" fill="#17301f" opacity=".85"/><rect x="90" y="300" width="170" height="120" rx="22" fill="#17301f" opacity=".7"/>
      <g fill="none" stroke="#3d2357" stroke-linecap="round"><path d="M-20 170 H820" stroke-width="22"/><path d="M-20 400 H820" stroke-width="16"/><path d="M250 -20 V540" stroke-width="20"/><path d="M560 -20 V540" stroke-width="14"/><path d="M0 60 L800 300" stroke-width="10"/><path d="M120 -20 L420 540" stroke-width="8"/></g>
      <g fill="none" stroke="#e8c25a" stroke-opacity=".25" stroke-linecap="round"><path d="M-20 170 H820" stroke-width="2" stroke-dasharray="14 12"/><path d="M250 -20 V540" stroke-width="2" stroke-dasharray="14 12"/></g>
      <g transform="translate(400 250)"><circle r="46" fill="#e8c25a" opacity=".15"><animate attributeName="r" values="22;60;22" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values=".35;0;.35" dur="3s" repeatCount="indefinite"/></circle>
      <path d="M0 -62 C-26 -62 -42 -42 -42 -20 C-42 12 0 48 0 48 S42 12 42 -20 C42 -42 26 -62 0 -62Z" fill="#e8c25a"/><circle cy="-22" r="15" fill="#1d0b2c"/></g>
    </svg>
    <span class="loc__tag"><b>Government Senior Secondary School, Apo</b>Apo Resettlement, Abuja</span>
    <span class="loc__open">Open in Google Maps <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
  </a>
  <iframe id="mapFrame" title="Map of Government Senior Secondary School, Apo, Abuja" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen data-src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3940.943216290526!2d7.5030138607780765!3d8.977372739757424!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x104e0dc9ce1cfeb9%3A0xbfeca3176a7c9e0a!2sGovernment%20Secondary%20School%2C%20Apo!5e0!3m2!1sen!2sng!4v1797582594518!5m2!1sen!2sng"></iframe>
  <div id="leafMap" class="loc__leaf" data-lat="8.977373" data-lng="7.503014" role="region" aria-label="Interactive map of the training ground"></div></div>
  <aside class="loc__card"><span class="chip">Training ground</span><h3>Government Senior Secondary School, Apo</h3><address>Apo Resettlement, Zone E<br>Abuja 900110, FCT, Nigeria</address>
  <dl class="facts"><div><dt>Area council</dt><dd>Abuja Municipal Area Council (AMAC)</dd></div><div><dt>Coordinates</dt><dd>8.9774° N, 7.5030° E</dd></div><div><dt>Sessions</dt><dd>Saturday &amp; Sunday</dd></div></dl>
  <div class="btns">{btn("Get directions", f"https://www.google.com/maps/dir/?api=1&amp;destination={mapq}", "", True, 'target="_blank" rel="noopener"')}{btn("Open in Waze", f"https://waze.com/ul?ll={mapq}&amp;navigate=yes&amp;zoom=17", "btn--ghost", True, 'target="_blank" rel="noopener"')}</div></aside></div></div></section>'''
    quick = '''<section class="section section--light"><div class="wrap regwrap"><div class="reveal">''' + chip("Send a message") + '''<h2 class="h2" style="margin:16px 0 18px">Questions? <em>Ask a coach.</em></h2><p class="lede">Write your message and it opens in WhatsApp, ready to send. We reply as soon as we are off the pitch.</p></div>
  <div class="formcard reveal" style="--d:100ms;box-shadow:0 20px 60px rgba(26,11,38,.12);border:1px solid var(--line-dark)"><form id="quickForm" novalidate>
   <div class="field" style="margin-bottom:14px"><label for="qn">Your name</label><input id="qn" name="name" type="text" autocomplete="name"><p class="err" data-err="name"></p></div>
   <div class="field" style="margin-bottom:18px"><label for="qm">Message</label><textarea id="qm" name="message"></textarea><p class="err" data-err="message"></p></div>
   <button class="btn btn--block btn--wa" type="submit"><span>Open in WhatsApp</span><span class="btn__knob">''' + arrow() + '''</span></button></form></div></div></section>'''
    body = phead("Get in <em>touch</em>", "<span>Contact</span>", "Call, message or come and watch a session.", photo("p-family")) + f'<section class="section section--light" style="padding-bottom:0"><div class="wrap">{cards}</div></section>' + loc + quick
    write("contact.html", page("contact", "Contact", "Contact Raven Football Academy: phone, WhatsApp, directions and map to the training ground in Apo Resettlement, Abuja.", body, extra='<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">\n<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js" defer></script>\n'))

def build_404():
    body = f'''<section class="phead" style="min-height:100svh;display:flex;align-items:center"><div class="wrap"><p class="crumbs"><span>Error 404</span></p><h1>Offside.</h1><p class="lede">That page is not on the pitch. Head back to the academy.</p><div class="mt-m">{btn("Back to home", "index.html")}</div></div></section>'''
    write("404.html", page("", "Page not found", "Page not found.", body))

if __name__ == "__main__":
    build_home(); build_academy(); build_programs(); build_squad(); build_players(); build_news(); build_articles(); build_gallery(); build_trials(); build_contact(); build_404()
    print("built", sum(1 for _ in os.walk(ROOT)), "dirs")
