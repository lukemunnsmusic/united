#!/usr/bin/env python3
"""Builds the UNITED Nights site into plain static HTML.

The look matches the live Squarespace site exactly. Do not restyle without Luke's sign-off.

Edit text in content/, then run:  python3 build.py
Output folders (index.html in each) are committed and served as-is by Vercel.
No build step runs on Vercel; nothing outside the standard library is needed.

Content markup (one paragraph per blank-line block):
  ## HEADING              section heading
  > quote                 quote (indented, italic)
  - item                  bullet (consecutive lines form one list)
  [video:YOUTUBE_ID]      embedded YouTube video
  [img:URL|alt text]      image
  **bold**                bold text inside a paragraph
  [text](url)             link inside a paragraph
"""
import html, re, pathlib, datetime, json

ROOT = pathlib.Path(__file__).parent
SITE = "https://unitednights.com"
HEAD_LOGO = "https://unitednights.com/assets/united-nights-header-logo.webp"
LM_LOGO = "https://unitednights.com/assets/luke-munns-footer.webp"
OG_DEFAULT = "https://unitednights.com/assets/united-nights-social.jpg"
IG = "https://instagram.com/unitednights.co"
SPOTIFY = "https://open.spotify.com/artist/41e7XoQH4tx3ItEwZsydCc"
APPLE_MUSIC = "https://music.apple.com/us/artist/united-nights/6847212629"

# Search metadata for the public pages. /history and /united-logo are authored directly in their index.html files.
SEO_PAGES = {
  "/": {
    "title": "UNITED Nights | Luke Munns, Hillsong UNITED Founding Member",
    "description": "UNITED Nights is an independent continuation of the UNITED worship story, led by Luke Munns, founding member and original drummer of Hillsong UNITED."
  },
  "/stories": {
    "title": "UNITED Nights Stories | Worship, Music & the UNITED Legacy",
    "description": "Stories of Christian worship, music, unity and a new independent chapter led by Hillsong UNITED founding member Luke Munns."
  },
  "/stories/why-united-nights": {
    "title": "Why UNITED Nights? | A New Independent Worship Chapter",
    "description": "Why UNITED Nights? Luke Munns, a founding member of Hillsong UNITED, shares the vision for an independent continuation with new worship gatherings, songs and voices."
  },
  "/stories/the-blessing-movement": {
    "title": "The Blessing Australia | Luke Munns & UNITED Nights",
    "description": "The story of The Blessing Australia and how Luke Munns helped bring churches, worshippers and creative voices together across Australia."
  },
  "/contact": {
    "title": "Contact UNITED Nights | Bookings & Worship Collaborations",
    "description": "Contact UNITED Nights for Christian worship gatherings, event bookings, music collaborations, media and partnership enquiries. An independent project led by Luke Munns."
  },
  "/legal-disclaimer": {
    "title": "UNITED Nights Legal Disclaimer | Independent of Hillsong",
    "description": "Read the UNITED Nights legal disclaimer, including its independent status, historical links to Hillsong UNITED and intellectual property information."
  },
  "/privacy": {
    "title": "UNITED Nights Privacy Policy | Your Information",
    "description": "Learn how UNITED Nights collects, uses and protects your information, manages email updates and handles privacy enquiries."
  },
  "/history": {
    "title": "Hillsong UNITED Origins & History | UNITED: The Story",
    "description": "Explore the history and early years of Hillsong UNITED, including its music and original logotype created by founding drummer Luke Munns. An independent retrospective."
  },
  "/404": {
    "title": "Page Not Found | UNITED Nights",
    "description": "This page could not be found. Return to the UNITED Nights homepage."
  }
}
SEO_ORG_DESCRIPTION = "Independent Christian worship project led by Luke Munns, a founding member and original drummer of Hillsong UNITED. An independent continuation of the UNITED worship story."

# Aktiv Grotesk loads from Luke's own Adobe Fonts web project (licensed for these domains at fonts.adobe.com).
# Never add font files to this public repo.
ADOBE_KIT = "jcd6pcn"  # Adobe Fonts web project "UNITED Nights website" on Luke's Adobe account

# Google Analytics 4 (UNITED Nights account, property unitednights.com) and Meta Pixel
# (UNITED Nights Pixel, United Nights business). Added to every page head except /release.
GA4_ID = "G-FSNE84CPV3"
META_PIXEL_ID = "1176818291751147"
TRACKING_HEAD = '<!-- Google Analytics (GA4) -->\n<script async src="https://www.googletagmanager.com/gtag/js?id=G-FSNE84CPV3"></script>\n<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag(\'js\',new Date());gtag(\'config\',\'G-FSNE84CPV3\');</script>\n<!-- Meta Pixel -->\n<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version=\'2.0\';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,\'script\',\'https://connect.facebook.net/en_US/fbevents.js\');fbq(\'init\',\'1176818291751147\');fbq(\'track\',\'PageView\');</script>\n<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id=1176818291751147&amp;ev=PageView&amp;noscript=1"></noscript>\n'


