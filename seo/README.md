# Church of Love SEO pages

Static pages that give Google something to index in English and Spanish.

## Deploy

1. Run `python3 build.py`. It writes `out/` and fails loudly if a link, hreflang pair or title is wrong.
2. Copy everything in `out/` into the site's `dist/`. `index.html` and `sitemap.xml` replace the current ones; the rest are new files.
3. Check that `/rosary` and `/es` open on the live site. Pages are written as `rosary.html`, the same way `chapel.html` is served at `/chapel`. `/pricing` is routed some other way, so if a new page returns 404, add its route wherever `/pricing` is registered.

`out/index.html` is the live homepage (saved 2026-12-09 as `base/index.html`) with a new `<head>` and footer links. If the homepage has changed since, save the new one over `base/index.html` and rebuild.

## What is in it

- `/` and `/es`: homepage with search-friendly title, hreflang, share tags and structured data.
- Light a candle, rosary, Father Gabriel and examination of conscience, each in English and Spanish.
- Rosary pages for each weekday in both languages.
- Spanish pages set `chapel-language` to `es`, so the chapel opens in Spanish.

## Analytics

Every page posts `{action:"page_step", event:"page_view"|"enter_click", page, lang, referrer, source}` to `/api/chapel`. There is no visitor id, and nothing is sent if the visitor declined analytics in the chapel. The server has to accept the new `page_step` action; until it does, the request fails silently.

## Add a page

Append one entry to `PAGES` in `build.py` with an `en` and an `es` version, then rebuild.

## Preview

`python3 serve.py 8917` and open http://localhost:8917/es.

## Not in this folder

- Point `www.churchoflove.app` at the site and make `http` redirect with a 301.
- Verify the domain in Google Search Console and Bing Webmaster Tools, then submit `/sitemap.xml`.
