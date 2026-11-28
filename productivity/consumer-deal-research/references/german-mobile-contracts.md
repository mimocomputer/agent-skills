# German Mobile Contracts (D1 / D2 / o2)

Domain notes for comparing phone-with-contract bundles in the German market.

## Network is not brand

Filter by NETWORK first, then list the brands that ride on it.

- **D1 / Telekom network:** Telekom, congstar, freenet (Magenta Mobil, Allnet Flat), klarmobil.
- **D2 / Vodafone network:** Vodafone, otelo.
- **o2 / Telefonica network:** o2 and most prepaid brands.

Selling a device direct is separate from the network: the Telekom shop itself carries only a handful of models, so a "Telekom-Netz" bundle for other models comes from freenet/congstar/klarmobil, not from telekom.de. Do not conclude "no Telekom offer" from the Telekom shop alone.

## Speed caps in the D1 network

- **freenet** tariffs (Magenta Mobil XS/S/M, Allnet Flat): up to **300 Mbit/s**.
- **congstar** and the klarmobil/Telekom-branded 40 GB bundles: capped at **50 Mbit/s**.
- klarmobil advertises "up to 100 Mbit/s" for its own Allnet Flats, but the 40 GB bundles sold through portals are listed at 50 Mbit/s. Quote what the specific offer says.

Consequence: "fast D1" means freenet; "cheapest D1" is usually the 50 Mbit/s congstar/klarmobil bundle. The gap is often small enough (tens of EUR over 24 months) that the fast option wins.

## Portal map

- **sparschweinclub.de** — per-device and per-network pages with explicit Gesamtkosten, plus a Black-Friday table that lists only devices whose effective price fell >=3% against their own prior 28-day average. Absence from that table means no confirmed price drop, not a bad offer.
- **simdealz.de** — per-device pages, per-provider/per-network filtered comparison, and a boxed "best two bundles" panel with the full cost breakdown. Server-rendered, parses well.
- **handyhase.de** — per-device deal pages plus deal posts; a page exists only for models it covers, so a missing page is weak absence evidence.
- **tarifgut.de** — brand pages with an effective-price ranking and per-offer cost breakdown.
- **handy-deutschland.de / gomibo.de** — shop-side bundles. gomibo's contract pages render nothing to a headless browser; take its numbers from a portal that lists them.
- **tarife.mediamarkt.de (MediaMarkt Tarifwelt)** — carries only Apple, Samsung, Google, Xiaomi. No Sony, Vivo, Fairphone or POCO at all. Its Telekom bundles are freenet Magenta Mobil at 300 Mbit/s.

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

The Wechselbonus (number-porting bonus, typically 50/110/150/200 EUR) is the usual discount lever. It is paid only if the user ports their number, sometimes only after an SMS opt-in within 30 days. Always give the total with and without it.