NAV = [("HOME", "/"), ("STORIES", "/stories"), ("THE LOGO", "/united-logo"), ("THE GAME", "https://game.unitednights.com/"), ("CONTACT", "/contact")]
SPOTIFY_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/></svg>'
APPLE_MUSIC_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23.994 6.124a9.23 9.23 0 00-.24-2.19c-.317-1.31-1.062-2.31-2.18-3.043a5.022 5.022 0 00-1.877-.726 10.496 10.496 0 00-1.564-.15c-.04-.003-.083-.01-.124-.013H5.986c-.152.01-.303.017-.455.026-.747.043-1.49.123-2.193.4-1.336.53-2.3 1.452-2.865 2.78-.192.448-.292.925-.363 1.408-.056.392-.088.785-.1 1.18 0 .032-.007.062-.01.093v12.223c.01.14.017.283.027.424.05.815.154 1.624.497 2.373.65 1.42 1.738 2.353 3.234 2.801.42.127.856.187 1.293.228.555.053 1.11.06 1.667.06h11.03a12.5 12.5 0 001.57-.1c.822-.106 1.596-.35 2.295-.81a5.046 5.046 0 001.88-2.207c.186-.42.293-.87.37-1.324.113-.675.138-1.358.137-2.04-.002-3.8 0-7.595-.003-11.393zm-6.423 3.99v5.712c0 .417-.058.827-.244 1.206-.29.59-.76.962-1.388 1.14-.35.1-.706.157-1.07.173-.95.045-1.773-.6-1.943-1.536a1.88 1.88 0 011.038-2.022c.323-.16.67-.25 1.018-.324.378-.082.758-.153 1.134-.24.274-.063.457-.23.51-.516a.904.904 0 00.02-.193c0-1.815 0-3.63-.002-5.443a.725.725 0 00-.026-.185c-.04-.15-.15-.243-.304-.234-.16.01-.318.035-.475.066-.76.15-1.52.303-2.28.456l-2.325.47-1.374.278c-.016.003-.032.01-.048.013-.277.077-.377.203-.39.49-.002.042 0 .086 0 .13-.002 2.602 0 5.204-.003 7.805 0 .42-.047.836-.215 1.227-.278.64-.77 1.04-1.434 1.233-.35.1-.71.16-1.075.172-.96.036-1.755-.6-1.92-1.544-.14-.812.23-1.685 1.154-2.075.357-.15.73-.232 1.108-.31.287-.06.575-.116.86-.177.383-.083.583-.323.6-.714v-.15c0-2.96 0-5.922.002-8.882 0-.123.013-.25.042-.37.07-.285.273-.448.546-.518.255-.066.515-.112.774-.165.733-.15 1.466-.296 2.2-.444l2.27-.46c.67-.134 1.34-.27 2.01-.403.22-.043.442-.088.663-.106.31-.025.523.17.554.482.008.073.012.148.012.223.002 1.91.002 3.822 0 5.732z"/></svg>'
IG_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zM12 0C8.7 0 8.3 0 7.1.1 2.7.3.3 2.7.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.2 4.4 2.6 6.8 7 7 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c4.4-.2 6.8-2.6 7-7 .1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.2-4.4-2.6-6.8-7-7C15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 1 0 0 12.4 6.2 6.2 0 0 0 0-12.4zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.8a1.4 1.4 0 1 0 0 2.9 1.4 1.4 0 0 0 0-2.9z"/></svg>'
CARET_L = '<svg viewBox="0 0 9 16" aria-hidden="true"><polyline points="7.3,14.7 2.5,8 7.3,1.2"/></svg>'
CARET_R = '<svg viewBox="0 0 9 16" aria-hidden="true"><polyline points="1.6,1.2 6.5,7.9 1.6,14.7"/></svg>'

e = html.escape


def inline(s):
    s = e(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)


