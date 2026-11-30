---
name: consumer-deal-research
description: "Use when finding the cheapest all-in consumer deal."
version: 0.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Deals, Prices, Comparison, Contracts, Shopping, Research]
    category: productivity
    related_skills: [product-price-monitor, used-market-valuation, grounded-citations, research-execution]
---

# Consumer Deal Research

Find the cheapest all-in offer for a consumer product or subscription across shops and comparison portals, and deliver a ranked, cited list. This is the one-off SWEEP mode. To watch a single item over time use `product-price-monitor`; to value something the user wants to sell use `used-market-valuation`.

## When to Use

- "Find the cheapest <product>", "Black Friday deals for these five phones", "cheapest <subscription> with a contract".
- Any comparison where offers have different structures (monthly fee, one-off device price, connection fee, shipping, conditional bonus) and must be reduced to one comparable number.

## Procedure

1. **Pin the item set and the filter constraints before searching.** Exact model and variant (storage/RAM/colour) plus the constraints that actually exclude offers: network/operator, region, contract term, cancelable-monthly vs. fixed. Record them; state an assumption out loud rather than silently widening or narrowing the set. Two offers that differ in one field are not comparable.

2. **Establish the no-contract baseline first.** Get the cheapest price for the item alone from a price-comparison site. That number is the yardstick: a bundle is only good if its total over the term beats item + a comparable standalone subscription. Portals often compute exactly this and print it ("bundle vs. buying separately").

3. **Sweep the aggregators, not the shops.** Comparison portals aggregate many shops and normalise the all-in price; a shop's own configurator is one offer and usually JS-only. Pull each portal's per-item page, plus its per-network/per-provider filtered view when one exists. Prefer server-rendered pages that `web_extract` can read over single-page apps that return only a header to a headless browser.

4. **Normalise every offer to one number.** Total over the term = monthly x months + one-off item price + connection fee + shipping − documented bonuses. Bonuses are conditional (usually number porting, sometimes an SMS opt-in inside a deadline) — state the condition and give the total both with and without it.

5. **Collect per source into a file as you go**, then aggregate in code, never in your head. Regex-parse the saved page text for the offer rows instead of re-fetching; when `web_extract` truncates a long page it writes the full text to a path in its footer — read that file. Verify the count of items/offers collected against what was asked before answering.

6. **Deliver one line per item**: the cheapest total, the offer it comes from, and where. Add a runner-up or a "best alternative for the secondary preference" only when the user named one (speed, term, volume). Sort in the order asked. When the user wants a document, write a file; for a screen-reader user, plain text with no markdown decoration.

## Always-On Rules

- **Compare like with like.** Same variant, same term, same network. Flag any offer that differs instead of folding it into the ranking.
- **A tariff's speed cap is part of the offer.** "Up to X Mbit/s" is the tariff's throttle, not the network's capability, and it is a real difference between two otherwise identical offers. Carry it into the comparison.
- **Give both price bases when the portal prints both.** The portal's "effective price" subtracts the item's market value; your total is what the user actually pays. Never present one as the other.
- **Label grey-market and import listings.** Marketplace/foreign-seller prices are not domestic retail with warranty; mark them so the user is not comparing unlike goods.
- **State coverage limits.** Comparison portals are affiliate-funded and cover a subset of shops. Say "cheapest found", not "cheapest available", and name the portals you swept.
- **Prove absence with several independent sources.** To claim "no offer exists for model X", check the brand/model index pages of more than one aggregator plus a shop's own product index. Consistent omission across independent lists is evidence; a single 404 is not.
- **Report how long the offer lasts, not only what it costs.** The shop page usually prints only "solange der Vorrat reicht" with no end date; the binding date lives in the action terms — the provider's promo window, the tariff's "Abschlüsse bis <date>, danach gilt das Standardvolumen" clause, and the retailer's per-deal "max. bis <date>" shown on a deal aggregator. An item sold with no contract is an ongoing product: state "no end date" instead of inventing one.

## Pitfalls

- **Marketing discount is not the best price.** "Up to X % off" compares to RRP, not to the competing offer. Rank by computed total.
- **A low monthly rate hides the item payment.** Only the total over the term is comparable; a 39 EUR month can cost more than a 60 EUR month with a smaller one-off.
- **Discounter brands are not their parent network.** Verify which network a sub-brand actually uses before filtering by it; the same brand can appear on different networks in different tariffs.
- **Portals disagree on the same tariff's included volume.** Report the discrepancy rather than silently picking one.
- **An unknown product URL that redirects to a brand index showing "0 products" is absence evidence**, not a broken page — record it as a check, do not retry the URL.
- **Do not stop at the first portal.** A model present on one aggregator and absent on two others is a real signal; a model present everywhere still needs its cheapest total compared across all of them.
- **A regional SKU is a different product, not a cheaper copy.** A China-market phone ships without Google services (hence no Play Store and no preinstalled screen reader), usually without eSIM, with warranty only in its country of purchase, and with the hardest bootloader to unlock. Evaluate and label it as a different item instead of ranking it against the domestic model — see `references/android-device-variants-and-roms.md`.
- **Platform facts are volatile — read the source, do not assert from memory.** A ROM's device list, a brand's current unlock policy, and which variant has eSIM change between model years; check the project's own device wiki and the vendor's policy page before stating them. A confident wrong fact here costs the user real money.

## Verification

- [ ] Item set and filter constraints recorded; every price comparable under them.
- [ ] No-contract baseline fetched.
- [ ] Every offer reduced to a term total, with conditional bonuses marked.
- [ ] Absence claims backed by two or more independent sources.
- [ ] Deliverable sorted as asked, one line per item, coverage limits stated.

## References

- `references/german-mobile-contracts.md` — German mobile-contract market: network/brand map incl. discount brands (D1/D2/o2), speed caps per provider, how to find a deal's expiry, a SIM-only (ohne Handy) tariff cheatsheet, which portal carries which models, and the parseable row format of the simdealz offer listing.
- `references/android-device-variants-and-roms.md` — when a phone purchase turns on the variant or on de-Googling: China-SKU vs global/EEA differences, bootloader-unlock policy per brand, GrapheneOS/LineageOS//e/OS device support, why custom ROMs hurt vendor audio/camera, and what the EU RED cybersecurity rules do and do not require.
