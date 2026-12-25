# Setup guide

This guide takes you from nothing to playing Cloud Islands on your own home
server. Pick your kind of machine in [Pick your path](#2-pick-your-path), follow
only that section, then set up each console.

Throughout this guide, `192.168.1.50` is the example server address. Use your
own address wherever you see it.

## Contents

1. [What this is and what you need](#1-what-this-is-and-what-you-need)
2. [Pick your path](#2-pick-your-path)
3. [Before you start (every path)](#3-before-you-start-every-path)
4. Paths:
   [Unraid](#4a-unraid) ·
   [Linux box or Raspberry Pi](#4b-linux-box-or-raspberry-pi) ·
   [Windows or Mac PC](#4c-windows-or-mac-pc) ·
   [Synology or other NAS](#4d-synology-or-other-nas) ·
   [Chromebook](#4e-chromebook)
5. [On each console](#5-on-each-console)
6. [Check it works](#6-check-it-works)
7. [Common situations](#7-common-situations)
8. [Stop or remove it](#8-stop-or-remove-it)

---

## 1. What this is and what you need

`pkp2nx-cloud-server` is a small program that runs in a container (a sealed
box that holds a program and everything it needs) on a machine in your home.
Your consoles running PKP2NX talk to it instead of any outside service, so
Cloud Islands work between the consoles in your home.

**You need:**

- A machine at home that stays on while you play: an Unraid server, a Linux
  box, a Raspberry Pi, a Windows or Mac PC, or a NAS.
- PKP2NX set up on each console.
- Your own legally owned game dump on each console. This server contains no
  game files and never will.

**You do not need:**

- A domain name.
- Port forwarding on your router.
- Any certificate commands. The server makes its own certificates the first
  time it starts.

**Trusted home network only.** The default settings let any device on your
home network use the server without a password. Never open it to the
internet.

---

## 2. Pick your path

| Your machine | Go to | Run by PKP2NX |
|---|---|---|
| Unraid server | [4a. Unraid](#4a-unraid) | yes |
| Linux box or Raspberry Pi | [4b. Linux box or Raspberry Pi](#4b-linux-box-or-raspberry-pi) | not tested |
| Windows or Mac PC | [4c. Windows or Mac PC](#4c-windows-or-mac-pc) | not tested |
| Synology or other NAS | [4d. Synology or other NAS](#4d-synology-or-other-nas) | not tested |
| Chromebook | [4e. Chromebook](#4e-chromebook) (cannot host it) | not tested |

---

## 3. Before you start (every path)

### Why the server wants port 443

A port is a numbered door on a machine. The game always connects to its cloud
service on port `443`, the usual door for secure web traffic. The hosts lines
you add on each console (see [section 5](#5-on-each-console)) send the game to
your server's address, but a hosts file can only change *where* a name points,
not *which door* is used. So whatever address you give the consoles must answer
on port `443`.

The server also uses these ports (all set in
[docker-compose.yml](../docker-compose.yml) and the Unraid template):

| Port | Type | Used for |
|---|---|---|
| `443` | TCP | Cloud Islands (required) |
| `8443` | TCP | Second secure port the server also listens on |
| `8080` | TCP | Optional shared island time (`/pkp/island-time`) |
| `3478` | UDP | Helps consoles find each other (STUN) |

### Pick the server's home network address

Your router hands out addresses to phones and PCs automatically from a range
(its DHCP range). The server needs an address that never changes, so the
consoles can always find it. There are two ways, depending on your path:

- **The container gets its own address** (Unraid, NAS, and Linux when port
  `443` is already busy). Pick an address on your home network that is
  **outside** the router's automatic range and not used by anything.
  1. Open your router's settings page and find the DHCP or LAN settings.
  2. Note the automatic range, for example `192.168.1.100` to `192.168.1.200`.
  3. Pick an address outside it, for example `192.168.1.50`.

  You should see: an address with the same first three numbers as your other
  devices, outside the automatic range.

- **The container shares the machine's address** (Windows, Mac, and Linux when
  port `443` is free). Use the machine's own address, and make it permanent:
  in your router's settings, find "DHCP reservation" (sometimes called
  "static lease" or "address reservation") and reserve the machine's current
  address for it.

Write the address down. You will type it as `SERVER_IP` and on every console.

---

## 4a. Unraid

This is the path PKP2NX has run on real hardware. You need Unraid 7 or newer
with the custom `br0` network turned on in the Docker settings.

The template pulls the ready-made image
`ghcr.io/jerbanpls/pkp2nx-cloud-server:latest`, so there is nothing to build.

### Step 1: Open a terminal on Unraid

1. Open the Unraid web page.
2. Click the terminal icon (`>_`) in the top right.

You should see: a black window with a command prompt.

### Step 2: Download the template

1. In the same terminal, copy this line and press Enter:

   ```sh
   mkdir -p /boot/config/plugins/dockerMan/templates-user && curl -L -o /boot/config/plugins/dockerMan/templates-user/pkp2nx-cloud-server.xml https://github.com/jerbanpls/pkp2nx-cloud-server/releases/latest/download/pkp2nx-cloud-server.xml
   ```

You should see: a short download progress line and no error.

### Step 3: Add the container

1. Open the **Docker** tab.
2. Click **Add Container**.
3. In the **Template** list, pick **pkp2nx-cloud-server** (under the user
   templates).

You should see: a form filled in with the server's settings.

### Step 4: Fill in the fields

1. **Network Type:** pick **Custom : br0**.
2. **Fixed IP address:** type your chosen address, for example `192.168.1.50`.
3. **Server LAN IP (SERVER_IP):** type the **exact same** address.
4. Leave the rest as they are:
   - **LAN Island Time HTTP Port** `8080`, **UDP STUN Port** `3478`.
   - **Certificates Path** `/mnt/user/appdata/pkp2nx-cloud-server/certs`.
   - **Cloud Islands Data Path** `/mnt/user/appdata/pkp2nx-cloud-server/data`.
   - Under advanced view: **TLS Ports** `443,8443`, **LAN No-Auth Mode** `1`,
     **Regenerate Server Cert on Boot** `0`.
5. Click **Apply**.

You should see: the image download, then the container start and show as running in the Docker tab.

### Step 5: Find `ca.der`

The first start made your certificates in
`/mnt/user/appdata/pkp2nx-cloud-server/certs`. The one your consoles need is:

```text
/mnt/user/appdata/pkp2nx-cloud-server/certs/ca.der
```

You can reach it over the network share `appdata`, folder
`pkp2nx-cloud-server/certs`. Copy only `ca.der`. Never copy the `.key` files.

Now go to [section 5: On each console](#5-on-each-console).

---

## 4b. Linux box or Raspberry Pi

Not tested by PKP2NX: written from the code and Docker's documented behaviour. Tell us how it goes.

**Which processors work:** the published image
(`ghcr.io/jerbanpls/pkp2nx-cloud-server:latest`) is made for x86-64 (ordinary PCs
and servers) and 64-bit ARM (Raspberry Pi 4 and 5 running a 64-bit system). The
Compose steps below build the image on your machine from this repository
instead, which works on any processor the official `python:3.12-alpine` image
supports.

### Step 1: Install Docker

1. Open a terminal on the machine.
2. Install Docker with Docker's own install script:

   ```sh
   curl -fsSL https://get.docker.com | sudo sh
   ```

3. Check it:

   ```sh
   sudo docker compose version
   ```

You should see: a line like `Docker Compose version v2...`.

### Step 2: Get this project's files

1. Copy this line and press Enter:

   ```sh
   mkdir -p ~/pkp2nx-cloud-server && curl -L https://github.com/jerbanpls/pkp2nx-cloud-server/archive/refs/heads/main.tar.gz | tar xz -C ~/pkp2nx-cloud-server --strip-components=1 && cd ~/pkp2nx-cloud-server
   ```

You should see: no error. `ls` now shows `docker-compose.yml` and `Dockerfile`.

### Step 3: Is port 443 free on this machine?

1. Run:

   ```sh
   sudo ss -ltn 'sport = :443'
   ```

   - Only a header line: port `443` is free. Follow **Route A**.
   - A line with `:443`: something else already uses it (often a web server or
     a NAS-style web page). Follow **Route B**.

### Route A: share the machine's address (port 443 free)

1. Open `docker-compose.yml` in a text editor:

   ```sh
   nano docker-compose.yml
   ```

2. Change `SERVER_IP: "192.168.1.50"` to this machine's own address (reserved
   in your router, see [section 3](#3-before-you-start-every-path)).
3. Save with Ctrl+O, Enter, then leave with Ctrl+X.
4. Start it:

   ```sh
   sudo docker compose up -d --build
   ```

You should see: the image build, then `Container pkp2nx-cloud-server Started`.

### Route B: give the container its own address (port 443 busy)

This uses Docker's `macvlan` network, which makes the container look like a
separate device on your home network with its own address.

1. Find the name of the machine's network connection:

   ```sh
   ip route show default
   ```

   You should see: a line like `default via 192.168.1.1 dev eth0 ...`. The
   word after `dev` (here `eth0`) is the connection name, and the address
   after `via` (here `192.168.1.1`) is your router.
2. Open `docker-compose.yml` (`nano docker-compose.yml`), delete everything in
   it, and paste this:

   ```yaml
   services:
     pkp2nx-cloud-server:
       build: .
       image: pkp2nx-cloud-server:latest
       container_name: pkp2nx-cloud-server
       restart: unless-stopped
       environment:
         SERVER_IP: "192.168.1.50"
         TLS_PORTS: "443,8443"
         HTTP_PORT: "8080"
         STUN_PORT: "3478"
         INSECURE_NO_AUTH: "1"
       networks:
         homelan:
           ipv4_address: 192.168.1.50
       volumes:
         - ./certs:/certs
         - ./data:/data

   networks:
     homelan:
       driver: macvlan
       driver_opts:
         parent: eth0
       ipam:
         config:
           - subnet: 192.168.1.0/24
             gateway: 192.168.1.1
   ```

3. Change these to match your network:
   - both `192.168.1.50` to the free address you picked (outside the router's
     automatic range);
   - `eth0` to your connection name from step 1;
   - `192.168.1.1` to your router's address from step 1;
   - `192.168.1.0/24` to your network: the first three numbers of your
     addresses, then `.0/24`.
4. Save with Ctrl+O, Enter, then Ctrl+X.
5. Start it:

   ```sh
   sudo docker compose up -d --build
   ```

You should see: `Container pkp2nx-cloud-server Started`.

Good to know: with `macvlan`, Docker documents that the machine itself cannot
reach the container's address, while other devices (your consoles) can. That
is normal.

### Step 4: Find `ca.der`

Your certificates are in the `certs` folder next to `docker-compose.yml`:

```text
~/pkp2nx-cloud-server/certs/ca.der
```

The folder is private to the server, so make a copy you can read:

```sh
sudo cp ~/pkp2nx-cloud-server/certs/ca.der ~/ca.der && sudo chown "$USER" ~/ca.der
```

Copy only `ca.der`. Never copy the `.key` files.

Now go to [section 5: On each console](#5-on-each-console).

---

## 4c. Windows or Mac PC

Not tested by PKP2NX: written from the code and Docker's documented behaviour. Tell us how it goes.

On a PC the container shares the computer's address, so `SERVER_IP` is the
computer's own address. **The computer must stay on and awake while you play.**

### Step 1: Install Docker Desktop

1. Download Docker Desktop from Docker's website and install it.
2. Start Docker Desktop and wait until it says the engine is running.
3. In Docker Desktop **Settings**, turn on starting Docker Desktop when you
   sign in, so the server comes back after a restart.

### Step 2: Find and reserve the computer's address

- **Windows:** open **Settings > Network & internet**, click your connection,
  and look for **IPv4 address**.
- **Mac:** open **System Settings > Network**, click your connection, and look
  for **IP address**.

Then reserve that address for the computer in your router (see
[section 3](#3-before-you-start-every-path)).

### Step 3: Get this project's files

1. On the project's GitHub page, click **Code > Download ZIP**.
2. Unzip it into a folder you will keep, for example `Documents\pkp2nx-cloud-server`
   on Windows or `Documents/pkp2nx-cloud-server` on a Mac.

### Step 4: Set SERVER_IP

1. Open `docker-compose.yml` in the folder with a text editor (Notepad on
   Windows, TextEdit on a Mac in plain text mode).
2. Change `SERVER_IP: "192.168.1.50"` to the computer's address from step 2.
3. Save.

### Step 5: Start it

1. Open a terminal in the folder:
   - **Windows:** open the folder in File Explorer, click the address bar, type
     `powershell`, press Enter.
   - **Mac:** open **Terminal**, type `cd ` (with a space), drag the folder into
     the window, press Enter.
2. Run:

   ```sh
   docker compose up -d --build
   ```

You should see: the image build, then `Container pkp2nx-cloud-server Started`.

### Step 6: Allow it through the firewall

The first time the ports open, Windows or macOS may ask whether Docker may
accept network connections. Allow it, on **private** networks only on Windows.
If you clicked no by mistake, consoles will not connect; see the checklist in
[section 7](#the-console-cannot-connect).

### Step 7: Keep the computer awake

- **Windows:** **Settings > System > Power** (or Power & battery): set sleep to
  **Never** while plugged in.
- **Mac:** **System Settings > Energy** (or Battery on laptops): turn on the
  option that prevents automatic sleeping.

### Step 8: Find `ca.der`

It is in the `certs` folder inside the project folder:

```text
pkp2nx-cloud-server/certs/ca.der
```

Copy only `ca.der`. Never copy the `.key` files.

If port `443` is already used on this computer, the start in step 5 fails with
a message about the port; see [Port 443 already in use](#port-443-already-in-use).
Docker Desktop cannot give a container its own address, so the program using
the port has to be stopped or moved.

Now go to [section 5: On each console](#5-on-each-console).

---

## 4d. Synology or other NAS

Not tested by PKP2NX: written from the code and Docker's documented behaviour. Tell us how it goes.

A NAS almost always uses port `443` for its own web page, so the container
needs **its own address** (the `macvlan` setup from
[Route B](#route-b-give-the-container-its-own-address-port-443-busy)). The
other choice, moving the NAS's own web page off port `443`, can break other
apps on the NAS, so this guide uses the container's own address.

### Synology (Container Manager)

1. In **Package Center**, install **Container Manager**.
2. On the project's GitHub page, click **Code > Download ZIP** on your PC and
   unzip it.
3. In **File Station**, make a folder, for example `docker/pkp2nx-cloud-server`,
   and upload all the unzipped files into it (`docker-compose.yml`,
   `Dockerfile`, `entrypoint.sh` and the rest).
4. Find the NAS's network connection name: on Synology it is usually `eth0`,
   or `ovs_eth0` if Open vSwitch is turned on (used by Virtual Machine Manager).
5. Edit `docker-compose.yml` in that folder (Text Editor package, or edit on
   your PC and upload again): replace its contents with the Route B text and
   change the address, connection name, router and network as described there.
6. Open **Container Manager > Project > Create**.
7. Give it a name, pick the folder from step 3 as the path, and choose to use
   the existing `docker-compose.yml`.
8. Finish the wizard so it builds and starts.

You should see: the project running, and in its container log the lines from
[section 6](#6-check-it-works).

`ca.der` is in the `certs` folder inside your project folder. Copy only
`ca.der`, never the `.key` files.

### Other NAS (QNAP, TrueNAS, and others)

Use the NAS's Docker or container app with the compose file:

1. Put this project's files in a folder on the NAS.
2. Use the Route B compose text, with your own address, connection name,
   router and network.
3. Start it with the NAS app's "compose" or "project" feature, or over a
   terminal with `docker compose up -d --build` in that folder.

The menu names differ between brands; the settings that matter are the same:
its own address outside the router's automatic range, `SERVER_IP` set to that
same address, and the `certs` and `data` folders kept on the NAS.

Now go to [section 5: On each console](#5-on-each-console).

---

## 4e. Chromebook

Not tested by PKP2NX: written from the code and Docker's documented behaviour. Tell us how it goes.

**A Chromebook cannot host this server.** Here is why:

- The game connects to its cloud service on port `443`
  ([section 3](#why-the-server-wants-port-443)). That port is fixed by the
  game.
- The console's hosts file can point a name at an address, but it cannot
  change the port.
- ChromeOS only lets ports `1024` and higher from your home network into its
  Linux area, so port `443` never reaches a server running there.
- Chromebooks also sleep when closed, which would cut off the consoles.

**Use instead:** any other always-on machine in this guide. A Raspberry Pi
([4b](#4b-linux-box-or-raspberry-pi)) is a small, low-power choice, and an old
Windows or Mac PC ([4c](#4c-windows-or-mac-pc)) works too.

---

## 5. On each console

Do this on every console that will use the server. You need the SD card (in a
card reader, or over your usual file transfer).

### Step 1: Copy `ca.der`

Copy `ca.der` (the public file only, never `.key` files) to the SD card at:

```text
sdmc:/switch/pkp2nx/cloud_ca.der
```

Note the new name: `cloud_ca.der`. Setups made before PKP1.2-pre3 have the
folder `sdmc:/switch/ounce2nx/` instead; PKP2NX renames it to
`sdmc:/switch/pkp2nx/` by itself.

### Step 2: Add the hosts lines

Open `/atmosphere/hosts/emummc.txt` on the SD card and put these lines at the
**top** (replacing `192.168.1.50` with your own `SERVER_IP`), keeping the
Nintendo wildcard block at the **bottom**:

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

Never remove `127.0.0.1 *nintendo*`. It keeps all other Nintendo domains
blocked.

### Step 3: Reboot

Reboot your Switches so `dns_mitm` reloads `emummc.txt`, launch the game, and
open Cloud Islands. Different consoles use their own console account ID so each
Switch appears as a separate player automatically.

### Step 4 (optional): Shared island time

For shared island time sync across consoles, add these two lines to the game's
`settings.ini` (in the game's folder under `sdmc:/switch/pkp2nx/games/`):

```ini
cloud_host = 192.168.1.50
cloud_time_port = 8080
```

Use your own `SERVER_IP` in place of `192.168.1.50`. `8080` matches the
server's `HTTP_PORT`.

---

## 6. Check it works

### In the container log

Open the log:

- **Unraid:** Docker tab, click the container's icon, then **Logs**.
- **Docker Compose or Docker Desktop:** `docker compose logs` in the project
  folder (add `sudo` first on Linux), or the container's **Logs** in Docker
  Desktop.

On the first start you should see:

```text
Generating new local Root CA in /certs ...
Generating server certificate in /certs ...
```

On every start you should see (each server line starts with the date, time
and `INFO`):

```text
Local CA ready (/certs/ca.der, SHA256=...). Keep ca.key and server.key private.
Copy /certs/ca.der to sdmc:/switch/pkp2nx/cloud_ca.der on each Switch.
gRPC + storage (TLS) on 0.0.0.0:443
gRPC + storage (TLS) on 0.0.0.0:8443
storage (plain HTTP) on 0.0.0.0:8080
STUN (UDP) on 0.0.0.0:3478
AllocateIceServerSet hands out STUN server 192.168.1.50:3478
upload/download URIs use https://storage.npln.nintendo.net; data in /data
```

The `STUN server` line must show your own `SERVER_IP`. If it says `(none)`,
`SERVER_IP` is empty.

When a console opens Cloud Islands you should see lines like:

```text
TLS handshake for ...npln.srv.nintendo.net
/nn.npln.auth.v1.Auth/... uid=... tenant=...
```

### In the game

Open Cloud Islands. It should get past the "Communicating" screen and let you
upload or visit islands. A second console should see islands the first one
uploaded.

---

## 7. Common situations

### One console or several

Nothing changes on the server. Do [section 5](#5-on-each-console) on every
console. Each console uses its own account ID, so each shows up as a separate
player. A game session holds up to 4 players (the server's default).

### Playing from a PC with Eglantine

Experimental, and not yet tested in the game by us. Tell us how it goes.

Eglantine is an emulator. You need a build with private-server support, your
own dump of the game in the same version as the other players, and Python 3.
The PC and the server must be on the same home network. Ryujinx and its forks
are not supported: their player number changes every few hours, so an island
would lose its owner.

**Set it up once:**

1. Download this project to the PC (**Code**, then **Download ZIP**), extract
   it, and copy the server's `ca.der` into that folder.
2. Close Eglantine.
3. Open a terminal in the folder and run these two lines:

   ```sh
   python -m pip install -r requirements-launcher.txt
   python launcher.py lan --server 192.168.1.50 --ca ca.der --user-dir "C:\Eglantine\user" --configure-only
   ```

   Replace `192.168.1.50` with your `SERVER_IP`, and `C:\Eglantine\user` with
   Eglantine's user folder. If Eglantine already has settings, the launcher
   shows the changes and asks first, and keeps a copy of the old file.

**Each time you play,** run this first and keep its window open. Close it with
Ctrl+C when you are done:

```sh
python launcher.py lan --server 192.168.1.50
```

That is enough to make, upload and load your own island.

**To visit other players,** Eglantine also needs a relay, a small program that
passes the game's traffic between players. It only reaches home network
addresses.

1. Turn the relay setting on. It is not in the main release (`latest`) yet:
   - **Compose:** in `docker-compose.yml`, remove the `# ` in front of
     `TURN_PORT: "3479"`, then run `docker compose up -d --build`.
   - **Unraid:** edit the container. Change **Repository** to
     `ghcr.io/jerbanpls/pkp2nx-cloud-server:experimental`, add a **Variable**
     with the key `TURN_PORT` and the value `3479`, and click **Apply**. To go
     back, change `experimental` to `latest`.
2. Start the relay:
   - **Compose on Linux:** `docker compose --profile turn up -d`
   - **Unraid:** add a `coturn/coturn:4.19.2` container on the **host**
     network, with the server's certificates folder mounted read-only at
     `/certs`, `--user=0:0` under **Extra Parameters** and
     `-c /certs/turnserver.conf` under **Post Arguments**.
3. The server's log shows a line that starts with `TURN relay`. Repeat the
   set-up command above with the value at its end added, for example
   `--relay 192.168.1.50:3479,49160-49200`.

### The server's address changed

The certificate names the address, so make a new server certificate once:

1. Change `SERVER_IP` (and on Unraid the **Fixed IP address**, or in Route B
   the `ipv4_address`) to the new address.
2. Set `REGEN_SERVER_CERT` to `1`:
   - **Unraid:** edit the container, advanced view, **Regenerate Server Cert on
     Boot** = `1`, Apply.
   - **Compose:** add `REGEN_SERVER_CERT: "1"` under `environment:` and run
     `docker compose up -d`.
3. Check the log shows `Generating server certificate in /certs ...`.
4. Set `REGEN_SERVER_CERT` back to `0` (Unraid) or remove the line and run
   `docker compose up -d` again (Compose), so it does not remake the
   certificate on every start.
5. On every console, change the address in the hosts lines (and `cloud_host`
   if you set it), then reboot.

`ca.der` stays the same, so you do not need to copy it again.

### Port 443 already in use

The container fails to start with a message that the port is already
allocated or in use. The game always uses port `443`, so moving the server to
another port does not help. Your choices:

- **Give the container its own address** (Unraid `br0`, or
  [Route B](#route-b-give-the-container-its-own-address-port-443-busy) on Linux
  or a NAS). Best choice when it is possible.
- **Stop or move the program that uses port `443`** on that machine. On Windows
  and Mac this is the only choice, because Docker Desktop cannot give a
  container its own address.

### Moving to another machine

Keep the `certs` and `data` folders (mounted as `/certs` and `/data`). They
hold your certificates and your uploaded islands.

1. Stop the server on the old machine (see [section 8](#8-stop-or-remove-it)).
2. Copy the whole `certs` and `data` folders to the new machine.
3. Set up the new machine with your path's section, pointing it at the copied
   folders before the first start.
4. If the address changed, follow [The server's address changed](#the-servers-address-changed).

Because `certs` came along, the consoles keep their `cloud_ca.der`.

### Updating

- **Unraid:** in the Docker tab, click **Check for Updates**, then **apply
  update** on `pkp2nx-cloud-server` when it shows one.
- **Linux, NAS or PC with Compose:** get the new files (download them again
  into the same folder, keeping `certs`, `data` and your
  `docker-compose.yml`), then run `docker compose up -d --build`.

Your `certs` and `data` folders are kept.

### Backups

Everything worth keeping is in `/certs` (your certificates) and `/data`
(`state.json` and uploaded islands in `blobs/`). Treat both as secret.

Do not copy `data` while the server runs: the copy can mix files from
different moments. The simple way with this container is:

1. Stop the container.
2. Copy the `certs` and `data` folders somewhere safe.
3. Start the container again.

[docs/server-operations.md](server-operations.md) explains what is stored and
the snapshot backups the server supports on Linux (`snapshot.py` and
`--snapshot-socket`). The container does not set those up for you.

### The console cannot connect

Check these in order. Stop at the first one that is wrong.

1. **Is the container running?** The Docker tab, Docker Desktop, or
   `docker compose ps` shows it as running.
2. **Does the log show `gRPC + storage (TLS) on 0.0.0.0:443`?** If not, read
   the error near the end of the log. A port message means
   [Port 443 already in use](#port-443-already-in-use).
3. **Is `SERVER_IP` the address the consoles use?** The log's `STUN server`
   line shows it. It must match the hosts lines on every console.
4. **Are the console and server on the same home network?** A guest Wi-Fi
   network often blocks devices from seeing each other.
5. **Are the hosts lines at the top of `emummc.txt`, above `127.0.0.1 *nintendo*`?**
   Lines below it never take effect.
6. **Did you reboot the console after changing `emummc.txt`?**
7. **Is `cloud_ca.der` at `sdmc:/switch/pkp2nx/cloud_ca.der`,** and is it the
   `ca.der` from this server's `certs` folder (not `ca.crt`, not a `.key`)?
8. **Does the log show `TLS handshake for ...` when the console tries?**
   - No line at all: the console does not reach the server. Check the address,
     the hosts lines, and the firewall on the server machine (on Windows and
     Mac, allow Docker on private networks).
   - The line appears, then nothing more: the console rejected the
     certificate. Copy `ca.der` again from the current `certs` folder. If you
     changed the address, see [The server's address changed](#the-servers-address-changed).
9. **Is the machine awake?** A sleeping PC or Chromebook cannot answer.

---

## 8. Stop or remove it

### Stop

- **Unraid:** Docker tab, click the container's icon, **Stop**.
- **Compose:** in the project folder, `docker compose stop` (add `sudo` first
  on Linux).
- **Docker Desktop:** click the stop button next to the container.

### Remove

- **Unraid:** stop it, then click the icon and **Remove**.
- **Compose:** in the project folder, `docker compose down`.

Removing the container keeps the `certs` and `data` folders. Delete them by
hand only if you no longer want your islands or certificates. On Unraid they
are in `/mnt/user/appdata/pkp2nx-cloud-server/`.

On each console, to go back: remove the five `192.168.1.50 ...` lines from
`emummc.txt` (keep the `127.0.0.1` lines), delete
`sdmc:/switch/pkp2nx/cloud_ca.der`, remove `cloud_host` and `cloud_time_port`
from `settings.ini` if you added them, and reboot.