def seo_head(path, title, desc, og, url, published=None, author=None, headline=None):
    tags = [f'<title>{e(title)}</title>',
            f'<meta name="description" content="{e(desc)}">',
            f'<meta name="robots" content="{"noindex,follow" if path == "/404" else "index,follow"}">']
    if path == "/404":
        return "\n".join(tags)
    image_alt = headline or "UNITED Nights independent Christian worship project"
    tags += [f'<link rel="canonical" href="{url}">',
             '<meta property="og:locale" content="en_AU">',
             '<meta property="og:site_name" content="UNITED Nights">',
             f'<meta property="og:title" content="{e(title)}">',
             f'<meta property="og:description" content="{e(desc)}">',
             f'<meta property="og:image" content="{e(og)}">',
             f'<meta property="og:image:alt" content="{e(image_alt)}">',
             f'<meta property="og:url" content="{url}">',
             f'<meta property="og:type" content="{"article" if published else "website"}">']
    if published:
        tags.append(f'<meta property="article:published_time" content="{published}">')
    tags += ['<meta name="twitter:card" content="summary_large_image">',
             f'<meta name="twitter:title" content="{e(title)}">',
             f'<meta name="twitter:description" content="{e(desc)}">',
             f'<meta name="twitter:image" content="{e(og)}">',
             f'<meta name="twitter:image:alt" content="{e(image_alt)}">']
    org = {"@type": "Organization", "@id": SITE + "/#organization",
           "name": "UNITED Nights", "url": SITE + "/",
           "description": SEO_ORG_DESCRIPTION,
           "founder": {"@type": "Person", "name": "Luke Munns",
                       "description": "Founding member and original drummer of Hillsong UNITED."},
           "sameAs": [IG]}
    site = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
            "name": "UNITED Nights",
            "publisher": {"@id": SITE + "/#organization"}, "inLanguage": "en-AU"}
    kind = {"/stories": "CollectionPage", "/contact": "ContactPage",
            "/history": "AboutPage"}.get(path, "WebPage")
    webpage = {"@type": kind, "@id": url + "#webpage", "url": url,
               "name": title, "description": desc, "inLanguage": "en-AU",
               "isPartOf": {"@id": SITE + "/#website"},
               "about": {"@id": SITE + "/#organization"}}
    nodes = [org, site, webpage]
    if published:
        webpage["mainEntity"] = {"@id": url + "#article"}
        nodes.append({"@type": "BlogPosting", "@id": url + "#article",
                      "headline": headline, "description": desc, "datePublished": published,
                      "author": {"@type": "Person", "name": author},
                      "publisher": {"@id": SITE + "/#organization"},
                      "mainEntityOfPage": {"@id": url + "#webpage"}, "image": og})
        if author == org["name"]:
            nodes[-1]["author"] = {"@id": org["@id"]}
    structured = json.dumps({"@context": "https://schema.org", "@graph": nodes},
                            ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tags.append(f'<script type="application/ld+json">{structured}</script>')
    return "\n".join(tags)


def page(path, title, body, desc="", og=OG_DEFAULT, theme="", published=None, author=None, headline=None):
    seo = SEO_PAGES.get(path, {})
    title, desc = seo.get("title", title), seo.get("description", desc)
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if (href == path or (href != "/" and path.startswith(href + "/"))) else ""}>{label}</a>'
        for label, href in NAV)
    mnav = "".join(f'<a href="{href}">{label}</a>' for label, href in NAV)
    url = SITE + (path if path != "/" else "/")
    font = f'\n<link rel="stylesheet" href="https://use.typekit.net/{ADOBE_KIT}.css">' if ADOBE_KIT else ""
    hero_head = "<link rel=\"preconnect\" href=\"https://www.youtube.com\">\n<link rel=\"preconnect\" href=\"https://www.google.com\">\n<link rel=\"preconnect\" href=\"https://i.ytimg.com\">\n<link rel=\"preconnect\" href=\"https://s.ytimg.com\">\n<script src=\"https://www.youtube.com/iframe_api\" async></script>\n" if path == "/" else ""
    hero_bootstrap = "<script>(function(){\n  var root=document.documentElement;\n  root.classList.add('nights-motion','hero-wait');\n  var started=false;\n  window.startUnitedHero=function(){\n    if(started) return;\n    started=true;\n    root.classList.remove('hero-wait');\n    root.classList.add('hero-started');\n    window.dispatchEvent(new Event('united-hero-start'));\n  };\n  window.setTimeout(window.startUnitedHero,2500);\n})();</script>" if path == "/" else "<script>document.documentElement.classList.add('nights-motion');</script>"
    early_iframe = "<div class=\"hero-bg\"><iframe id=\"hero-background\" src=\"https://www.youtube.com/embed/hqK0pqV-c9c?enablejsapi=1&autoplay=1&mute=1&loop=1&playlist=hqK0pqV-c9c&controls=0&playsinline=1&rel=0&disablekb=1&iv_load_policy=3&cc_load_policy=0&fs=0\" title=\"\" aria-hidden=\"true\" tabindex=\"-1\" loading=\"eager\" fetchpriority=\"high\" allow=\"autoplay; encrypted-media\"></iframe></div>\n" if path == "/" else ""
    soundcheck_css = '<link rel="stylesheet" href="/assets/soundcheck.css">\n' if path == "/" else ""
    press_css = '<link rel="stylesheet" href="/assets/press.css">\n' if path in ("/stories", PRESS_PATH) else ""
    if path == GUIDE_PATH:
        press_css = (f'<link rel="stylesheet" href="{GUIDE_PATH}/guide.css">\n'
                     '<link rel="stylesheet" href="/assets/story-hearts.css">\n')
    if path == "/stories" or path.startswith("/stories/"):
        body += "\n" + story_signup()
    body_class = "home" if path == "/" else theme
    doc = f"""<!doctype html>
<html lang="en-AU">
<head>
{TRACKING_HEAD}{hero_head}<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{seo_head(path, title, desc, og, url, published, author, headline)}{font}
<link rel="icon" href="https://unitednights.com/assets/favicon.webp">
{hero_bootstrap}
<link rel="stylesheet" href="/assets/site.css">
{soundcheck_css}{press_css}</head>
<body class="{body_class}">
{early_iframe}<header class="site-head">
  <div class="row">
    <a class="logo" href="/" aria-label="UNITED Nights home"><img src="{HEAD_LOGO}" alt="UNITED Nights" width="210" height="42"></a>
    <nav aria-label="Site">{nav}<span class="social"><a class="ig" href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{IG_SVG}</a><a class="ig" href="{SPOTIFY}" aria-label="Spotify" target="_blank" rel="noopener">{SPOTIFY_SVG}</a><a class="ig" href="{APPLE_MUSIC}" aria-label="Apple Music" target="_blank" rel="noopener">{APPLE_MUSIC_SVG}</a></span></nav>
    <button class="burger" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
</header>
<div class="menu-panel" aria-label="Menu">{mnav}<span class="social"><a class="ig" href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{IG_SVG}</a><a class="ig" href="{SPOTIFY}" aria-label="Spotify" target="_blank" rel="noopener">{SPOTIFY_SVG}</a><a class="ig" href="{APPLE_MUSIC}" aria-label="Apple Music" target="_blank" rel="noopener">{APPLE_MUSIC_SVG}</a></span></div>
<main>
{body}
</main>
<footer class="site-foot">
  <div class="un footer-mark" role="img" aria-label="UNITED Nights">
    <img class="united-word" src="/assets/united-wordmark-white.png" alt="" aria-hidden="true" width="1000" height="200" loading="lazy">
    <img class="closing-script" src="/assets/nights-final.png" data-animation="/assets/nights-original.webp" alt="" aria-hidden="true" width="1216" height="499" loading="lazy">
  </div>
  <div class="txt">
    <p>&copy; {datetime.date.today().year} UNITED Nights. All rights reserved.</p>
    <p>UNITED Nights is an independent project led by Luke Munns, signed to <a href="https://worshipcollective.co">WorshipCollective.co</a>. Not affiliated with Hillsong.</p>
    <p class="links"><a href="/privacy">Privacy</a> | <a href="/legal-disclaimer">Legal</a> | <a href="/contact">Contact</a> | <a href="{IG}">Instagram</a> | <a href="{SPOTIFY}">Spotify</a> | <a href="{APPLE_MUSIC}">Apple&nbsp;Music</a></p>
  </div>
  <a class="lm" href="https://lukemunnsmusic.com/" aria-label="LUKE MUNNS"><img src="{LM_LOGO}" alt="LUKE MUNNS" width="330" height="29" loading="lazy"></a>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""
    out = ROOT / "404.html" if path == "/404" else (ROOT / path.strip("/") / "index.html" if path != "/" else ROOT / "index.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc)
    print("built", out.relative_to(ROOT))


def read(name):
    raw = (ROOT / "content" / name).read_text()
    head, _, body = raw.partition("\n---\n")
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    return meta, body.strip()


def blocks(body, heading="h3"):
    out, items = [], []
    def flush():
        if items:
            out.append("<ul>" + "".join(f"<li><p>{inline(i)}</p></li>" for i in items) + "</ul>")
            items.clear()
    for b in re.split(r"\n\s*\n", body):
        b = b.strip()
        lines = b.splitlines()
        if all(l.startswith("- ") for l in lines):
            items.extend(l[2:] for l in lines); continue
        flush()
        if b.startswith("## "):
            out.append(f"<{heading}>{inline(b[3:])}</{heading}>")
        elif b.startswith("> "):
            out.append(f"<blockquote><p>{inline(b[2:])}</p></blockquote>")
        elif m := re.fullmatch(r"\[video:([\w-]+)\]", b):
            out.append(f'<div class="video"><iframe src="https://www.youtube.com/embed/{m.group(1)}?feature=oembed" title="YouTube video" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')
        elif m := re.fullmatch(r"\[img:([^|\]]+)\|?([^\]]*)\]", b):
            out.append(f'<figure><img src="{m.group(1)}" alt="{e(m.group(2))}" loading="lazy"></figure>')
        else:
            out.append(f"<p>{inline(b)}</p>")
    flush()
    return "\n".join(out)


def form(kind, button, thanks, message=False, dark=False):
    extra = """
    <div class="field"><label for="f-subject">SUBJECT<span class="req">(required)</span></label><input id="f-subject" type="text" name="subject" required></div>
    <div class="field"><label for="f-message">MESSAGE<span class="req">(required)</span></label><textarea id="f-message" name="message" required></textarea></div>""" if message else ""
    return f"""<form class="sq" data-form="{kind}" novalidate>
    <fieldset>
      <legend>NAME</legend>
      <div class="two">
        <label><span class="sub">First Name <span class="req">(required)</span></span><input type="text" name="first_name" autocomplete="given-name" required></label>
        <label><span class="sub">Last Name <span class="req">(required)</span></span><input type="text" name="last_name" autocomplete="family-name" required></label>
      </div>
    </fieldset>
    <div class="field"><label for="f-email">EMAIL<span class="req">(required)</span></label><input id="f-email" type="email" name="email" autocomplete="email" required></div>
    <label class="check"><input type="checkbox" name="updates" value="Sign up for news and updates"> Sign up for news and updates</label>{extra}
    <div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
    <button class="btn" type="submit">{button}</button>
    <p class="form-note" role="status" aria-live="polite"></p>
  </form>
  <div class="form-done" role="status" hidden>{thanks}</div>"""


# ---------- pages ----------

def story_signup():
    return f"""<!-- story signup -->
