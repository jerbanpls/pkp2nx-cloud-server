# PKP2NX Private Cloud Server

Self-hosted LAN NPLN backend for PKP2NX Cloud Islands, derived from
[Raikaru/pokopia-cloud-server](https://github.com/Raikaru/pokopia-cloud-server).
It provides local matchmaking, island storage, a UDP STUN responder, and an
optional LAN `/pkp/island-time` endpoint. It does **not** include Nintendo's
official services, game files, firmware, certificates, or keys.

## What You Need vs. What You Do NOT Need

- **Needed:** Docker (or Unraid 7+ with `br0` custom network enabled), an unused
  static IP address on your home router's LAN subnet (for example `192.168.1.50`,
  outside your router's automatic DHCP range), and `PKP2NX` on your modded Switch.
- **NOT Needed:** No public domain name, no router port-forwarding, no reverse
  proxy, no Tailscale/Cloudflare tunnel exposure, and no manual `openssl` commands
  (`entrypoint.sh` creates your certificates automatically on first start).

## Legal & Security Notice

- Only use this server with legally owned game dumps on consoles you own.
- **Trusted LAN only:** With `INSECURE_NO_AUTH=1` (`--insecure-no-auth`) or
  `HTTP_PORT=8080`, connections are unauthenticated on your LAN. **Do not**
  port-forward or expose this container to the internet without client
  certificate authentication (`--client-ca` and `--auth-db`).
- Keep `/certs/ca.key`, `/certs/server.key`, `/data/`, and backups private.
  Never redistribute generated keys or certificates.
- Keep official Nintendo domains blocked on your Switch emuMMC
  (`/atmosphere/hosts/emummc.txt`: put explicit NPLN rules for your LAN IP
  **above** `127.0.0.1 *nintendo*`).

## Quick Start

> **New to this? Follow the full [Setup Guide (docs/SETUP.md)](docs/SETUP.md).**
> It walks through Unraid, Linux or Raspberry Pi, Windows or Mac, Synology or
> another NAS, and explains why a Chromebook cannot host the server.

Pick an unused address on your home network outside the router's automatic
(DHCP) range, for example `192.168.1.50`. The game connects on port `443`, so
that address must answer on `443`.

**On Unraid:**
1. Download the template from the
   [latest release](https://github.com/jerbanpls/pkp2nx-cloud-server/releases/latest/download/pkp2nx-cloud-server.xml)
   (or use [unraid/pkp2nx-cloud-server.xml](unraid/pkp2nx-cloud-server.xml)).
   It pulls the published image `ghcr.io/jerbanpls/pkp2nx-cloud-server:latest`.
2. Set **Network Type** to **Custom : br0**, **Fixed IP address** and
   **SERVER_IP** to the same address, then click **Apply**.

**On Linux / Docker Compose:**
Edit `SERVER_IP` in [docker-compose.yml](docker-compose.yml) and run
`docker compose up -d --build`.

On first start, `entrypoint.sh` creates your own certificates in `/certs`.
Copy only `/certs/ca.der` to each console as `cloud_ca.der`, add the hosts
lines and reboot; the [Setup Guide](docs/SETUP.md#5-on-each-console) has the
exact steps.

## Community and Help

Stuck, or want to share how it went? Join the Discord at
[discord.pkp2nx.com](https://discord.pkp2nx.com) and ask in the PKP2NX or
PKPal help forum. Never post keys, certificates, or game files there.

## License & Attribution

Licensed under the **GNU General Public License v3.0 or later** — see
[LICENSE](LICENSE). Based on
[Raikaru/pokopia-cloud-server](https://github.com/Raikaru/pokopia-cloud-server);
modifications in `server.py` are marked with dated notices in accordance with
GPLv3 §5(a). Protocol layouts follow
[kinnay/NPLN-Protocols](https://github.com/kinnay/NPLN-Protocols).
