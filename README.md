# Soul's Vitality

Mobile-first site for the TikTok brand [@soulsvitality](https://www.tiktok.com/@soulsvitality).

GitHub Pages publishes the stamped `_site` folder from `.github/workflows/pages.yml` on every push to `main`.

Live site: https://actuallykatsu.github.io/soulsvitality/

## Swap the logo

The page reads one file:

`assets/logo.png`

Drop a replacement there (transparent PNG works best). The header and the hero both use it.

Then refresh the favicon, apple-touch icon, and share image:

```bash
python3 scripts/generate-brand-assets.py
```

That writes:

- `assets/favicon.ico`
- `assets/favicon-16.png`
- `assets/favicon-32.png`
- `assets/apple-touch-icon.png`
- `assets/og.png`
- `assets/grain.png`

## Videos

Edit `data/videos.json`.

Leave `videos` empty to show TikTok's official profile embed for `@soulsvitality`. To embed specific posts, add real video ids only (the number from `tiktok.com/@soulsvitality/video/<id>`). Do not invent ids.

```json
{
  "handle": "soulsvitality",
  "profileUrl": "https://www.tiktok.com/@soulsvitality",
  "videos": [
    { "id": "7123456789012345678", "caption": "Optional label" }
  ]
}
```

## Daily mindset

Edit `data/quotes.json`. The mindset section picks one line per local calendar day. The hero line under the logo is fixed: **For The Souls**.

## Founded line

The hero line is **EST. 2024**. It lives on the element in `index.html`:

```html
<p class="est" id="est" data-year="2024">EST. 2024</p>
```

Leave `data-year` empty to show `EST.` with no year.

## Background footage

`assets/video/` holds three Pexels clips, graded black and white, plus `CREDITS.txt` with the source URL and license for each. They rotate behind the page. The poster frame is `assets/video/poster.jpg`.

## Music

`assets/audio/summon-the-rawk.mp3`

“Summon the Rawk” by Kevin MacLeod (incompetech.com), CC BY 4.0. Credit is in the footer. See `assets/audio/CREDITS.txt`.

The amp button in the header starts the loop, keeps the volume moderate, and remembers the choice on this device. Browsers block autoplay with sound until that tap.

## Base path

Source files use `__BASE_PATH__` and `__BASE_URL__`. The Pages workflow runs `actions/configure-pages` and `scripts/stamp-base.py` so asset URLs match the project site (`/soulsvitality/`). Do not turn on “Deploy from a branch”; that would publish the unstamped source.