<link rel="stylesheet" href="/assets/story-signup.css">
<section class="bleed join dark story-signup" aria-labelledby="journey-heading">
  <div class="media" aria-hidden="true"><img src="/assets/join-background.webp" alt="" loading="lazy"></div><div class="shade"></div>
  <div class="frame">
    <div>
      <h2 id="journey-heading">THE JOURNEY IS JUST BEGINNING</h2>
      <p>Be the first to hear about new music, stories, gatherings and what's coming next.</p>
    </div>
    <div>{form("signup", "JOIN THE JOURNEY", "<p>Thank you. You're now on the journey with us.</p>", dark=True)}</div>
  </div>
</section>
<!-- end story signup -->"""


def refresh_standalone_signups():
    # These four articles are hand-authored. Only refresh their marked signup block.
    for slug in ("able", "white-falcon", "pearl-masters", "united-logo"):
        path = ROOT / slug / "index.html"
        if not path.exists():
            continue
        original = path.read_text()
        updated, count = re.subn(r"<!-- story signup -->.*?<!-- end story signup -->",
                                 lambda _: story_signup(), original, flags=re.S)
        if count != 1:
            raise ValueError(f"Expected one signup block in {slug}")
        if updated != original:
            path.write_text(updated)


def home():
    body = f"""<section class="bleed hero dark">
  
  <div class="hero-mark" role="img" aria-label="UNITED Nights">
    <img class="united-word" src="/assets/united-wordmark-white.png" alt="" aria-hidden="true" width="1000" height="200" fetchpriority="high">
    <img class="nights-script" src="/assets/nights-final.png" data-animation="/assets/nights-original.webp" alt="" aria-hidden="true" width="1216" height="499" fetchpriority="high">
  </div>
  <a class="scroll-cue" href="#introduction" aria-label="Scroll to introduction"><span aria-hidden="true"></span></a>
