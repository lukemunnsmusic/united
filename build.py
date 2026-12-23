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

# Search metadata for the public pages. /history is authored separately.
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
  "/united-logo": {
    "title": "The UNITED Logo: Who Designed It and Every Album Cover",
    "description": "The complete record of the Hillsong UNITED logo: designed by original drummer Luke Munns in 2002, how it was made, and the album covers that carried it since."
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


NAV = [("HOME", "/"), ("STORIES", "/stories"), ("GAME", "https://game.unitednights.com/"), ("CONTACT", "/contact")]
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
            f'<meta name="robots" content="{"noindex,follow" if path in ("/404", "/united-logo") else "index,follow"}">']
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
{soundcheck_css}</head>
<body class="{body_class}">
{early_iframe}<header class="site-head">
  <div class="row">
    <a class="logo" href="/" aria-label="UNITED Nights home"><img src="{HEAD_LOGO}" alt="UNITED Nights" width="210" height="42"></a>
    <nav aria-label="Site">{nav}<a class="ig" href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{IG_SVG}</a></nav>
    <button class="burger" aria-label="Open menu" aria-expanded="false"><span></span><span></span></button>
  </div>
</header>
<div class="menu-panel" aria-label="Menu">{mnav}<a class="ig" href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{IG_SVG}</a></div>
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
    <p class="links"><a href="/privacy">Privacy</a> | <a href="/legal-disclaimer">Legal</a> | <a href="/contact">Contact</a> | <a href="{IG}">Instagram</a></p>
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


