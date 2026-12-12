# Monthly data re-check

A scheduled Claude task runs this on the 1st of every month (Singapore time). It can also be done by hand.
The goal is one pull request per month, named `Monthly data re-check: <Month YYYY>`, that the owner reviews and merges. Merging deploys the site.

## Steps

1. **Start from fresh `main`** on a new branch `data/recheck-YYYY-MM`. Never touch other open PRs.
2. **Links.** Open every source in `S_SG` and `S_MY` (`public/index.html`). Also read the latest
   issue labelled `dead-links`, if any, and the latest run of the "Check source links" workflow.
   For each dead or moved source, find its replacement (the same publisher's newer article, or the brand's own page).
3. **Newer roundups.** Search for birthday perk roundups published since the `checked` date in `CC`, e.g.
   "birthday freebies Singapore <month year>", "birthday promotions Malaysia <month year>",
   sites like MoneySmart, TheSmartLocal, MissLobang, ConfirmGood, EverydayOnSales, BirthdayPerks.my, RinggitPlus.
   Prefer brand pages where a perk looks changed.
4. **Each perk** in `D_SG` / `D_MY`:
   - **Changed** (different item, spend, window, tier or sign-up rule): update `p`, `h`, `k`, `w`, `f`, `n`, `u`, `ul`.
   - **Ended** (brand page or two current roundups say it stopped, or the brand closed): remove it.
     Only remove on clear evidence; if just unsure, set `ok:0`.
   - **Still listed** in a source updated within the last ~2 months: `ok:1` and add/refresh that source.
   - **No source newer than ~2 months**: `ok:0` ("Check first").
5. **New perks** (optional, at most ~5 per country per month): add only well-known chains that a current roundup lists with details.
6. **Sources.** Update each label's month (e.g. `"MoneySmart, Jan 2027"`) only after checking that page's own update date.
   Remove source keys nobody uses.
7. **Dates and counts.** Set `checked` in `CC` for each country to the run date ("Last checked 1 January 2027.")
   and update the perk counts and dates in `README.md`. Keep `P_SG` / `P_MY` (map pins) untouched unless a brand is removed.
8. **Sanity check.** `node -e` or a quick parse to make sure the `<script>` still runs, and run
   `python3 scripts/freshness/check_links.py` if the network allows.
9. **Pull request** with a short summary at the top: counts of changed / ended / added / now "Check first",
   then a table per country: brand, what changed, evidence link. List anything you weren't sure about under "Needs a human look".
   If nothing changed beyond dates, still open the PR so the "Last checked" date moves, and say so.

Do not merge. The owner merges after review.