</section>
<section class="intro" id="introduction"><div class="frame"><div class="col c-main">
  <h2><strong>A new chapter. A new BEGINNING. A new SOUND. </strong></h2>
  <p>For many of us, <strong>the UNITED story began with young people gathering</strong> - powerful prayer meetings, loud and passionate praise, intimate moments of worship - hands raised and hearts abandoned.</p>
  <p>A generation hungry and desperate for <strong>the tangible presence of God</strong>, lifting up the name of Jesus with one heart, one voice and one sound.</p>
  <p><strong>THE SOUND OF FREEDOM.</strong><br><strong>THE SOUND OF CHAINS FALLING.</strong><br><strong>THE SOUND OF REVIVAL.</strong></p>
  <p>In 2027, <strong>a new and independent chapter begins.</strong></p>
  <p>Led by Luke Munns, a founding member and original drummer of Hillsong UNITED, UNITED Nights is an independent continuation of the UNITED worship story.</p>
  <p><strong>UNITED Nights</strong> is a new gathering of worshippers, songwriters, musicians and creatives seeking God and making space for encounters with His presence.</p>
  <p>We are not trying to recreate yesterday. We honour what God has done in the past, but we are looking forward to the future - <strong>a clean slate, new wine and a fresh outpouring of the Holy Spirit.</strong></p>
  <p>We are simply making room for <strong>whatever God wants to do next.</strong></p>
  <p><strong>JOIN US ON THE JOURNEY.</strong></p>
  <p><strong>COME WITH US ON A NEW ADVENTURE.</strong></p>
