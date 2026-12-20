# distributed-rf-osint
ASL3 + USB SDR + Tailscale + Starlink

**Ecosystem:** [Start Here: OSINT](https://github.com/J-Messina-OSINT/osint-start-here) *(Foundations Hub)* | [Python Automation](https://github.com/J-Messina-OSINT/osint-python-automation) *(Automation Spoke)* | [Slavic OSINT](https://github.com/J-Messina-OSINT/slavic-osint-start-here) *(Language Spoke)* | `distributed-rf-osint` *(RF/SDR Spoke)* | [Russian Dark-Web CTI](https://github.com/J-Messina-OSINT/ru-darkweb-cti) *(CTI Flagship)*

**Publication:** Long-form walkthroughs and tradecraft essays live on **[Signal & Source](https://jmessinaosint.substack.com/)**.

---

A sanitized reference architecture for distributed RF Open Source Intelligence (RF-OSINT) and resilient amateur radio communications. This project pairs passive USB SDR collection with AllStarLink v3 (`ASL3`), SHARI PiHatV nodes, Tailscale, and Starlink across stationary and mobile vantage points without exposing inbound ports to the public internet.

> **Legal & Compliance Notice:** This repository is an educational proof-of-concept for licensed amateur radio operators and OSINT practitioners. Passive RF monitoring is strictly separate from active transmission. Ensure all deployments comply with local, state, and federal regulations, including FCC Part 97 (unencrypted amateur RF, proper station identification, and authorized frequencies).

---

## Architecture Overview

Most SDR setups stop at a single dongle attached to a local laptop, while AllStarLink nodes are typically treated solely as voice bridges. `distributed-rf-osint` combines both into geographically separated edge nodes routed over a Tailscale WireGuard mesh across Starlink, decoupling remote collection and voice resilience from local fiber or cellular outages.

### Signal & Data Flow

    [ Edge Nodes: Stationary A / Stationary B / Mobile ]
      - Raspberry Pi 4 + SHARI PiHatV (2m VHF)
      - USB RTL-SDR + Dedicated RX Antenna
      - ASL3 + Tailscale + Local Log Rotation
                     |
                     v
    [ Transport Layer ]
      - Starlink (Standard or Mini)
      - Tailscale WireGuard Mesh (No Port Forwarding)
      - Services Bound to tailscale0 (100.x.y.z)
                     |
                     v
    [ Analyst Workstation ]
      - Tailscale SSH Artifact Pull (Bash)
      - Baseline Anomaly & Correlation Scripts (Python)

### Core Design Principles

* **Active/Passive RF Isolation:** Active narrowband FM voice (`SA818-V` / `ASL3`) and passive wide-band SDR collection run on separate antennas, isolated `systemd` services, and pinned audio devices so transmit power and CPU load never degrade or damage the receiver front end.

* **Zero Inbound Port Exposure:** Starlink operates behind Carrier-Grade NAT (CGNAT). Tailscale establishes encrypted, outbound-initiated WireGuard tunnels with no port forwarding required. Management, sync, and telemetry services bind strictly to `tailscale0` (`100.x.y.z`) or `127.0.0.1`.

* **Edge Bash, Central Python:** Lightweight Bash scripts handle scheduled UTC spectrum sweeps, log rotation, and SSH/`rsync` pulls from Raspberry Pi edge nodes. Python handles baseline anomaly detection and cross-node timestamp correlation on the analyst workstation.

* **Bandwidth & Power Hygiene:** Nodes sync compact structured logs (`*.csv` and `*.json` via `scripts/pull-artifacts.sh`) instead of continuous raw IQ streams, preserving microSD longevity and battery/Starlink budgets.

---

## Repository Structure

    distributed-rf-osint/
    ├── README.md
    ├── LICENSE
    ├── .gitignore
    ├── analysis/
    │   ├── baseline_anomaly.py
    │   └── correlate_nodes.py
    ├── scripts/
    │   ├── sweep-logger.sh
    │   └── pull-artifacts.sh
    ├── configs/
    │   ├── rpt.conf.example
    │   ├── iax.conf.example
    │   └── systemd/
    ├── hardware/
    │   ├── bom-and-rf-isolation.md
    │   └── mobile-node-notes.md
    ├── docs/
    │   ├── starlink-tailscale-cgnat.md
    │   └── opsec-and-compliance.md
    └── samples/
        └── sample_sweep.csv

---

## Hardware & Software Stack

* **Compute:** Raspberry Pi 4 (edge nodes) and Linux/Windows/macOS workstation (analysis).
* **Active RF (Licensed):** SHARI PiHatV (`SA818-V`, 2m VHF) and handheld VHF transceiver.
* **Passive RF (RX Only):** USB RTL-SDR dongle(s) with dedicated receive antenna and bandpass or FM-notch filter.
* **Transport & Security:** Starlink (Standard / Mini), Tailscale (WireGuard mesh), and key-only SSH.
* **Edge Software:** AllStarLink v3 (`ASL3`), `rtl-sdr` (`rtl_power`, `rtl_fm`), and optional decoders (`direwolf`, `ais-catcher`, `readsb`).
* **Analysis Layer:** Python 3.10+ for parsing, baseline anomaly flagging, and cross-node correlation.

---

## Quickstart

1. **Clone the repository:** Run `git clone https://github.com/J-Messina-OSINT/distributed-rf-osint.git` and enter the directory.
2. **Provision edge nodes:** Install Raspberry Pi OS and `ASL3`, join each Pi to your Tailscale tailnet, disable SSH password auth, and bind `sshd` and internal services to the node's `tailscale0` IP (`100.x.y.z`).
3. **Configure templates locally:** Copy `configs/rpt.conf.example` and `configs/iax.conf.example` to live `.conf` files on each node and populate your private node IDs, Tailscale IPs, and authorized 2m simplex settings. Live `*.conf` files, keys, and captures stay ignored via `.gitignore`.
4. **Deploy sweeps & pull artifacts:** Install or clone this repository to `/opt/distributed-rf-osint` on each Pi, set a sanitized `NODE_ID` (such as `NODE_ID=node-alpha`) inside `/etc/rf-osint/sweep.env` so raw Pi hostnames do not propagate into filenames, mark the script executable (`chmod +x /opt/distributed-rf-osint/scripts/sweep-logger.sh`), and enable `configs/systemd/rf-sweep.service` + `rf-sweep.timer`. Define your private node list in gitignored `scripts/nodes.env`, pull logs with `scripts/pull-artifacts.sh`, and test the Python pipeline offline with `samples/sample_sweep.csv`:

```bash
python3 analysis/baseline_anomaly.py samples/sample_sweep.csv --node node-a --out artifacts/node_a.json
python3 analysis/baseline_anomaly.py samples/sample_sweep.csv --node node-b --out artifacts/node_b.json
python3 analysis/correlate_nodes.py artifacts/node_a.json artifacts/node_b.json --out artifacts/correlated.json
```

---

## OPSEC & Sanitization Checklist

* Keep real node numbers, Tailscale IPs, LAN subnets, and SSH keys out of tracked files (commit `.example` templates only).
* Strip coordinates, hostnames, and local identifying metadata from exported logs and charts.
* Treat RF anomalies as single-source indicators and corroborate against independent open sources before drawing conclusions.

---

## License

This project is licensed under the [MIT License](LICENSE).
