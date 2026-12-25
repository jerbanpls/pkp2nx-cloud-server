"""Tests of the home-network mode of the launcher (lan.py): emulator settings, the server CA check, the forwarder.

    python -m unittest test_lan_launcher
"""

from __future__ import annotations

import asyncio
import datetime
import tempfile
import unittest
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

import lan


def certificate(is_ca: bool) -> bytes:
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now)
            .not_valid_after(now + datetime.timedelta(days=1))
            .add_extension(x509.BasicConstraints(ca=is_ca, path_length=None), critical=True)
            .sign(key, hashes.SHA256()))
    return cert.public_bytes(serialization.Encoding.DER)


class LanLauncherTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def test_home_addresses_only(self) -> None:
        for address in ("10.1.2.3", "192.168.1.50", "172.20.0.2", "100.101.102.103"):
            self.assertEqual(lan.check_home_address(address), address)
        for address in ("8.8.8.8", "203.0.113.5", "storage.example.org"):
            with self.assertRaises(SystemExit):
                lan.check_home_address(address)

    def test_server_ca_must_be_a_ca(self) -> None:
        good, leaf = self.dir / "ca.der", self.dir / "server.der"
        good.write_bytes(certificate(True))
        leaf.write_bytes(certificate(False))
        self.assertEqual(lan.read_server_ca(good), good.read_bytes())
        with self.assertRaises(SystemExit):
            lan.read_server_ca(leaf)
        (self.dir / "ca.pem").write_text("-----BEGIN CERTIFICATE-----\n")
        with self.assertRaises(SystemExit):
            lan.read_server_ca(self.dir / "ca.pem")

    def test_settings_send_the_game_to_the_forwarder(self) -> None:
        user = self.dir / "user"
        user.mkdir()
        ca = certificate(True)
        lan.configure_lan(user, ca, "192.168.1.50:3479,49160-49200")
        self.assertEqual((user / "certs" / lan.SERVER_CA_NAME).read_bytes(), ca)
        ini = (user / "config" / "qt-config.ini").read_text()
        self.assertIn("[Services]", ini)
        for line in ("private_server_enabled=true", "private_server_gateway=127.0.0.1",
                     "private_server_gateway_port=18443", "private_server_gateway\\default=false",
                     'private_server_relay="192.168.1.50:3479,49160-49200"'):
            self.assertIn(line, ini)
        self.assertIn(lan.SERVER_CA_NAME, ini)

    def test_forwarder_passes_bytes_unchanged(self) -> None:
        async def scenario() -> bytes:
            async def echo(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
                writer.write(b"server:" + await reader.read(100))
                await writer.drain()
                writer.close()
            upstream = await asyncio.start_server(echo, "127.0.0.1", 0)
            up_port = upstream.sockets[0].getsockname()[1]
            forwarder = await lan.start_forwarder("127.0.0.1", up_port, port=0)
            port = forwarder.sockets[0].getsockname()[1]
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.write(b"\x16\x03\x01hello")
            await writer.drain()
            answer = await asyncio.wait_for(reader.read(100), 5)
            writer.close()
            forwarder.close()
            upstream.close()
            return answer
        self.assertEqual(asyncio.run(scenario()), b"server:\x16\x03\x01hello")


if __name__ == "__main__":
    unittest.main()