</div></div></section>
<section id="game" aria-labelledby="soundcheck-heading">
  <div class="soundcheck">
    <div class="soundcheck-copy">
      <h2 id="soundcheck-heading"><img src="/assets/soundcheck-title.png" width="456" height="88" loading="lazy" alt="UNITED Soundcheck"></h2>
      <p>It’s the early 2000s, and you’re late for soundcheck.</p>
      <a class="soundcheck-play" href="https://game.unitednights.com/" aria-label="Play game, UNITED Soundcheck">
        <img src="/assets/soundcheck-play.png" width="134" height="16" loading="lazy" alt="Play game">
      </a>
      <a class="soundcheck-guide" href="{GUIDE_PATH}">Read the player’s guide</a>
    </div>
    <img class="soundcheck-band" src="/assets/soundcheck-band.png" width="392" height="212" loading="lazy" alt="Michael, Marty, Luke and Joel racing through Sydney with their instruments in the pixel art game">
  </div>
</section>
<section class="bleed join dark">
  <div class="media" aria-hidden="true"><img src="https://unitednights.com/assets/join-background.webp" alt="" loading="lazy"></div><div class="shade"></div>
  <div class="frame" style="width:100%">
    <div class="col c-wide" style="margin-bottom:31px"><p class="large"><strong>THE JOURNEY IS JUST BEGINNING</strong></p><p>Receive occasional updates about new music, gatherings and what comes next.</p></div>
    <div class="col c-form">{form("signup", "JOIN THE JOURNEY", "<p>Thank you. You're now on the journey with us.</p>", dark=True)}</div>
  </div>
</section>"""
    page("/", "UNITED Nights | Worship Gatherings & New Music", body,
         "UNITED Nights is a new independent Christian worship gathering bringing together worshippers, songwriters, musicians and creatives to seek God and make room for His presence. A new chapter begins in 2027.")


POSTS = ["why-united-nights", "the-blessing-movement"]


PRESS_PATH = "/stories/jubileecast"
GUIDE_PATH = "/stories/united-soundcheck-game"


def soundcheck_guide():
    body = (ROOT / "content/stories/united-soundcheck-game.html").read_text()
    title = "UNITED Soundcheck Game"
    desc = ("Find the missing gear, unlock four bonus games and climb the stairs to Able’s rehearsal room. "
            "A player’s guide to UNITED Soundcheck, with screenshots and playable shortcuts.")
    page(GUIDE_PATH, title + " | A player’s guide | UNITED Nights", body, desc,
         og=SITE + GUIDE_PATH + "/players.png", theme="light", published="2026-12-29",
         author="UNITED Nights", headline=title)
    return f"""
  <article class="story">
    <a class="img" style="aspect-ratio:16/9" href="{GUIDE_PATH}"><img src="{GUIDE_PATH}/players.png" width="544" height="306" alt="UNITED Soundcheck player selection" style="image-rendering:pixelated"></a>
    <div><h1><a href="{GUIDE_PATH}">{title.upper()}</a></h1>
      <p>What started as Luke Munns telling his kids how UNITED began turned into a retro 16-bit platform game over the school holidays.</p>
      <p>It’s the early 2000s in Sydney, and you’re late for soundcheck.</p>
      <a class="more" href="{GUIDE_PATH}">Read More</a>
    </div>
  </article>"""


def press_story():
    m, body = read("stories/jubileecast.txt")
    date = datetime.datetime.fromisoformat(m["published"]).strftime("%b %d, %Y %I:%M %p EST")
    title, excerpt, alt = (e(m[key]) for key in ("title", "excerpt", "alt"))
    label = f'<span class="press-label">In the press · {e(m["publication"])}</span>'
    photo = f'<img src="{m["image"]}" width="1500" height="1129" alt="{alt}" fetchpriority="high">'
    page(PRESS_PATH, m["title"] + " | JubileeCast | UNITED Nights", f"""
