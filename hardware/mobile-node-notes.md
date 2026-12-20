# Mobile Node Deployment Notes

Reference notes for running a third roaming node (e.g., private node `1993`) in a vehicle using a Raspberry Pi 4, SHARI PiHatV, optional USB RTL-SDR, and Starlink Mini.

---

## Power Delivery and Voltage Headroom

* **Starlink Mini DC Stability:** The Starlink Mini accepts 12V–48V DC (~25–40W average, up to 60W peak). Standard 12V vehicle outlets frequently sag under load or when the engine is off, triggering dish reboots.
* **Step-Up Regulation:** Use a fused 12V-to-24V or 12V-to-30V DC-DC boost converter (or a short, heavy-gauge 100W USB-C PD cable rated for 20V/5A) to eliminate cable voltage drop.
* **Dedicated Pi Power:** Power the Raspberry Pi from a regulated 5V/3A+ buck converter or inline battery pack; never share an unregulated vehicle accessory socket prone to starter cranking drops.

---

## MicroSD Protection and Clean Shutdowns

Abruptly cutting ignition power while `ASL3` or `sweep-logger.sh` writes to disk will corrupt the microSD filesystem.

* **Graceful Shutdown:** Trigger a clean power-off over Tailscale SSH before killing vehicle power:

    sudo poweroff

* **Inline UPS Buffer:** Pair the Pi with a compact LiFePO4 pass-through battery bank or Pi UPS HAT so brief engine restarts do not drop the node.
* **Write Hygiene:** Keep `sweep-logger.sh` atomic writes and `MAX_DISK_PERCENT` guards active, and avoid logging raw IQ files on mobile storage.

---

## RF Placement and Mounting

* **Cabin Separation:** Mount the Raspberry Pi and SHARI PiHatV inside the cabin or cargo area, away from high-power mobile transceiver antennas and high-current vehicle wiring.
* **Coax Routing:** Route any external antenna coax away from ignition coils, alternators, and fuel pumps to minimize broadband RF noise on passive sweeps.
* **Sky Visibility:** Starlink Mini requires a clear view of the sky. Dash or roof-rack mounting works best in open terrain; expect intermittent packet loss under dense forest canopy.
* **Thermal Management:** Vehicle interiors exceed safe Pi operating temperatures in summer. Use a ventilated metal enclosure and shut down the node when parked in direct sun.
