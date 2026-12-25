# PKP2NX Cloud Server (`pkp2nx-cloud-server`)

[![Unraid template](https://img.shields.io/badge/Unraid-template-2ea44f)](../../releases/latest)
[![Container image](https://img.shields.io/badge/image-ghcr.io-blue)](../../pkgs/container/pkp2nx-cloud-server)
[![Star this project](https://img.shields.io/badge/%E2%98%86-star%20this%20project-gold)](../../stargazers)
[![Discord](https://img.shields.io/badge/Discord-join%20the%20server-5865F2?logo=discord&logoColor=white)](https://discord.pkp2nx.com)
[![Website](https://img.shields.io/badge/website-pkp2nx.com-informational)](https://pkp2nx.com/)
[![License: GPL v3 or later](https://img.shields.io/badge/license-GPLv3%2B-blue)](LICENSE)

Run **Pokopia's Cloud Islands** on your own home network. This is the
companion server for [PKP2NX](https://github.com/jerbanpls/pkp2nx-rw), which
runs the game on a Switch 1. It stores your islands and lets the consoles in
your home find each other, with no outside service involved. You must own the
game and supply your own dump; no game data is included.

**[Setup guide](docs/SETUP.md)** ·
**[Download the Unraid template](https://github.com/jerbanpls/pkp2nx-cloud-server/releases/latest/download/pkp2nx-cloud-server.xml)** ·
**Website: [pkp2nx.com](https://pkp2nx.com/)**

If this server works for you, please **star this project** (the ☆ Star button
at the top right of this page). It is free, and it helps other Pokopia players
find it.

> **Home network only.** With the default settings, any device on your network
> can use the server without a password. Never open it to the internet.

## Guides

| Guide | What it helps with |
|---|---|
| [Setup guide](docs/SETUP.md) | Every step, from an empty machine to playing: the server, each console, checks and common problems |
| [Cloud Islands in PKP2NX](https://github.com/jerbanpls/pkp2nx-rw/blob/main/docs/cloud-islands.md) | The console side: hosts lines, certificate and Link Play |
| [Operator guide](docs/server-operations.md) | Technical details: storage, limits, backups, accounts and security |

## What it does

- **Stores your islands.** Uploaded Cloud Islands stay on your own machine.
- **Brings players together.** Consoles in your home find and visit each
  other's islands, up to 4 players in a session.
- **Makes its own certificates** the first time it starts. You copy one file
  to each console.
- **Shares island time (optional),** so every console can follow the same
  island clock.

## Getting started

### What you need

- A machine at home that stays on while you play, with Docker (a free program
  that runs the server in its own sealed box)
- A home network address for the server that never changes and answers on port
  `443`, the port the game always uses
- PKP2NX and your own dump of the game on each Switch 1

You do **not** need a domain name, port forwarding, a tunnel or any
certificate commands.

### Which machines work

| Machine | State | Steps |
|---|---|---|
| Unraid 7 or newer | run by us | [Unraid](docs/SETUP.md#4a-unraid) |
| Linux PC, or Raspberry Pi 4 or 5 (64-bit) | not tested by us | [Linux or Raspberry Pi](docs/SETUP.md#4b-linux-box-or-raspberry-pi) |
| Windows or Mac | not tested by us | [Windows or Mac](docs/SETUP.md#4c-windows-or-mac-pc) |
| Synology or another NAS | not tested by us | [NAS](docs/SETUP.md#4d-synology-or-other-nas) |
| Chromebook | cannot host it | [Why not](docs/SETUP.md#4e-chromebook) |

### Quick start

The examples use `192.168.1.50`. Use your server's own address instead.

1. Start the server: open the notes for your system below.
2. Copy `ca.der` from the server's `certs` folder to each console's SD card
   as `/switch/pkp2nx/cloud_ca.der`. Never copy or share the `.key` files.
3. On each console, add the [hosts lines](docs/SETUP.md#step-2-add-the-hosts-lines)
   to `/atmosphere/hosts/emummc.txt`, above `127.0.0.1 *nintendo*`. Keep that
   line: it blocks Nintendo's own servers.
4. Restart the console, start the game and open Cloud Islands.

Something not working? Go through
[The console cannot connect](docs/SETUP.md#the-console-cannot-connect).

<details>
<summary><strong>Unraid notes</strong></summary>

1. Add the
   [template](https://github.com/jerbanpls/pkp2nx-cloud-server/releases/latest/download/pkp2nx-cloud-server.xml)
   to Unraid ([how](docs/SETUP.md#step-2-download-the-template)). It uses the
   ready-made image, so there is nothing to build.
2. Set **Network Type** to **Custom : br0**.
3. Pick a free address outside your router's automatic range. Type it in both
   **Fixed IP address** and **Server LAN IP**.
4. Click **Apply**.

Your certificates are in `/mnt/user/appdata/pkp2nx-cloud-server/certs`.

</details>

<details>
<summary><strong>Linux, Raspberry Pi, Windows and Mac notes (Docker Compose)</strong></summary>

1. Download this project (**Code**, then **Download ZIP**) and extract it.
2. In [docker-compose.yml](docker-compose.yml), change `SERVER_IP` to the
   machine's own address.
3. In that folder, run:

   ```bash
   docker compose up -d --build
   ```

Your certificates are in the `certs` folder next to `docker-compose.yml`. If
port `443` is already in use, see
[Port 443 already in use](docs/SETUP.md#port-443-already-in-use).

</details>

<details>
<summary><strong>All server settings</strong></summary>

Set these in the Unraid template or under `environment:` in
`docker-compose.yml`.

| Setting | Default | What it does |
|---|---|---|
| `SERVER_IP` | `192.168.1.50` (example) | The server's home network address. Always set this |
| `TLS_PORTS` | `443,8443` | Secure ports for the game. Keep `443` |
| `HTTP_PORT` | `8080` | Shared island time, and island files for PKPal. Not encrypted. `0` turns it off |
| `STUN_PORT` | `3478` | Helps consoles find each other. `0` turns it off |
| `INSECURE_NO_AUTH` | `1` | `1`: no password, for a trusted home network only |
| `TURN_PORT` | `0` (off) | Experimental version only. Relay for the Eglantine emulator, for example `3479` ([how](docs/SETUP.md#playing-from-a-pc-with-eglantine)) |
| `TURN_RELAY_PORTS` | `49160-49200` | Experimental version only. The ports that relay uses |
| `REGEN_SERVER_CERT` | `0` | Set to `1` for one start after [changing the address](docs/SETUP.md#the-servers-address-changed) |

</details>

## Good to know

- **Firmware:** a console on 20.5.0 cannot play Cloud Islands with one on
  22.5.0. Keep your consoles on the same firmware.
- **Backups:** your islands are in the `data` folder and your certificates in
  `certs`. Stop the server before you copy them
  ([how](docs/SETUP.md#backups)).
- **Updates** keep both folders ([how](docs/SETUP.md#updating)).
- **Eglantine,** an emulator for PC, can use this server too (experimental, not
  yet tested in the game by us):
  [steps](docs/SETUP.md#playing-from-a-pc-with-eglantine).
- **PKPal,** our version for PC, Android and Mac, has an experimental Cloud
  Islands option for a server you run yourself:
  [PKPal's guide](https://github.com/jerbanpls/pkpal/blob/main/docs/cloud-island/README.md).

## Community

Join the Discord at [discord.pkp2nx.com](https://discord.pkp2nx.com) for help,
or to tell us how the server runs on your machine. Reports from Raspberry Pi,
Windows, Mac and NAS owners help most. No game files, keys, dumps, or piracy
requests are allowed there. Never post your own `.key` files either.

## Legal

Only use dumps of games you own, on a console you own.

This server contains no game files, firmware, keys, certificates or Nintendo
code. It is for private play on your home network: it does not connect to
Nintendo's online services or bypass console bans. Keep Nintendo's servers
blocked on emuMMC (`127.0.0.1 *nintendo*`).

We do not help with getting games, keys or dumps.

This is an independent project. It is not affiliated with, endorsed by or
sponsored by Nintendo, Creatures Inc., GAME FREAK inc. or The Pokémon Company.
Nintendo Switch is a trademark of Nintendo. Pokémon, Pokopia and other game
and company names are trademarks of their respective owners; they are used
here only to say which game this server works with.

## Credits

- [Raikaru/pokopia-cloud-server](https://github.com/Raikaru/pokopia-cloud-server)
  (GPL-3.0-or-later): the server this project is based on. Our changes to
  `server.py` are listed with their dates at the top of that file
- [kinnay/NPLN-Protocols](https://github.com/kinnay/NPLN-Protocols): how the
  game's online messages are laid out

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
