# Product and accessibility verification

## Crowdfunding page fields

Read the `/rewards` page, not the campaign story. For each tier record:

- Name and price
- "Available rewards" vs "All gone"
- "Limited quantity N left of M"
- Backer count
- "Ships to"
- Estimated delivery
- What is included and which add-ons are optional

Read the FAQ for:

- retail price / "estimated retail"
- shipping and tax treatment
- charge date and cancellation window
- whether specs are final

Compute:

- bundle vs. base + add-ons
- bundle vs. estimated retail
- campaign total vs. goal (overfunded does not mean the price will drop)

## Accessibility evidence hierarchy

1. Official accessibility statement or a released screen reader from the vendor.
2. Released community firmware with a recent commit, a versioned release, a known-limits section, and install instructions.
3. A community project with a README but no release.
4. "It runs Linux, so BRLTTY/speakup should work" — an inference, not evidence.

For a released screen reader, record:

- release tag and date
- last commit date
- whether it is a custom firmware and what it removes
- known limits (memory, voice, unsupported apps)
- voice language and whether it needs a downloaded voice pack
- install prerequisites (OS, Python, cable, SD card)
- whether it speaks the built-in UI or only a Linux console

## Device UI questions

- Is the display driven by the application processor or a separate MCU?
- Is the native UI a standard desktop, a custom GUI framework, or a text console?
- Does the device expose a text console over SSH, USB serial, or HDMI?
- Does it have USB host and Bluetooth for a braille display?
- Does it have an audio jack or speaker for speech output?
- Are the built-in buttons mapped to the Linux input layer or to the MCU UI?

If the built-in UI is MCU-driven or a custom GUI, do not claim Linux screen readers will read it. Say instead: accessible via SSH/serial/console, not via the native UI.

## Radio and RF capability claims

When a user asks whether a device can do "SDR" or "scan the spectrum", separate the three claims that marketing blurs:

- **True SDR** means wideband IQ samples and arbitrary demodulation. Check for a host port that can carry an SDR stick and a sample-rate/data path in the specs.
- **Spectrum analyzer** built from RSSI sweeps shows signal strength per frequency, not IQ. It cannot show overlap, multipath, or modulation detail. Read the project's own "limits" section; a README that says "SDR-style" is usually saying this.
- **Expansion modules** are narrowband transceiver chips (CC1101, NRF24L01+), not SDR. Their coverage is the chip's datasheet range, not the product's marketing range.

Verify against the chip datasheet and the port role:

- Get the frequency range from the transceiver datasheet. A 281–962 MHz part cannot receive FM broadcast (87.5–108 MHz), airband (118–137 MHz), or DAB, regardless of firmware.
- Determine whether the USB-C/USB-A port is host or device-only. A device-only port cannot take an RTL-SDR stick even with an adapter; check the MCU/SoC datasheet or the firmware's USB stack, not the product page.
- A device that cannot do the task is not a failed purchase decision if a realistic substitute exists: name the substitute with its concrete readable workflow (e.g. RTL-SDR + `rtl_power`/`rtl_fm`/`dump1090` printed as text for a screen reader, or `iw dev wlan0 scan` for Wi-Fi signal strength).

Do not assume a newer model is a superset. Check each capability the user named on the model they are considering, including whether the newer model's UI is accessible at all.

## Price trajectory

Crowdfunding prices rarely drop during a campaign; early-bird tiers typically sell out and the next tier is higher. Do not predict a later discount without evidence. Check the live rewards page for sold-out tiers and remaining quantities, and state the check time in UTC.

## Repo health for a hobby accessibility project

Before recommending a community screen reader, weigh:

- release version and date; a 0.x release is a hobby build, not a product
- commit recency and whether one maintainer carries it
- known crash list in the README
- whether the code was largely AI-generated and whether that is disclosed
- hardware features the README lists as untested

Report these as risks in the purchase answer; do not bury them under feature lists.

## Reporting

- Give the check time in UTC for live availability.
- Cite the rewards page, official docs, and the screen reader's release page.
- State what was read vs. tested.
- Separate capabilities by device; a newer model is not necessarily a superset.
