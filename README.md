# Birthday perks: Singapore & Malaysia

A single-page website listing birthday freebies and discounts in **Singapore** and **Malaysia**: free drinks, cakes, buffets, attraction entry, retail vouchers, bank and hotel perks. Each perk is shown as a coupon with how to claim it, the catch, the validity window and links to its sources.

**Live site:** https://birthdaylah.com

- Singapore: https://birthdaylah.com/ (79 perks, last checked 1 Jan 2027)
- Malaysia: https://birthdaylah.com/my (74 perks, last checked 1 Jan 2027)

## Features

- **Country switch** in the hero, also selectable by address: `/` is Singapore and `/my` is Malaysia. The Worker serves `/my` as the same page with Malaysia titles, description and canonical link (HTMLRewriter in `src/worker.js`), so search engines index it separately. Older `#sg` / `#my` links still work.
- **Category filter** (cafés, desserts, fast food, restaurants, attractions, retail, beauty, banks, hotels) and free-text search.
- **Toggles** for "Free to join", "No min spend" and "Recently confirmed".
- **Sign-up timing** tag on each coupon, plus a "Sign-up" filter: Any timing / Can still join this month (includes no sign-up needed) / No sign-up needed / Must join ahead. Useful because some programmes only give the perk if you joined before your birthday month.
- Your last country, category, search, toggles and sign-up filter are remembered in `localStorage` (key `sgbday`).
- **Sharing**: each coupon has a Share button that opens the phone's share sheet (or copies the text and link on desktop). The link is `/#<perk>` or `/my#<perk>`, e.g. `/#swensen-s` (older `#sg/<perk>` links still work, and the address bar keeps the perk while it is shown) (the perk part is the brand name lowercased with non-alphanumerics turned into `-`). Opening it shows only that perk, with its pins on the map. A "Share this site" button sits next to the country switch.
- **Link previews**: Open Graph tags plus `public/og.png` (1200×630) so links preview nicely in WhatsApp and other chats.
- **Plan my birthday**: a button in the hero (or `/#plan`, `/my#plan`) opens a checklist. Pick your birthday month and country and perks are grouped into: sign up before the deadline (`u: "ahead"`), sign up early to be safe (no `u`), join any time (`u: "now"`) and no sign-up (`u: "none"`). Deadlines default to the day before the month starts; a lead time in `ul` like "30+ days before your birthday month" or "2+ weeks before" moves it earlier. Ticks, month and filters are kept in `localStorage` (key `sgbday-me`). "Add reminder to calendar" downloads an `.ics` event a week before the earliest deadline.
- **My list**: a heart on each coupon saves it (per country, `localStorage` key `sgbday-me`); the "♥ My list" chip shows only saved perks, and the planner can filter to them.
- **Report an issue**: each coupon has a link that opens a short form (what's wrong + optional note, no sign-in). It posts to `/api/report` on the Worker (`src/worker.js`), which checks Cloudflare Turnstile, rate-limits per IP (5/min) and opens a GitHub issue with a fine-grained token. Until the Worker is configured (see below), the link falls back to a prefilled GitHub issue form (`.github/ISSUE_TEMPLATE/perk-report.yml`).
- **Suggest a perk**: a "Know a birthday perk we're missing?" box under the list (and a button in the no-results message) opens a no-sign-in form: country, category, store, perk, how to claim, catch, source link, notes. It posts to `/api/suggest`, which uses the same Turnstile check, rate limit and token as reports, and opens a GitHub issue labelled `perk-suggestion` with a draft data line to paste into `D_SG` / `D_MY` after checking. It warns if the store is already listed and offers Report an issue instead. Shown only when the report settings are configured.
- No build step, no dependencies: everything (HTML, CSS, JS and data) lives in `public/index.html`; `src/worker.js` only handles `/api/report`.

## Repository layout

```
public/index.html   the whole site, including the perk data
public/og.png       link preview image for WhatsApp etc.
wrangler.jsonc      Cloudflare Worker config (serves ./public as static assets)
```

## Data structure

The data sits in `<script>` constants inside `public/index.html`.

| Constant | What it holds |
| --- | --- |
| `C` | Category key → display label, e.g. `drink: "Cafés & drinks"` |
| `S_SG`, `S_MY` | Sources: key → `[label, url]`. The label includes the month the source was last updated, e.g. `ms: ["MoneySmart, Nov 2026", "https://..."]` |
| `D_SG`, `D_MY` | Arrays of perks (one object per coupon, see below) |
| `CC` | Per-country config: `{S, D, h1, checked, ph, tips, foot}` (sources, data, headline, "last checked" text, search placeholder, tips HTML, footer text) |

Each perk in `D_SG` / `D_MY` looks like:

```js
{b:"Starbucks",            // brand
 u:"ahead",                // sign-up timing (optional, see below)
 ul:"Birth date on account before the month starts", // lead-time note (optional)
 c:"drink",                // category key from C
 p:"Free cake slice ...",  // the perk
 h:"Starbucks Rewards ...",// how to claim
 k:"Drink purchase ...",   // the catch
 w:"Birthday month",       // when it's valid
 f:1,                      // 1 = free to join, 0 = fee, top-up or eligibility rule
 n:0,                      // 1 = no minimum spend, 0 = purchase needed
 ok:1,                     // 1 = "Recently confirmed", 0 = "Check first"
 s:["ml","ms"]}            // source keys from S_SG / S_MY
```

### Sign-up timing (`u`, `ul`)

| `u` | Tag shown | Meaning |
| --- | --- | --- |
| `"none"` | No sign-up needed | Just show ID on the day |
| `"now"` | Can still join this month | Joining during the birthday month still gets the perk |
| `"ahead"` | Must join ahead | Must be a member (or have the birth date on file) before the month; `ul` says how far ahead |
| *(missing)* | Sign-up timing not stated | Sources don't say |

The "Can still join this month" filter shows both `"now"` and `"none"` perks. The filter value is saved as `fU` in localStorage.

### "Recently confirmed" vs "Check first"

- **Recently confirmed** (`ok:1`): a brand page or at least one roundup updated in **late October 2026 or later** lists the perk with details.
- **Check first** (`ok:0`): the only sources are older, thin or disagree with each other. Malaysian banks, hotels and beauty perks lean mostly on a single aggregator, so most are marked "Check first".

### Updating a perk

1. Edit or add the object in `D_SG` / `D_MY`.
2. If it uses a new source, add it to `S_SG` / `S_MY` with the month it was last updated in the label.
3. Set `ok` and `u` (plus `ul` if there is a lead time) using the rules above, and update the `checked` date in `CC` if you re-checked the whole list.

## Keeping the data fresh

- **Weekly link check** (`.github/workflows/check-links.yml`, Mondays 09:17 SGT, also on PRs that touch the site): `scripts/freshness/check_links.py` opens every source in `S_SG` / `S_MY`. Dead links (404/410, missing domain, redirect to a home page) open or update an issue labelled `dead-links`; it closes itself once all links work. Sites that block bots are reported as "could not check" and don't fail the run. Run it locally with `python3 scripts/freshness/check_links.py`.
- **Monthly re-check** (1st of each month, Singapore time): a scheduled Claude task follows `scripts/freshness/MONTHLY.md` to re-verify every perk against current sources, update changed perks, remove ended ones, refresh "Recently confirmed" / "Check first", and open a PR titled `Monthly data re-check: <Month YYYY>` with a summary. Nothing goes live until the PR is merged.

## Deploying

The site is a Cloudflare Worker named `birthday` with static assets, deployed with [Wrangler](https://developers.cloudflare.com/workers/wrangler/).

```sh
npx wrangler login     # first time only
npx wrangler deploy    # uploads ./public and publishes to birthday.<account>.workers.dev
```

The custom domain `birthdaylah.com` (bought on Cloudflare Registrar) is attached to the Worker under **Workers & Pages → birthday → Settings → Domains & Routes**. The old `birthday.hungryalia.workers.dev` address still works.

To preview locally:

```sh
npx wrangler dev       # or just open public/index.html in a browser
```

## Map pins

Outlet locations come from OpenStreetMap via the Overpass API. To refresh them: run `bash scripts/osm/fetch.sh` (writes `osm-sg.json` and `osm-my.json`), then `python3 scripts/osm/build.py sg scripts/osm/osm-sg.json` (and `my`) to produce `P_sg.json` / `P_my.json`, and paste those into the `P_SG` / `P_MY` objects in `public/index.html`. Brand matching rules live in `match.json` and `build.py`.

## Report form setup

The report form needs four settings on the `birthday` Worker. Until all four exist, cards fall back to the GitHub issue link.

| Name | Kind | Where |
| --- | --- | --- |
| `GITHUB_REPO` | var | `wrangler.jsonc` (already `aliaabdulaziz/birthday`) |
| `TURNSTILE_SITEKEY` | var (public) | `wrangler.jsonc`, both top level and `previews.vars` |
| `TURNSTILE_SECRET` | secret | Cloudflare dashboard > Workers & Pages > birthday > Settings > Variables and secrets |
| `GITHUB_TOKEN` | secret | same place; a fine-grained token with **Issues: Read and write** on this repo only |

Add the two secrets under both **Production** and **Previews Base** if you want to test on PR previews (Previews Base only applies to previews created afterwards). The Turnstile widget (site key in `wrangler.jsonc`) needs the hostnames `birthdaylah.com`, `www.birthdaylah.com` and `hungryalia.workers.dev` (the last covers PR previews).

## Site plumbing

- `public/_headers` sets security headers (HSTS, CSP, nosniff, Referrer-Policy, Permissions-Policy, no framing) on static files; `src/worker.js` sets the same ones on `/my` and `/api/*`. If you add a new outside script, font, image or iframe host, add it to the CSP in both places.
- `www.birthdaylah.com` sends visitors to `birthdaylah.com` with a small script at the top of `index.html` and is marked `noindex`. For a server-side 301, add a Cloudflare Redirect Rule (www to apex).
- Leaflet loads from unpkg only when the map box comes near the screen (or not at all while the map is hidden), so the list shows first.
- `favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `robots.txt` and `sitemap.xml` are in `public/`.
