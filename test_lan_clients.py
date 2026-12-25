"""Contract tests for a trusted-home-network server shared by different kinds of clients.

One server without client certificates (INSECURE_NO_AUTH=1 or HTTP_PORT, the mode a LAN of Switch consoles uses) also serves
static-recompilation builds on phones and handhelds and an emulator. Each sends the same unsigned id token, with its own subject:
a console its account id, a recompilation build an id per install, the emulator an id per profile. These drive server.Backend and
server.Storage directly, as test_client_auth does, with no principal (no device certificate). Run from this directory:

    python -m unittest test_lan_clients
"""

from __future__ import annotations

import base64
import json
import tempfile
import unittest
from pathlib import Path

import server
from server import Msg, encode

TENANT = "tenants/t-test"
SESSION_ID = ":K5Y67P9D4Q8V"  # Synthetic host session identifier.
PASSWORD = "H4N7Q2"


def text(value: str) -> bytes:
    return encode((7, value))  # common.Value string_value


def id_token(subject: str) -> str:
    """The unsigned network service id token the clients send: header {"alg":"none","typ":"JWT"}, payload {"sub": ...}."""
    def part(value: dict) -> str:
        return base64.urlsafe_b64encode(json.dumps(value, separators=(",", ":")).encode()).rstrip(b"=").decode()
    return f"{part({'alg': 'none', 'typ': 'JWT'})}.{part({'sub': subject})}."


def update(name: str, fields: dict[str, bytes]) -> bytes:
    """A Ugcstore WriteOperation that replaces a document."""
    return encode((1, encode((1, encode((1, name), (2, server.encode_map(fields)))))))


class LanClient:
    """One device on the home network: no device certificate, only its id token."""

    def __init__(self, backend: server.Backend, subject: str, address: str):
        self.backend = backend
        self.address = address
        request = encode((1, "tenants/current"), (2, 1), (3, encode((1, id_token(subject)))))
        response = Msg(backend.issue_prearranged_user_token(self.call(token=""), Msg(request)))
        self.user = response.get_msg(1).get_str(1)
        self.token = response.get_msg(2).get_str(2)
        self.documents = f"{TENANT}/documents/users/{self.user.rpartition('/users/')[2]}"

    def call(self, token: str | None = None) -> server.Call:
        metadata = {"npln-tenant-id": "t-test"}
        token = getattr(self, "token", "") if token is None else token
        if token:
            metadata["authorization"] = f"Bearer {token}"
        return server.Call("", metadata, None, self.address)

    def commit(self, *operations: bytes) -> bytes:
        return self.backend.commit_documents(self.call(), Msg(encode(*[(2, op) for op in operations])))

    def get(self, name: str, password: str | None = None) -> Msg:
        context = server.encode_map({"password": text(password)}) if password is not None else None
        return Msg(self.backend.get_document(self.call(), Msg(encode((1, name), (3, context)))))

    def host(self) -> server.GameSession:
        properties = server.encode_map({"string1": text(SESSION_ID)})
        ticket_request = encode((2, "tenants/current/matchmakingConfigs/MatchmakingConfigsDefault"),
                                (3, encode((1, "tenants/current/users/current"))),
                                (6, encode((6, PASSWORD), (11, properties))))
        response = self.backend.create_game_session_creation_ticket(
            self.call(), Msg(encode((1, "tenants/current"), (2, ticket_request))))
        return self.backend.tickets[Msg(response).get_str(1)].session

    def query(self) -> list[Msg]:
        request = encode((1, "tenants/current"), (6, server.encode_map({"f_string1": text(SESSION_ID)})))
        return Msg(self.backend.query_game_sessions(self.call(), Msg(request))).get_msgs(1)

    def join(self, session: server.GameSession) -> Msg:
        request = encode((1, session.name), (2, PASSWORD), (3, encode((1, "tenants/current/users/current"))))
        return Msg(self.backend.join_game_session(self.call(), Msg(request)))


class LanClientsTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = server.Store(Path(directory.name))
        self.storage = server.Storage(self.store, "http://storage.invalid")
        self.backend = server.Backend(self.store, self.storage, 4, "", 443)
        self.console = LanClient(self.backend, "0123456789abcdef", "192.168.1.21")  # console account id
        self.phone = LanClient(self.backend, "8f3e2a41c09b7d56", "192.168.1.31")    # one id per install
        self.emulator = LanClient(self.backend, "4be1d07a9c3f2e18", "192.168.1.41")  # one id per profile

    def test_each_device_is_its_own_player(self) -> None:
        users = {self.console.user, self.phone.user, self.emulator.user}
        self.assertEqual(len(users), 3)

    def test_same_device_keeps_its_player(self) -> None:
        again = LanClient(self.backend, "8f3e2a41c09b7d56", "192.168.1.32")  # same install, new address
        self.assertEqual(again.user, self.phone.user)

    def test_each_token_works(self) -> None:
        for client in (self.console, self.phone, self.emulator):
            self.backend.validate_token(client.call(), Msg())

    def test_console_island_is_found_and_joined_by_the_others(self) -> None:
        self.console.commit(
            update(f"{self.console.documents}/public/MetaData", {"owner": text("console")}),
            update(f"{self.console.documents}/private/PasswordData", {"password": text(PASSWORD)}),
            update(f"{self.console.documents}/private/SessionIDData", {"sessionID": text(SESSION_ID[1:])}),
        )
        session = self.console.host()
        for visitor in (self.phone, self.emulator):
            visitor.get(f"{self.console.documents}/private/SessionIDData", PASSWORD)
            self.assertEqual([entry.get_str(1) for entry in visitor.query()], [session.name])
            visitor.join(session)
            self.assertIn(visitor.user, session.user_sessions)

    def test_island_file_from_one_device_downloads_on_another(self) -> None:
        upload_id = self.storage.new_upload()
        target = f"/upload/{upload_id}"
        self.assertEqual(self.storage.handle("PUT", target, {}, b"island").status, 200)
        self.assertTrue(self.storage.may_download(upload_id, None))

    def test_island_time_is_shared(self) -> None:
        put = self.storage.handle("PUT", "/pkp/island-time", {}, json.dumps({"offset": 3600}).encode())
        self.assertEqual(put.status, 200)
        got = json.loads(self.storage.handle("GET", "/pkp/island-time", {}, b"").body)
        self.assertEqual(got["offset"], 3600)


if __name__ == "__main__":
    unittest.main()