def stories():
    posts = []
    for slug in POSTS:
        meta, body = read(f"stories/{slug}.txt")
        posts.append((slug, meta, body))
    posts.sort(key=lambda p: p[1]["date"], reverse=True)

    items = "".join(f"""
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
        if older:
            nav += f'<a class="next" href="/stories/{older[0]}"><span><span class="hp">Next</span><h2>{e(older[1]["title"])}</h2></span>{CARET_R}</a>'
        page(f"/stories/{slug}", f"{m['title']} — UNITED Nights", f"""<article class="post"><div class="inner">
  <h1 class="title">{e(m['title'])}</h1>
  <h4>{e(m['subtitle'])}</h4>
{blocks(body)}
  <h3>UNITED STORIES</h3>
  <p>Stories from where we've been, what we're building now, and what's ahead.</p>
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


def logo():
    """The UNITED logo record. Facts live in content/united-logo.json; covers in assets/logo/."""
    d = json.loads((ROOT / "content/united-logo.json").read_text())
    n = sum(len(x["items"]) for x in d["eras"])
    card = lambda i: f'''<article><img src="/assets/logo/{i[0]}.webp" srcset="/assets/logo/{i[0]}-560.webp 560w, /assets/logo/{i[0]}.webp 992w" sizes="(max-width:540px) 46vw, 30vw" alt="{e(i[1])} ({i[2]}) cover showing the UNITED logo" width="992" height="992" loading="lazy">
<h4>{e(i[1])}</h4><p class="y">{i[2]}, {e(i[3])}</p><p>{e(i[4], quote=False)}</p>{f'<p class="c">{e(i[5])}</p>' if i[5] else ''}{f'<p class="k">{e(i[6])}</p>' if i[6] else ''}</article>'''
    eras = "".join(f'''<section class="lg-era"><header><h3>{e(x["name"])}<span>{x["years"]}</span></h3><p>{e(x["text"], quote=False)}</p></header><div class="lg-grid">{"".join(map(card, x["items"]))}</div></section>''' for x in d["eras"])
    before = "".join(f'''<div><img src="/assets/logo/before-{a}.webp" srcset="/assets/logo/before-{a}-560.webp 560w, /assets/logo/before-{a}.webp 992w" sizes="30vw" alt="United Live, {b} ({c}) cover, before the UNITED logo" width="992" height="992" loading="lazy"><p><strong>{b}</strong><br>{c}{k}</p></div>''' for a, b, c, k in [("everyday", "Everyday", "1999", ""), ("best-friend", "Best Friend", "2000", ""), ("king-of-majesty", "King of Majesty", "2001", "")])
    faq = "".join(f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in d["faq"])
    src = "".join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for t, u in d["sources"])
    schema = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "VisualArtwork", "@id": SITE + "/united-logo#logo", "name": "UNITED logo", "alternateName": ["Hillsong UNITED logo", "UNITED logotype"], "artform": "Logotype", "dateCreated": "2002", "locationCreated": {"@type": "Place", "name": "Castle Hill, Sydney, Australia"}, "creator": {"@type": "Person", "name": "Luke Munns", "url": "https://lukemunnsmusic.com/"}, "image": SITE + "/assets/united-logo-story.webp", "url": SITE + "/united-logo"},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]}]}, ensure_ascii=False).replace("</", "<\\/")
    page("/united-logo", "The UNITED Logo", f'''<link rel="stylesheet" href="/assets/united-logo.css">
<script type="application/ld+json">{schema}</script>
<section class="lg-hero"><img src="/assets/united-wordmark-white.png" alt="The UNITED logo" width="1000" height="200"></section>
<section class="lg-title"><h1>The complete record of the UNITED logo</h1><p>Who made it, how it was made and the covers that carried it, from 2002 to 2024.</p></section>
<section class="lg-facts"><dl><div><dt>year Luke Munns created it, aged 22</dt><dd>2002</dd></div><div><dt>covers shown on this page</dt><dd>{n}</dd></div><div><dt>of those albums reached No. 1 on Billboard's Top Christian Albums</dt><dd>7</dd></div><div><dt>weeks Oceans spent at No. 1, a record at the time</dt><dd>61</dd></div><div><dt>feet high, on the edge of space</dt><dd>95,000</dd></div></dl></section>
<section class="lg-sec"><h2>The facts</h2><table class="lg-key"><tbody>
<tr><th scope="row">Designer</th><td>Luke Munns, founding member and original drummer of Hillsong UNITED</td></tr>
<tr><th scope="row">Created</th><td>2002, at ‘elevensenses’ in a garage office in Castle Hill, Sydney</td></tr>
<tr><th scope="row">Made with</th><td>Black Sharpie, ruler, protractor, scissors and spray paint, then scanned and refined digitally in Photoshop on a Sony Vaio laptop</td></tr>
<tr><th scope="row">First release</th><td>To the Ends of the Earth, November 2002</td></tr>
<tr><th scope="row">Replaced</th><td>Three different United Live logos, used from 1999 to 2001</td></tr>
<tr><th scope="row">Today</th><td>Part of UNITED Nights, an independent project led by Munns</td></tr></tbody></table></section>
<section class="lg-sec"><h2>How it was made</h2><div class="lg-text">
<p>Before it was on stages and album covers all around the world, the UNITED logo was birthed in a pile of papers on a garage floor in Sydney.</p>
<p>By 2002 the group had released three albums under the name ‘United Live’, each with a different stylisation. Munns, who had studied graphic design in high school and been working as a graphic designer since 1997, worked with other designers on the covers for Best Friend and King of Majesty. But he wasn’t free to change ‘United Live’ or design a logo of his own.</p>
<p>He felt that none of the three fully represented the band or the young people it was called to reach. To the Ends of the Earth was the first release where he had the freedom to design the logo on his own.</p>
<p>He had grown up around surf, skate and ski brands such as Billabong, Volcom and Vans, and admired simple iconic wordmarks like Sony and Chanel that had lasted for decades and transcended trends. He wanted UNITED to have something just as strong.</p></div>
<div class="lg-before">{before}</div>
<div class="lg-text"><p>His first decision was to drop the word "Live". That left one word and six letters.</p>
<p>Over several weeks he drew the letters by hand, cut them out, arranged them, glued them and drew them again. He checked angles with a protractor and tested shapes with handmade stencils and spray paint. Each version was scanned, printed, marked up and reworked before he refined the final artwork in Photoshop on his own Sony Vaio laptop.</p>
<p>The letters were set close together to reflect the meaning of the word. The heavy, even strokes were made to feel young and loud, and small imperfections were kept so it felt unique.</p>
<p>It was also on the front of Munns’ kick drum for the ‘To the Ends of the Earth’ and ‘More Than Life’ live videos.</p></div>
<figure class="lg-photo"><img src="/assets/united-logo-kick-drum.webp" srcset="/assets/united-logo-kick-drum-900.webp 900w, /assets/united-logo-kick-drum.webp 1500w" sizes="(max-width:720px) 94vw, 676px" alt="The UNITED logo stencilled in red spray paint on Luke Munns's original white kick drum skin" width="1500" height="1311" loading="lazy"><figcaption>The original kick drum skin, sprayed by Luke Munns with a handmade stencil of the new logo. It was later found in a storeroom and returned to him.</figcaption></figure>
<figure class="lg-detail"><img src="/assets/united-logo-details.webp" alt="The UNITED logo with notes pointing out the squared-off curves, N diagonal, lined-up bars, tight spacing and even thickness" width="1500" height="900" loading="lazy"></figure>
<div class="lg-text"><p>When a professional logo designer re-created the logo years later, it took more than 33 separate design decisions to get close to the original.</p>
<p>Producer and drummer Paul Mabury has called Munns “one of the big brains behind United initially, not only with music but the brand”.</p>
<p>"It was wild to see the logo I created in my garage in Castle Hill having this huge journey all over the world," Munns said.</p></div></section>
<section class="lg-sec"><h2>Every cover, 2002 to 2024</h2><div class="lg-text"><p>Band line-ups changed, singers changed and the music moved from youth-group rock to stadium worship to electronic indie pop. The UNITED logo is the one thing on every cover below.</p><p><strong>“Different people came and went. The sound changed. The logo stayed.”</strong></p></div>{eras}</section>
<section class="lg-sec"><h2>Beyond the covers</h2><div class="lg-text"><p>On later releases, Joel Houston, Glenn Stewart, Jay Argaet, Nathan Johnson from Blacklist and others took Munns’ original file and used it in new ways.</p>
<p>The logo was also carried on tours, stage screens, posters, billboards, music videos and merchandise around the world, including The People Tour, which was recorded at Madison Square Garden and released in 2021.</p>
<p>By 2020 the band had won 11 GMA Dove Awards. At the 2016 Billboard Music Awards, it was named Top Christian Artist and Oceans was named Top Christian Song.</p></div>
<figure class="lg-photo"><img src="/assets/united-logo-oceans-plaque.webp" srcset="/assets/united-logo-oceans-plaque-900.webp 900w, /assets/united-logo-oceans-plaque.webp 1500w" sizes="(max-width:720px) 94vw, 676px" alt="A framed RIAA multi-platinum plaque for Oceans (Where Feet May Fail) with the UNITED logo across the top" width="1500" height="1080" loading="lazy"><figcaption>The logo on an RIAA multi-platinum plaque for Oceans (Where Feet May Fail), marking two million US single sales and presented to MultiTracks.</figcaption></figure>
<figure class="lg-photo lg-video"><iframe src="https://www.youtube.com/embed/K2p5NUk8ZnQ?rel=0" title="UNITED: Empires album cover space launch" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe><figcaption>In March 2015, the Empires album cover, logo included, was launched to around 95,000 feet. Video: Hillsong UNITED on YouTube.</figcaption></figure></section>
<section class="lg-sec"><h2>The logo lives on</h2><div class="lg-text"><p>Today, in 2026, the logo has become part of UNITED Nights, an independent worship project led by Munns that begins a new chapter in 2027.</p>
<p>"There'll be new people, new songs, new sounds, new worship nights, under the banner of UNITED Nights, but using that same logo that I created when I was 22," he said.</p>
<p><a href="/stories/why-united-nights">Why UNITED Nights?</a></p></div></section>
<section class="lg-sec lg-faq"><h2>Questions people ask</h2><div class="lg-text">{faq}</div></section>
<section class="lg-sec lg-src"><h2>Sources</h2><div class="lg-text"><p>The story of how the logo was made, and how it was used on each release, comes from Luke Munns. Quotes are from his interview on the More Cowbell Please podcast with Ainslie Grosser. Chart positions, certifications, awards and artwork credits are from:</p><ul>{src}</ul>
<p>Designed one of these covers, or know of a cover, credit or photo we've missed? <a href="/contact">Tell us</a>.</p>
<h3>Disclaimer</h3>
<p>Album covers are shown for historical and biographical purposes and remain the property of their respective owners. UNITED Nights is independent and not affiliated with Hillsong. <a href="/legal-disclaimer">Full legal disclaimer</a>.</p></div></section>''', og=SITE + "/assets/united-logo-story.webp")


def notfound():
    page("/404", "Page Not Found — UNITED Nights", """<section class="post"><div class="inner">
  <h1 class="title">Page not found</h1>
  <p>We couldn't find the page you were looking for. <a href="/">Return home</a>.</p>
</div></section>""", "", theme="light")


def search_files():
    paths = ["/", "/stories"] + [f"/stories/{slug}" for slug in POSTS] + ["/contact", "/legal-disclaimer", "/privacy", "/history"]
    urls = [SITE + (path if path != "/" else "/") for path in paths]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{e(url)}</loc></url>\n" for url in urls)
    xml += "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /release\n\nSitemap: https://unitednights.com/sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    home(); stories(); contact(); legal(); privacy(); logo(); notfound(); search_files()
