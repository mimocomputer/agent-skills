# Android Device Variants, Bootloaders and De-Googling

Use when a phone purchase turns on *which variant* the listing is, or on *whether the device can be de-Googled later*. Both vendor policy and ROM device lists change between model years — verify at the source before stating anything here as current.

## A regional SKU is a different product

A listing marked "CN-Version" / "China edition" is not a slightly cheaper copy of the domestic model:

- **Software.** It ships the China ROM with no Google Mobile Services: no Play Store, and no preinstalled platform screen reader (TalkBack is a Google app). Out-of-box setup is then unusable without sighted help for a blind user; sideloading may work on some HyperOS builds, but that is not guaranteed. Also typically missing: Android Auto, Wear OS pairing, reliable push, full-HD DRM streaming (often SD-only), satellite SOS in Europe.
- **eSIM.** China SKUs are usually Nano-SIM + Nano-SIM only. Read the spec sheet's SIM line, not the marketing copy.
- **Bands.** Recent flagship China SKUs often DO carry the European coverage bands (LTE B20, 5G n20/n28) — do not assume a band gap, read the band list.
- **Warranty.** Manufacturers limit after-sales service to the country/region of purchase; a marketplace "like-new / OVP" listing is additionally a used device, so there is no manufacturer warranty at all.
- **Bootloader.** A mainland-China device with CN ROM cannot use Xiaomi's global unlock programme — that needs a mainland Xiaomi account.
- **Charger.** China box carries a Chinese plug (adapter needed), even when the phone itself ships without a charger.

## Bootloader unlock, per brand

- **Google Pixel, OnePlus, Nothing, Fairphone, Sony, Motorola** — classic local flow: enable "OEM unlocking" in developer options, then `fastboot flashing unlock` (older devices: `fastboot oem unlock`). The `flashing` command class landed with Android 6 / the Nexus 5X+6P generation, not with Pixel. Wipes data; that wipe is anti-theft behaviour, not a recent restriction.
- **Xiaomi** — server-authorized. Needs the community app, a minimum account age, a daily quota, one device per account per year, and a 72/168 h cooldown; the unlock runs through the Mi Unlock tool, not a bare fastboot command. An unlocked device stops receiving OTA HyperOS updates.
- **Samsung** — the "OEM unlocking" toggle was removed with One UI 8 in all regions, so current devices cannot be unlocked at all (Samsung flashes via Odin, not fastboot).
- Keeping banking/payment apps working after unlocking requires re-locking with a custom AVB key; leaving the bootloader open fails Play Integrity.

## Custom ROMs (de-Google paths)

- **GrapheneOS supports Google Pixel only** per its own device list — no official build for Samsung/Xiaomi/OnePlus/Nothing/Fairphone/Motorola, and no trustworthy unofficial port. It depends on Pixel-specific hardware security (custom-key re-lock, hardware attestation). Pragmatically: if GrapheneOS is the goal, the phone is a Pixel.
- **LineageOS, LineageOS-for-microG and /e/OS** share a device list — check the project's own device wiki, not a blog round-up. A brand-new flagship usually has no support and often never gets any.
- **/e/OS** is a LineageOS fork with microG plus a Murena cloud: actively released, but it swaps Google for Murena and is less hardened than GrapheneOS (which criticises it sharply, admittedly partisan). Its builds are tiered Official / Community / Legacy — community builds can lapse, which is what makes it *feel* unmaintained on a niche device.
- **Custom ROMs generally degrade vendor audio and camera.** Multi-mic beamforming, noise reduction and camera tuning live in proprietary HAL/DSP blobs that an AOSP ROM uses only partially. If the user wants a specific hardware feature (e.g. a 4-mic array for recording), stock is usually the better choice for that feature — do not recommend flashing against the feature the user values.
- **De-Google without flashing** is the pragmatic middle path: disable the ad/telemetry daemons (MSA on Xiaomi), turn off diagnostics and the ad ID, deactivate unused Google apps, and block telemetry endpoints with a firewall/private DNS (RethinkDNS, NetGuard). Below GrapheneOS level, but it does not touch the vendor audio/camera stack.

## Regulation (EU) — what it does and does not require

- **RED Delegated Regulation (EU) 2022/30** adds cybersecurity requirements for internet-connected radio equipment (Art. 3(3)(d)(e)(f): network protection, personal data/privacy, fraud). Shops must comply since 1 Aug 2025; it is repealed 11 Dec 2027 when the **Cyber Resilience Act (EU) 2024/2847** applies.
- **It does NOT mandate a locked bootloader** and never mentions fastboot. The "EU bans bootloader unlocking" story was false and was publicly retracted. Vendors cite the rule as a pretext when locking down; the real drivers are Google's Play Integrity API and vendor/carrier policy.
- Supporting standards **EN 18031-1/-2/-3:2024** work with mechanism families (access control ACM, authentication AUM, secure update SUM); all are satisfiable with an unlocked bootloader, which GrapheneOS demonstrates.