<article class="press-post">
  <header class="press-lead">
    <div>{label}<h1>{title}</h1>
      <p class="byline">By <a rel="author" href="{e(m['reporter_url'])}">{e(m['reporter'])}</a></p>
      <time datetime="{e(m['published'])}">Published: {date}</time>
    </div>
    <figure>{photo}<figcaption>Luke Munns in the studio. Image courtesy of UNITED Nights.</figcaption></figure>
  </header>
  <div class="press-copy">
{blocks(body, heading="h2")}
    <aside class="press-source" aria-label="Original coverage">
      <strong>Originally published by {e(m["publication"])}</strong>
      <p>© {m["published"][:4]} {e(m["publication"])}. All rights reserved.</p>
      <a href="{e(m['source'])}" target="_blank" rel="noopener">Read the article on {e(m["publication"])} <span aria-hidden="true">↗</span></a>
    </aside>
    <link rel="stylesheet" href="/assets/story-hearts.css">
    <script src="/assets/story-hearts.js" data-story="jubileecast" defer></script>
  </div>
</article>
<nav class="pager" aria-label="More stories"><div class="row"><a class="prev" href="/stories">{CARET_L}<span><span class="hp">Back to</span><h2>ALL STORIES</h2></span></a><a class="next" href="/pearl-masters"><span><span class="hp">Next</span><h2>THE STORY OF THE PEARL MASTERS</h2></span>{CARET_R}</a></div></nav>""", m["excerpt"], og=SITE + m["image"], theme="light", published=m["published"],
         author=m["reporter"], headline=m["title"])
    return f"""
  <article class="story press-card">
    <a class="img" href="{PRESS_PATH}">{photo}</a>
    <div>{label}<h1><a href="{PRESS_PATH}">{title}</a></h1>
      <p>{excerpt}</p><a class="more" href="{PRESS_PATH}">Read More</a>
    </div>
  </article>"""


def stories():
    refresh_standalone_signups()
    posts = []
    for slug in POSTS:
        meta, body = read(f"stories/{slug}.txt")
        posts.append((slug, meta, body))
    posts.sort(key=lambda p: p[1]["date"], reverse=True)

    # Standalone articles share the listing with the generated stories.
    items = soundcheck_guide() + press_story() + """
  <article class="story"><a class="img" href="/pearl-masters"><img src="/pearl-masters/able-studio.webp" alt="The Story of the Pearl Masters"></a><div><h1><a href="/pearl-masters">THE STORY OF THE PEARL MASTERS</a></h1><p>Luke Munns prayed, saved up and bought a second-hand drum kit from a friend. Long after UNITED’s original drummer had moved on, his drums were still making Hillsong records.</p><a class="more" href="/pearl-masters">Read More</a></div></article>
  <article class="story"><a class="img" href="/white-falcon"><img src="/white-falcon/studio.webp" alt="The Story of the White Falcon"></a><div><h1><a href="/white-falcon">THE STORY OF THE WHITE FALCON</a></h1><p>Michael Guy Chislett was 17 when he bought a Gretsch White Falcon. Two decades later, Gretsch put his name on one.</p><a class="more" href="/white-falcon">Read More</a></div></article>
  <article class="story"><a class="img" href="/able"><img src="/pearl-masters/able.webp" alt="Before UNITED: The Story of Able"></a><div><h1><a href="/able">BEFORE UNITED: THE STORY OF ABLE</a></h1><p>Marty Sampson, Joel Houston, Michael Guy Chislett and Luke Munns played together in a Sydney rock band called Able. They rehearsed upstairs beside Castle Towers.</p><a class="more" href="/able">Read More</a></div></article>
  <article class="story">
    <a class="img" href="/united-logo"><img src="/assets/united-logo-story.webp" width="1500" height="1000" alt="The original UNITED logo with blue construction lines" fetchpriority="high"></a>
    <div>
      <h1><a href="/united-logo">THE STORY BEHIND THE UNITED LOGO</a></h1>
      <p>Luke Munns was only 21 when he designed the UNITED logo. Twenty-two years later, it was still appearing on new releases. Follow the logo from a garage in Castle Hill to 30 covers and the edge of space.</p>
      <a class="more" href="/united-logo">Read More</a>
    </div>
  </article>""" + "".join(f"""
  <article class="story">
    <a class="img" href="/stories/{slug}"><img src="{m['image']}" alt="{e(m['title'])}" loading="lazy"></a>
    <div>
      <h1><a href="/stories/{slug}">{e(m['title'])}</a></h1>
      <p>{e(m['excerpt'])}</p>
      <a class="more" href="/stories/{slug}">Read More</a>
    </div>
  </article>""" for slug, m, _ in posts)
    page("/stories", "STORIES — UNITED Nights", f'<section class="stories"><div class="frame">{items}\n</div></section>', "",
         og="https://unitednights.com/assets/stories-social.webp",
         theme="light")

    for i, (slug, m, body) in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        # Squarespace convention: "Previous" (left) is the newer story, "Next" (right) the older one.
        nav = ""
        if newer:
            nav += f'<a class="prev" href="/stories/{newer[0]}">{CARET_L}<span><span class="hp">Previous</span><h2>{e(newer[1]["title"])}</h2></span></a>'
        else:
            nav += f'<a class="prev" href="/united-logo">{CARET_L}<span><span class="hp">Previous</span><h2>THE STORY BEHIND THE UNITED LOGO</h2></span></a>'
        if older:
            nav += f'<a class="next" href="/stories/{older[0]}"><span><span class="hp">Next</span><h2>{e(older[1]["title"])}</h2></span>{CARET_R}</a>'
        page(f"/stories/{slug}", f"{m['title']} — UNITED Nights", f"""<article class="post"><div class="inner">
  <h1 class="title">{e(m['title'])}</h1>
  <h4>{e(m['subtitle'])}</h4>
{blocks(body)}
  <h3>UNITED STORIES</h3>
  <p>Stories from where we've been, what we're building now, and what's ahead.</p>
