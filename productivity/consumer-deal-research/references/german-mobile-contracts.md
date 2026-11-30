# German Mobile Contracts (D1 / D2 / o2)

Domain notes for comparing phone-with-contract bundles and SIM-only tariffs in the German market.

## Network is not brand

Filter by NETWORK first, then list the brands that ride on it.

- **D1 / Telekom network:** Telekom, congstar, freenet (Magenta Mobil, Allnet Flat), klarmobil, fraenk, HIGH Mobile, and the Telekom prepaid/eSIM brands ja! mobil, Penny Mobil, NORMA Connect, Kaufland mobil, EDEKA smart.
- **D2 / Vodafone network:** Vodafone, otelo, allmobil, sparSIM, SIMon mobile.
- **o2 / Telefonica network:** o2 and most prepaid brands, including Lebara.

Selling a device direct is separate from the network: the Telekom shop itself carries only a handful of models, so a "Telekom-Netz" bundle for other models comes from freenet/congstar/klarmobil, not from telekom.de. Do not conclude "no Telekom offer" from the Telekom shop alone.

Check a discounter's network before filtering by it — the cheapest SIM-only tariffs in the country are usually NOT D1 (allmobil/sparSIM are Vodafone, Lebara is o2), so "cheapest" and "cheapest in the D1 net" are different answers.

## Speed caps in the network (D1)

- **freenet** tariffs (Magenta Mobil XS/S/M, Allnet Flat): up to **300 Mbit/s**.
- **congstar** and the klarmobil/Telekom-branded 40 GB bundles: capped at **50 Mbit/s**.
- klarmobil advertises "up to 100 Mbit/s" for its own Allnet Flats, but the 40 GB bundles sold through portals are listed at 50 Mbit/s. Quote what the specific offer says.

Consequence: "fast D1" means freenet; "cheapest D1" is usually the 50 Mbit/s congstar/klarmobil bundle. The gap is often small enough (tens of EUR over 24 months) that the fast option wins — carry both lines when the user prefers speed.

## Deal duration and expiry

Shop product pages rarely carry an end date (MediaMarkt Tarifwelt prints only "Nur solange der Vorrat reicht. Änderungen und Irrtümer vorbehalten."). The binding dates live one level up:

- **The provider's promo window.** The Telekom "Magenta Black Days" run annually from mid-November to ~7 December; freenet mirrors them, so a freenet Magenta Mobil bundle carries the same end date.
- **The tariff's own data clause.** The action is often the tripled data volume, not the price: "Schliesse den Vertrag bis <date> ab, dann 3-fach Daten für 24 Monate; danach gilt das Standardvolumen." After that date the tariff stays bookable but with less data.
- **The retailer's per-deal line.** Deal aggregators tag each MediaMarkt/retailer bundle with "max. bis <date>" — read that off the aggregator page when the shop itself is silent.
- **The bonus window is separate** from the offer window: a Wechselbonus normally needs an SMS opt-in within ~30 days AFTER the number is ported, so its deadline is relative to the order, not to the promo end.

A device sold WITHOUT a tariff is an ongoing retail product with no end date — say so; only grey-market/import listings swing unpredictably. When the user asks about availability, cite the promo end date as the anchor and note the shop may change it at any time.

## SIM-only tariffs (ohne Handy) in the D1 network

Cheapest-first, for "cheap with a little data, D1, brand irrelevant":

- **congstar Basic** — 1 GB, up to 25 Mbit/s, ~5 EUR/month, 24 months. The cheapest D1 tariff with any data.
- **Telekom Smart Connect** — 10 GB but capped at **1 Mbit/s** (wearable speed); ~4.95 EUR/month + ~4.95 EUR setup. Cheap on paper, unusable for normal browsing.
- **EDEKA smart Jahrespaket Premium** (prepaid, D1) — 20 GB/month (~30 GB in the Black-Weeks window), ~100 Mbit/s, ~94.95 EUR for 12 months = ~7.90 EUR/month, prepaid up front.
- **ja! mobil / Penny Mobil / NORMA Connect / Kaufland mobil** (prepaid, D1) — ~25 GB, 50 Mbit/s, ~8.99 EUR per 4 weeks (~117 EUR/year), no prepayment.
- **HIGH 30 5G / HIGH 80 5G** — 30 GB / 80 GB, Allnet-Flat, ~9.99 / ~12.99 EUR/month, no setup fee.
- **fraenk** (Telekom's own brand, no fixed term) — ~25 GB for ~10 EUR/month, no setup, monthly cancelable, no price jump.
- **Telekom MagentaMobil Prepaid Jahrestarif** — ~20 GB/month at full 300 Mbit/s, ~99.95 EUR/year.

## Portal map

- **sparschweinclub.de** — per-device and per-network pages with explicit Gesamtkosten, plus a Black-Friday table that lists only devices whose effective price fell >=3% against their own prior 28-day average. Absence from that table means no confirmed price drop, not a bad offer.
- **simdealz.de** — per-device pages, per-provider/per-network filtered comparison, and a boxed "best two bundles" panel with the full cost breakdown. Server-rendered, parses well.
- **handyhase.de** — per-device deal pages plus deal posts; a page exists only for models it covers, so a missing page is weak absence evidence. Its MediaMarkt round-up carries the per-deal "max. bis" dates.
- **tarifgut.de** — brand pages with an effective-price ranking and per-offer cost breakdown.
- **handy-deutschland.de / gomibo.de** — shop-side bundles. gomibo's contract pages render nothing to a headless browser; take its numbers from a portal that lists them.
- **tarife.mediamarkt.de (MediaMarkt Tarifwelt)** — carries only Apple, Samsung, Google, Xiaomi. No Sony, Vivo, Fairphone or POCO at all. Its Telekom bundles are freenet Magenta Mobil at 300 Mbit/s.
- **SIM-only portals:** meineSIM.com (per-network SIM-only pages, states the checked-on time), handyvertrag.ninja (per-network tariff round-up with speed and prepaid-vs-contract), tariffuxx.de, handyvertrag.com, teltarif.de.

## simdealz offer rows

Each offer is printed as a human-readable card followed by a compact data row:

```
<data> GB5G<Net>![<Net>](<img url>)<speed>Telefon FlatSMS Flat24<avg> EUR<eff> EUR<monthly> EUR<once> EUR<blob>
```

- `<avg>` = average price per month (all costs over the term / months) → term total = avg x months.
- `<eff>` = the portal's effective price = avg minus device market value / months. Not what the user pays.
- `<speed>` = the Mbit/s cap, `<data>` = included volume.

The boxed "best bundles" panel above the list gives the same offer with an explicit breakdown (24 x monthly + device + connection + shipping − bonus). Prefer that when it exists; treat listing-vs-box discrepancies as an offer/date difference worth reporting rather than silently picking one.

## Cost formula

```
Total over 24 months = 24 x monthly + device one-off + connection fee + shipping - Wechselbonus
```

The Wechselbonus (number-porting bonus, typically 50/110/150/200 EUR) is the usual discount lever. It is paid only if the user ports their number, sometimes only after an SMS opt-in within 30 days. Always give the total with and without it (without = total + bonus).
