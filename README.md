# UNITED Nights website

Static site for unitednights.com, replacing Squarespace.

- `index.html`: Home page. `/history` serves UNITED: The Story. Site assets and font are managed by the current site build.
- No build step. Any static host serves this folder as-is.

Status: deployed on Vercel (project `united`). history.unitednights.com is live; unitednights.com itself still points to Squarespace until the planned cutover. Changes go through a pull request reviewed by Jason before merge.

## Site structure (rebuild of the Squarespace site)

- `/` home, `/stories` and each story, `/contact`, `/legal-disclaimer`, `/privacy`, `/history` (UNITED: The Story).
- Same URLs as Squarespace, so existing links keep working. `/contact-2` (unused demo page) and `/home` redirect.
- history.unitednights.com redirects `/` to `/history` (see `vercel.json`). A rewrite cannot do this: Vercel serves the root index.html before it applies rewrites.
- To edit text: change the file in `content/`, run `python3 build.py`, commit the result. A new story is a new file in `content/stories/` plus its name in `POSTS` in `build.py`.
- Forms: post to the Hub (lmm-hub `/api/united/website-form`): each submission becomes a UNITED contact in the Hub, mirrors to the UNITED Google Sheet and emails hello@unitednights.com. `FORM_ENDPOINT` in `assets/site.js` points at the live Hub endpoint. Email notifications require Luke's three Resend settings in Vercel.
- Font: Aktiv Grotesk loads from Luke's Adobe Fonts web project (`ADOBE_KIT` in `build.py`). Never add font files to this public repo.
- Images still load from Squarespace's image server; copy them into this repo before Squarespace is cancelled.

## UNITED Soundcheck game (`game/`)

Source for game.unitednights.com, a single self-contained page (`game/index.html`) plus its share image, icons, robots.txt and sitemap.xml. No build step.

- Built in Codex on 15 Dec 2026 and deployed to its own Vercel project (prj_jXJ8LNoYt2Y2mcEDnmfHJfXETOg0, domain game.unitednights.com). This folder is the version-controlled copy; the first commit matches the live site byte for byte.
- The `united-soundcheck` Vercel project is linked to this repo with Root Directory `game`, so merging to `main` deploys the game. It only rebuilds when files in `game/` change.
- On unitednights.com, `/game` redirects to game.unitednights.com (see `vercel.json`), so the main site never serves a second copy.
- Changes go through a pull request, the same as the rest of the site.