<link rel="stylesheet" href="/assets/story-hearts.css">
<script src="/assets/story-hearts.js" data-story="{slug}" defer></script>
</div></article>
<nav class="pager" aria-label="More stories"><div class="row">{nav}</div></nav>""", m["excerpt"], og=m["image"], theme="light", published=m["date"], author=m["author"], headline=m["title"])


def contact():
    body = f"""<section class="bleed banner banner-contact dark">
  <div class="media" aria-hidden="true"><img src="https://unitednights.com/assets/contact-banner.webp" alt=""></div><div class="shade"></div>
  <div class="frame" style="width:100%"><div class="col c-banner"><h1>CONTACT</h1><h3>Bookings, partnerships, <br>collaborations + enquiries</h3></div></div>
</section>
<section class="block"><div class="frame">
  <div class="col c-contact-head" style="margin-bottom:clamp(12px, calc(7.914px + 1.0476vw), 23px)"><h3>THE NEXT CHAPTER STARTS<br>WITH A CONVERSATION.</h3></div>
  <div class="col c-contact-form">{form("contact", "Submit", '<p>Thank you!<br><br><a href="/"><strong>HOME</strong></a></p>', message=True)}</div>
</div></section>"""
    page("/contact", "CONTACT — UNITED Nights", body, "")


def legal():
    meta, body = read("legal-disclaimer.txt")
    page("/legal-disclaimer", "LEGAL / DISCLAIMER — UNITED Nights", f"""<section class="bleed banner banner-legal dark">
  <div class="media" aria-hidden="true"><img src="https://unitednights.com/assets/legal-banner.webp" alt=""></div><div class="shade"></div>
  <div class="frame" style="width:100%"><h2 style="margin-inline:var(--pad)">LEGAL / DISCLAIMER</h2></div>
</section>
<section class="block-legal"><div class="frame"><div class="col c-legal legal">
{blocks(body, heading="h4")}
</div></div></section>""", "")


def privacy():
    meta, body = read("privacy.txt")
    page("/privacy", "PRIVACY — UNITED Nights", f"""<section class="bleed banner banner-privacy">
  <div class="media" aria-hidden="true"><img src="https://unitednights.com/assets/privacy-banner.webp" alt=""></div>
  <div class="frame" style="width:100%"><div class="col c-privacy-title"><h1>PRIVACY POLICY</h1></div></div>
</section>
<section class="block"><div class="frame"><div class="col c-centre legal">
<p><strong>{e(meta['effective'])}</strong></p>
{blocks(body, heading="h4")}
</div></div></section>""", "", theme="ink")


def notfound():
    page("/404", "Page Not Found — UNITED Nights", """<section class="post"><div class="inner">
  <h1 class="title">Page not found</h1>
  <p>We couldn't find the page you were looking for. <a href="/">Return home</a>.</p>
</div></section>""", "", theme="light")


def search_files():
    paths = ["/", "/stories", GUIDE_PATH, PRESS_PATH, "/pearl-masters", "/white-falcon", "/able", "/united-logo"] + [f"/stories/{slug}" for slug in POSTS] + ["/contact", "/legal-disclaimer", "/privacy", "/history"]
    urls = [SITE + (path if path != "/" else "/") for path in paths]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{e(url)}</loc></url>\n" for url in urls)
    xml += "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /release\n\nSitemap: https://unitednights.com/sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    home(); stories(); contact(); legal(); privacy(); notfound(); search_files()
