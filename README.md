# PKP2NX Private Cloud Server

Self-hosted LAN NPLN backend for PKP2NX Cloud Islands, derived from
[Raikaru/pokopia-cloud-server](https://github.com/Raikaru/pokopia-cloud-server).
It provides local matchmaking, island storage, a UDP STUN responder, and an
optional LAN `/pkp/island-time` endpoint. It does **not** include Nintendo's
official services, game files, firmware, certificates, or keys.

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

## Quick Start (Docker / Unraid)

### 1. Build or pull the container

```sh
docker build -t pkp2nx-cloud-server:latest .
```

### 2. Unraid (`br0` custom IP — recommended)

Unraid's web UI already binds TCP `443` on the host IP, so assign the container
an unused static IP on `br0` outside your router's DHCP pool (for example,
`192.168.1.50`) and set `SERVER_IP=192.168.1.50`.

An example template is provided at
[unraid/pkp2nx-cloud-server.xml](unraid/pkp2nx-cloud-server.xml).

On first boot, `entrypoint.sh` automatically creates a **unique local Root CA**
and server certificate inside `/certs`:

- `/certs/ca.der` — copy this **public CA file only** to each Switch SD card at
  `sdmc:/switch/ounce2nx/cloud_ca.der`.
- `/certs/ca.key` and `/certs/server.key` — private keys; keep them on your
  server only.

### 3. Switch `emummc.txt` DNS setup

Replace `192.168.1.50` with your own `SERVER_IP`:

```text
192.168.1.50 npln.nintendo.net
192.168.1.50 *.npln.nintendo.net
192.168.1.50 *.npln.srv.nintendo.net
192.168.1.50 *.t.npln.srv.nintendo.net
192.168.1.50 *.lp1.t.npln.srv.nintendo.net

127.0.0.1 *nintendo*
127.0.0.1 *nintendowifi*
127.0.0.1 *nintendoswitch*
```

## License & Attribution

Licensed under the **GNU General Public License v3.0 or later** — see
[LICENSE](LICENSE). Based on
[Raikaru/pokopia-cloud-server](https://github.com/Raikaru/pokopia-cloud-server);
modifications in `server.py` are marked with dated notices in accordance with
GPLv3 §5(a). Protocol layouts follow
[kinnay/NPLN-Protocols](https://github.com/kinnay/NPLN-Protocols).
