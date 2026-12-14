# OPSEC and Regulatory Compliance

Operational security standards and legal boundaries separating passive RF-OSINT collection from licensed amateur radio transmissions.

---

## FCC Part 97 Boundaries (Active Transmissions)

Active RF operations via the SHARI PiHatV (`SA818-V`) and handheld transceivers are governed strictly by FCC Part 97 in the United States.

* **Valid License Required:** Only licensed amateur radio operators may transmit on the 2-meter band (144–148 MHz).
* **No RF Encryption (§ 97.113(a)(4)):** Amateur radio transmissions over the air must remain unencrypted and not obscured. Tailscale encrypts the IP transport link between nodes, never the VHF air interface.
* **Station Identification (§ 97.119):** Configure `idrecording` and `idtime` in `rpt.conf` to identify with your valid callsign at least every 10 minutes and at the end of a communication.
* **Control Operator & Timeouts:** Keep TX timeout timers (`totime`) enabled and maintain positive control over any bridged node.
* **No Cross-Service Bridging:** Never pipe passive non-amateur SDR audio (public safety, aviation, maritime, utility, or ISM telemetry) into an `ASL3` amateur transmitter.

---

## Passive RF Monitoring Boundaries

* Passive reception of open, unencrypted radio signals is distinct from transmission, but operators remain responsible for complying with applicable federal, state, and local laws (including ECPA restrictions on encrypted or private cellular communications).
* Treat all SDR services as strictly receive-only.

---

## OPSEC Hygiene

* **Encrypted Does Not Equal Invisible:** Tailscale hides open ports and payload contents from public internet scanners, not the fact that encrypted WireGuard traffic is traversing a Starlink connection.
* **Keep Secrets Out of Git:** Commit `.example` templates only. Verify `.gitignore` blocks `*.conf`, `*.env`, SSH keys, Tailscale auth keys, and capture directories (`artifacts/`, `logs/`, `*.iq`, `*.wav`).
* **Scrub Public Artifacts:** Before publishing screenshots, CSVs, or reports, strip exact GPS coordinates, hostnames, Tailscale IPs, LAN subnets, and callsigns tied to personal home addresses.
* **Separate Live Infrastructure From Reference Docs:** Document generic topologies (Stationary A, Stationary B, Mobile) rather than advertising active node counts, physical addresses, or schedules.

---

## Analytical Rigor (OSINT Correlation)

* **Single-Source Limits:** An RF power spike in `baseline_anomaly.py` is an indicator, not attribution.
* **Rule Out Artifacts First:** Check for local switching power supplies, vehicle ignition noise, intermodulation products, and tropospheric ducting before escalating a hit.
* **Corroborate Externally:** Pair cross-node RF timestamps (`correlate_nodes.py`) with independent open sources (e.g., aviation/maritime schedules, public repeater directories, weather/propagation data) before drawing analytical conclusions.
