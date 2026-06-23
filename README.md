# Nobody Tells the Story — demo site

A small, hand-built **static** demo website for a client proposal. Its job is to make
one idea land in ten seconds: *this does not feel like an online store — it feels like
you are reading the stories of the people who make things.*

**The maker is the hero, not the product.** Story first, product second, always.

## Live URL
**https://roguecoachteams-bot.github.io/nobody-tells-the-story/**

## What's inside
- `index.html` — home (story-led hero, editorial maker cards, "the hands behind the
  handmade", the 50%-to-the-maker promise).
- `makers/` — four artisan profiles, each set like a magazine article.
- `about.html` — why this exists.
- `assets/css/style.css` — hand-written CSS design system (no framework).
- `assets/js/main.js` — tiny vanilla JS (nav on scroll, mobile menu, scroll reveals).
- `assets/images/` — optimized photos + `CREDITS.json` (attribution for each image).

## Tech
Plain HTML + CSS + a little vanilla JS. No framework, no build step. Relative paths
throughout, so it runs from any sub-path on GitHub Pages. Fonts: Fraunces (display) +
Inter (body).

## A note on the photography
All photos here are **license-safe placeholders** sourced from Openverse
(commercial-use Creative Commons; see `assets/images/CREDITS.json` for per-image
attribution). **Production will use the makers' own photographs.**

## Re-fetch images (optional)
`python fetch_images.py` re-sources and re-optimizes the placeholder photos.

## Deploy (GitHub Pages)
Static — push to the default branch and enable Pages → Deploy from branch → root.
