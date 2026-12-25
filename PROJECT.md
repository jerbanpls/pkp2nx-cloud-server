# PROJECT.md: PKP2NX Private Cloud Server (`pkp2nx-cloud-server`)

The working guide for this repository: what it is, where things live, how to add things, how to build and check.
For agents and for the owner. The owner's global rules come first; this file only adds what is true for this
project. Current state and decisions live in the owner's handoff, not here.

## 1. What the project is
A self-hosted LAN stand-in for the online services the game's Cloud Islands feature uses, for PKP2NX players:
matchmaking, island storage, a UDP STUN responder and an optional `/pkp/island-time` endpoint. It runs as a Docker
container (also as an Unraid template) or as plain Python next to an emulator. Derived from
Raikaru/pokopia-cloud-server (`upstream` remote, fetch only). Public repository, GPL-3.0-or-later.

## 2. Where things live
| Path | What | Notes |
|---|---|---|
| `server.py` | The server: gRPC over HTTP/2 on the TLS ports, island storage, STUN, relay, `/pkp/island-time` | upstream file; our changes carry dated notices at the top |
| `portal.py` | Account portal: passkey (and optional Discord) accounts, launcher linking | |
| `launcher.py` | PC launcher: links a PC to an account and starts the emulator | |
| `lan.py` | `launcher.py lan`: home-network mode for the emulator, no account | passes the connection to the server unchanged |
| `emulator_download.py` | Installs the emulator build from its public GitHub releases | asks the player first |
| `campaign_*.py` | Experimental shared story campaigns (`campaign_api.py` is not wired in) | |
| `snapshot.py`, `backup.py` | Consistent server snapshots; backup of a server host over SSH | |
| `entrypoint.sh`, `Dockerfile`, `docker-compose.yml` | Container start (makes certificates on first start), image, compose example | image copies only `server.py`, `campaign_store.py` |
| `unraid/pkp2nx-cloud-server.xml` | Unraid template | |
| `ca.cnf`, `server.cnf` | OpenSSL configs for the operator's own certificates | |
| `test_*.py` | Tests (`unittest`), one per module | |
| `docs/SETUP.md` | Setup guide for players, every kind of home server | pkp2nx.com/cloud-server forwards here |
| `docs/server-operations.md` | Operator guide | |
| `data/`, keys and certificates, `*.db`, `*.log`, `*.tar.gz` | Server state and secrets | git-ignored, never commit |

## 3. Shared helpers: use the one that exists
| Need | Use (file and function) |
|---|---|
| Island time GET/PUT | `server.py`, `pkp_island_time` (stored in `pkp_island_time.json` next to the store) |
| Island and blob storage | `server.py` storage routes (`/upload/<id>`, `/download/<id>`) |
| Campaign checkpoints and who may use them | `campaign_store.py` (`CampaignStore`, `CampaignRegistry`) |
| Server snapshot | `snapshot.py` (needs `server.py --snapshot-socket`) |
| Emulator install | `emulator_download.py`, `download_emulator(home, check)` |
| Command-line options | `argparse` block at the end of `server.py` |

## 4. How to add things
1. **A server route or option:** change `server.py`, add a dated line to the modification notice at its top
   (GPLv3 section 5(a)), add a test in the matching `test_*.py`, describe it in `docs/server-operations.md`.
2. **A setting for the container:** an environment variable in `entrypoint.sh`, the same in `docker-compose.yml`
   and `unraid/pkp2nx-cloud-server.xml`, and in `README.md`.
3. **A new file the image needs:** add it to the `COPY` line in `Dockerfile`.
4. **A new kind of stored data:** list it under "What is stored" and "Never share or commit" in
   `docs/server-operations.md`, and add a `.gitignore` rule when it holds user data.

## 5. Project-only rules
- Our changes to upstream files are marked with dated notices (README, "Credits").
- Example addresses in docs and configs use placeholders such as `192.168.1.50` (README) and must stay examples.
- Never commit keys, certificates, `data/`, account databases, snapshots or logs (`.gitignore` says why for each).
- Line endings are LF (all tracked files).
- The README is for beginners on a home network: no public domain, port forwarding or tunnel needed.

## 6. Build and verify
The image `ghcr.io/jerbanpls/pkp2nx-cloud-server` (x86-64 and 64-bit ARM, public) is built and published by
`.github/workflows/image.yml`. A changed image file on `main` publishes `:experimental` only; `:latest`, the main
release, moves only by hand from the Actions tab with "latest" chosen (since 2026-12-25).

From the repository root:

```bash
pip install -r requirements.txt                      # server; portal: requirements-portal.txt, launcher: requirements-launcher.txt
python3 -m unittest discover -p 'test_*.py'          # all tests
docker compose up --build                            # container (edit SERVER_IP in docker-compose.yml first)
python3 server.py --help                             # options
```

Done here means the tests pass and a person has joined a Cloud Island from a real console (or emulator) against a
server they started, as the README steps say. The ops guide records what was tested and what was not.

## 7. Document map
| File | For |
|---|---|
| `README.md` | Front page in the same layout as PKP2NX and PKPal: short start, settings, legal notice, credits, licence |
| `docs/SETUP.md` | Full setup guide, step by step, and common problems |
| `docs/server-operations.md` | Operator guide: protocols, storage, limits, backups, exposure, accounts, security |
| `LICENSE` | GPL-3.0-or-later |
| `unraid/pkp2nx-cloud-server.xml` | Unraid template |

## 8. Open questions
- `docs/server-operations.md` describes the upstream emulator setup (tested on one PC, bound to 127.0.0.1); the
  console LAN setup in the README is the PKP2NX use. Which should a test follow?
- There is no `THIRD_PARTY.md`; dependencies are only in the `requirements*.txt` files.
- Where this project's handoff lives (none in the tracked tree).
