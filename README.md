# Birthday perks: Singapore & Malaysia

A single-page website listing birthday freebies and discounts in **Singapore** and **Malaysia**: free drinks, cakes, buffets, attraction entry, retail vouchers, bank and hotel perks. Each perk is shown as a coupon with how to claim it, the catch, the validity window and links to its sources.

**Live site:** https://birthday.hungryalia.workers.dev

- Singapore: https://birthday.hungryalia.workers.dev/#sg (73 perks, last checked 11 Dec 2026)
- Malaysia: https://birthday.hungryalia.workers.dev/#my (71 perks, last checked 12 Dec 2026)

## Features

- **Country switch** in the hero, also selectable with the `#sg` / `#my` URL hash.
- **Category filter** (cafés, desserts, fast food, restaurants, attractions, retail, beauty, banks, hotels) and free-text search.
- **Toggles** for "Free to join", "No min spend" and "Recently confirmed".
- Your last country, category, search and toggles are remembered in `localStorage` (key `sgbday`).
- No build step, no dependencies: everything (HTML, CSS, JS and data) lives in `public/index.html`.

## Repository layout

```
public/index.html   the whole site, including the perk data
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

### "Recently confirmed" vs "Check first"

- **Recently confirmed** (`ok:1`): a brand page or at least one roundup updated **October 2026 or later** lists the perk with details.
- **Check first** (`ok:0`): the only sources are older, thin or disagree with each other. Malaysian banks, hotels and beauty perks lean mostly on a single aggregator, so most are marked "Check first".

### Updating a perk

1. Edit or add the object in `D_SG` / `D_MY`.
2. If it uses a new source, add it to `S_SG` / `S_MY` with the month it was last updated in the label.
3. Set `ok` using the rule above, and update the `checked` date in `CC` if you re-checked the whole list.

## Deploying

The site is a Cloudflare Worker named `birthday` with static assets, deployed with [Wrangler](https://developers.cloudflare.com/workers/wrangler/).

```sh
npx wrangler login     # first time only
npx wrangler deploy    # uploads ./public and publishes to birthday.<account>.workers.dev
```

To preview locally:

```sh
npx wrangler dev       # or just open public/index.html in a browser
```
