# Starlink CGNAT and Tailscale Architecture

How `distributed-rf-osint` maintains remote management, `ASL3` peering, and artifact collection across Carrier-Grade NAT (CGNAT) without exposing public inbound ports.

---

## The CGNAT Problem

Residential and mobile Starlink links sit behind CGNAT (`100.64.0.0/10`), meaning nodes do not receive a routable public IPv4 address and cannot accept traditional port-forwarded inbound connections.

---

## Tailscale Mesh Traversal

* **Outbound-Initiated Tunnels:** Tailscale establishes encrypted WireGuard tunnels outbound through CGNAT using NAT traversal (and DERP relays as fallback), keeping stationary and mobile nodes reachable even across Starlink cell handoffs.
* **Stable Private Addressing:** Every node receives a consistent `100.x.y.z` Tailscale IP, allowing static peering in `/etc/asterisk/rpt.conf` (built from `configs/rpt.conf.example`) and deterministic pulls in `scripts/pull-artifacts.sh`.

---

## Hardening and Interface Binding

Never rely on CGNAT alone as a firewall. Bind every node service strictly to `tailscale0` or localhost.

### 1. SSH (`sshd`)
Edit `/etc/ssh/sshd_config` on each node to disable password logins and listen only on the Tailscale interface:

    ListenAddress 100.64.0.10
    PasswordAuthentication no
    PubkeyAuthentication yes
    PermitRootLogin no

Restart SSH after verifying active Tailscale connectivity:

    sudo systemctl restart ssh

> **Boot-Race Prevention:** Before binding `sshd` or Asterisk strictly to a `tailscale0` IP on a headless node, add a systemd drop-in (`sudo systemctl edit ssh` and `sudo systemctl edit asterisk`) with `After=tailscaled.service` and `Wants=tailscaled.service` under `[Unit]` so neither daemon starts before `tailscale0` is ready. Test a clean reboot with local console access available first.

### 2. Asterisk IAX2 (`ASL3`)
In `/etc/asterisk/iax.conf`, set `bindaddr` to the node's Tailscale IP and apply explicit allow/deny ACLs:

    bindaddr = 100.64.0.10
    deny = 0.0.0.0/0.0.0.0
    permit = 100.64.0.0/255.192.0.0

### 3. Host Firewall (`ufw`)
Drop all unsolicited LAN/WAN inbound traffic and permit SSH and IAX2 solely on `tailscale0`:

    sudo ufw default deny incoming
    sudo ufw default allow outgoing
    sudo ufw allow in on tailscale0 to any port 22 proto tcp
    sudo ufw allow in on tailscale0 to any port 4569 proto udp
    sudo ufw enable

### 4. Optional Web UIs or Live Streams
If running a browser waterfall or local decoder dashboard, bind it to `127.0.0.1` only and tunnel it over Tailscale SSH rather than exposing a socket on `0.0.0.0`:

    ssh -L 8080:127.0.0.1:8080 pi@100.64.0.10

---

## Bandwidth Discipline Over Satellite Links

* Sync compact `rtl_power` CSVs and decoded JSON logs via `rsync` (`scripts/pull-artifacts.sh`). Add extra `--include` patterns only when you explicitly want squelch-gated audio clips synced.
* Avoid continuous raw IQ streaming over Starlink, especially on battery-backed or roaming plans.
