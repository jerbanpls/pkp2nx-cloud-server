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

## Step-by-Step Setup (Beginner Friendly)

### Step 1: Pick a free LAN IP on your router

Because Unraid's web UI already uses port `443`, the container gets its own
home-network IP via Docker's `br0` network (`macvlan`). Pick one IP address
on your home subnet that your router will not give to phones/PCs (for example
`192.168.1.50`) and reserve it in your router settings.

### Step 2: Start the container

**On Unraid:**
1. Import [unraid/pkp2nx-cloud-server.xml](unraid/pkp2nx-cloud-server.xml), or download it from the
   [latest release](https://github.com/jerbanpls/pkp2nx-cloud-server/releases/latest/download/pkp2nx-cloud-server.xml).
   The template pulls `ghcr.io/jerbanpls/pkp2nx-cloud-server:latest`. If no
   image has been published there yet (or you prefer your own build), run
   `docker build -t pkp2nx-cloud-server:latest .` in this folder on the Unraid
   server first, then change the template's **Repository** field to
   `pkp2nx-cloud-server:latest`.
2. Set **Network Type** to **Custom : br0**.
3. Set **Fixed IP address** to your chosen IP (`192.168.1.50`).
4. Set **SERVER_IP** to that exact same IP (`192.168.1.50`).
5. Click **Apply**.

**On plain Linux / Docker Compose:**
Edit `SERVER_IP` in [docker-compose.yml](docker-compose.yml) and run:
```sh
docker compose up -d --build
```

On first start, `entrypoint.sh` automatically creates a **unique local Root CA**
and server certificate inside `/certs`:
- `/certs/ca.der` — public certificate for your Switches.
- `/certs/ca.key` and `/certs/server.key` — private keys; keep on your server only.

### Step 3: Copy `ca.der` to each Switch

Copy `/mnt/user/appdata/pkp2nx-cloud-server/certs/ca.der` (the public file only,
never `.key` files) to every Switch SD card at:
```text
sdmc:/switch/ounce2nx/cloud_ca.der
```

### Step 4: Point NPLN domains to your server on Switch

Open `/atmosphere/hosts/emummc.txt` on each Switch SD card and put these lines
at the **top** (replacing `192.168.1.50` with your own `SERVER_IP`), keeping
the Nintendo wildcard block at the **bottom**:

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

### Step 5: Reboot Switches & Play

Reboot your Switches so `dns_mitm` reloads `emummc.txt`, launch the game, and
open Cloud Islands. Different consoles use their own console account ID so each
Switch appears as a separate player automatically.

*(Optional)* For shared island time sync across consoles, add these two lines
to the game's `settings.ini` (`sdmc:/switch/ounce2nx/games/<game>/settings.ini`):
```ini
cloud_host = 192.168.1.50
cloud_time_port = 8080
```

## License & Attribution

Licensed under the **GNU General Public License v3.0 or later** — see
[LICENSE](LICENSE). Based on
[Raikaru/pokopia-cloud-server](https://github.com/Raikaru/pokopia-cloud-server);
modifications in `server.py` are marked with dated notices in accordance with
GPLv3 §5(a). Protocol layouts follow
[kinnay/NPLN-Protocols](https://github.com/kinnay/NPLN-Protocols).
