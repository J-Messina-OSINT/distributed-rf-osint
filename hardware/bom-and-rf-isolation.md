# Hardware BOM and RF Isolation

Hardware reference for each stationary edge node in `distributed-rf-osint`, focusing on protecting the passive SDR front end from active 2m VHF transmissions.

---

## Per-Node Bill of Materials (Stationary)

* **Compute:** Raspberry Pi 4 (2GB or 4GB RAM) with active or passive cooling.
* **Storage:** High-endurance 32GB–64GB microSD card (rated for continuous write cycles).
* **Active RF (Licensed Amateur):** SHARI PiHatV (`SA818-V`, 2m VHF 144–148 MHz) with stubby or remote 2m antenna.
* **Passive RF (RX Only):** USB RTL-SDR dongle (e.g., RTL-SDR Blog V3/V4) with short USB extension cable to reduce Pi EMI.
* **RX Antenna & Filtering:** Dedicated receive antenna (discone or band-specific vertical) plus an inline FM broadcast notch filter (88–108 MHz) or VHF bandpass filter.
* **WAN Transport:** Starlink terminal (Standard or Mini).
* **Power Resilience:** 12V LiFePO4 battery bank and regulated DC power supply or UPS for terrestrial outage continuity.

---

## RF Isolation Rules

Co-locating a transmitter (`SA818-V`) and a wideband receiver (RTL-SDR) on the same Raspberry Pi requires strict physical and electrical separation to prevent receiver desensitization or front-end damage.

* **Separate Antennas:** Never connect the SHARI PiHatV and the RTL-SDR to the same antenna via a passive splitter. Run an independent receive antenna and coax feedline for the SDR.
* **Physical Spacing:** Maximize separation between the transmitting 2m whip and the SDR receive antenna (ideally vertical separation or opposite sides of the structure).
* **Transmit Power Discipline:** Run the `SA818-V` on low power (~0.5W) for local handheld coverage. Avoid keying up a 5W+ handheld radio within a few feet of an unattenuated SDR antenna.
* **Inline Filtering:** Add a broadcast FM notch filter (88–108 MHz) ahead of the RTL-SDR to prevent nearby commercial broadcast towers from raising the noise floor across VHF sweeps.
* **USB & Audio Isolation:** Plug the RTL-SDR into a standard Pi USB port; never into a reserved SHARI audio header. Pin ALSA soundcard indices so `ASL3` (`SimpleUSB`) never shifts when an SDR dongle is added or rebooted. Use a powered USB hub if running multiple SDR dongles.

---

## Baseline Power Budget (Approximate)

* **Raspberry Pi 4 + SHARI PiHatV + 1 RTL-SDR:** ~10–15W typical.
* **Starlink Mini:** ~25–40W average (up to 60W peak).
* **Starlink Standard:** ~50–75W average (higher with snow melt enabled).
