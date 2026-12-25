"""Home-network mode for the emulator: no portal, no account, no device certificate (launcher.py lan).

A server in local mode (INSECURE_NO_AUTH=1 or HTTP_PORT, the mode a home network of Switch consoles uses) needs nothing from the
emulator but its own CA and a way in. The emulator resolves the Cloud Islands names only to a 127.x gateway and rewrites only port 443
to the gateway port, so this runs a plain TCP forwarder on 127.0.0.1:GATEWAY_PORT to the server's TLS port: the emulator's TLS goes
through untouched and is checked against the server's own CA (private_server_ca). The emulator allows game traffic between players
only to its relay, so islands shared with other players need the server's TURN relay (--relay, the address and ports the server's
coturn uses); without one the emulator can still create, upload and load its own island.

The server must be on the home network (private, link-local or carrier-grade NAT range): this mode authenticates nobody.
"""

from __future__ import annotations

import argparse
import asyncio
import ipaddress
import sys
from pathlib import Path

from cryptography import x509

import launcher
from launcher import (CHUNK, CONNECT_TIMEOUT_SECONDS, GATEWAY_ADDRESS, GATEWAY_PORT, emulator_settings, log, pipe,
                      write_emulator_settings, write_file)

SERVER_CA_NAME = "pkp2nx-lan-server-ca.der"
HOME_RANGES = [ipaddress.ip_network(net) for net in (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "169.254.0.0/16", "100.64.0.0/10")]


def check_home_address(address: str) -> str:
    """`address` if it is an IPv4 address on a home network (or a Tailscale address); exits otherwise."""
    try:
        ip = ipaddress.IPv4Address(address)
    except ValueError:
        sys.exit(f"{address} is not an IPv4 address: give the server's home network address, for example 192.168.1.50.")
    if not any(ip in net for net in HOME_RANGES):
        sys.exit(f"{address} is not a home network address. This mode authenticates nobody: use it only with a server on "
                 "your own network.")
    return address


def read_server_ca(path: Path) -> bytes:
    """The server's CA certificate (DER, as the server writes /certs/ca.der); exits if it is not one."""
    try:
        data = path.read_bytes()
        cert = x509.load_der_x509_certificate(data)
    except (OSError, ValueError) as exc:
        sys.exit(f"{path} is not the server's ca.der (a DER certificate): {exc}")
    try:
        is_ca = cert.extensions.get_extension_for_class(x509.BasicConstraints).value.ca
    except x509.ExtensionNotFound:
        is_ca = False
    if not is_ca:
        sys.exit(f"{path} is a certificate but not a CA: copy the server's ca.der, not server.crt.")
    return data


def configure_lan(user_dir: Path, server_ca: bytes, relay: str, config_dir: Path | None = None) -> None:
    """Installs the server's CA in the emulator profile and sets the [Services] keys that send the game to the forwarder."""
    ca_path = user_dir / "certs" / SERVER_CA_NAME
    if not ca_path.is_file() or ca_path.read_bytes() != server_ca:
        ca_path.parent.mkdir(parents=True, exist_ok=True)
        write_file(ca_path, server_ca)
        print(f"Installed the server's CA as {ca_path}.")
    write_emulator_settings((config_dir or user_dir / "config") / "qt-config.ini", emulator_settings(ca_path, relay))


async def start_forwarder(server: str, server_port: int, listen: str = GATEWAY_ADDRESS,
                          port: int = GATEWAY_PORT) -> asyncio.AbstractServer:
    """Listens on `listen`:`port` and passes each connection unchanged to `server`:`server_port`."""
    async def on_connection(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            remote_reader, remote_writer = await asyncio.wait_for(
                asyncio.open_connection(server, server_port, limit=CHUNK), CONNECT_TIMEOUT_SECONDS)
        except (OSError, asyncio.TimeoutError) as exc:
            log.warning("could not connect to %s:%d: %s", server, server_port, exc)
            writer.close()
            return
        tasks = [asyncio.create_task(pipe(reader, remote_writer)), asyncio.create_task(pipe(remote_reader, writer))]
        try:
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for task in tasks:
                task.cancel()
            remote_writer.close()
            writer.close()

    try:
        forwarder = await asyncio.start_server(on_connection, listen, port)
    except OSError as exc:
        sys.exit(f"Cannot listen on {listen}:{port}: {exc}. Another program (the account gateway, a local server.py) is "
                 "using that port; close it and try again.")
    log.info("forwarding %s:%d to %s:%d", listen, port, server, server_port)
    return forwarder


async def run_forwarder(server: str, server_port: int) -> None:
    await start_forwarder(server, server_port)
    # Short sleeps keep Ctrl+C responsive on Windows.
    while True:
        await asyncio.sleep(1)


def lan(args: argparse.Namespace) -> None:
    server = check_home_address(args.server)
    relay = launcher.check_relay(args.relay) if args.relay else ""
    if args.user_dir is not None:
        if not args.user_dir.is_dir():
            sys.exit(f"{args.user_dir} is not a directory")
        if args.ca is None:
            sys.exit("--ca is needed with --user-dir: the server's ca.der.")
        print("The emulator that uses this directory must be closed: it saves its settings when it exits.")
        try:
            configure_lan(args.user_dir, read_server_ca(args.ca), relay)
        except OSError as exc:
            sys.exit(f"Cannot set up the emulator profile in {args.user_dir}: {exc}")
        print(f"{args.user_dir} sends the game to {GATEWAY_ADDRESS}:{GATEWAY_PORT}, forwarded to {server}:{args.server_port}.")
        if not relay:
            print("No relay: the emulator can use its own island, but visits with other players need the server's TURN "
                  "relay (--relay).")
    if args.configure_only:
        return
    print(f"Forwarding the game to {server}:{args.server_port}. Keep this window open while you play; Ctrl+C stops it.")
    try:
        asyncio.run(run_forwarder(server, args.server_port))
    except KeyboardInterrupt:
        pass


def add_parser(commands) -> None:
    parser = commands.add_parser("lan", help="home network: no account; set up the emulator for a server on this network "
                                             "and forward the game to it")
    parser.add_argument("--server", required=True, help="the server's home network address, for example 192.168.1.50")
    parser.add_argument("--server-port", type=int, default=443, help="the server's TLS port (default 443)")
    parser.add_argument("--ca", type=Path, help="the server's ca.der (needed with --user-dir)")
    parser.add_argument("--user-dir", type=Path, help="the emulator's user directory to set up (once; leave it out to "
                                                      "only forward)")
    parser.add_argument("--relay", help="the server's TURN relay as IPv4:port[,first-last], for example "
                                        "192.168.1.50:3479,49160-49200")
    parser.add_argument("--configure-only", action="store_true", help="set up the emulator and exit without forwarding")
