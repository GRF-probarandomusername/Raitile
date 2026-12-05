import json
from pathlib import Path
import socket
import ssl
import struct
import tempfile
import unittest
from unittest.mock import patch

from Server.Scripts import Server_Discovery as discovery
from Server.Scripts.Error_Codes import ErrorCode, ServerError
from Server.Scripts import Metadata_Exchange as metadata_exchange


class AuthenticatedSocket:
    def __init__(self, connection: socket.socket, certificate: dict[str, object]):
        self.connection = connection
        self.certificate = certificate

    def recv(self, size: int) -> bytes:
        return self.connection.recv(size)

    def sendall(self, data: bytes) -> None:
        self.connection.sendall(data)

    def getpeercert(self) -> dict[str, object]:
        return self.certificate


class MetadataExchangeTests(unittest.TestCase):
    def test_merge_adds_new_entries_and_rejects_conflicts(self) -> None:
        merged = discovery.merge_registry(
            {"alice": "192.0.2.1"},
            {"bob": "192.0.2.2"},
            "users",
        )
        self.assertEqual(merged, {"alice": "192.0.2.1", "bob": "192.0.2.2"})

        with self.assertRaises(ServerError) as raised:
            discovery.merge_registry(
                {"alice": "192.0.2.1"},
                {"alice": "192.0.2.9"},
                "users",
            )
        self.assertEqual(raised.exception.code, ErrorCode.INVALID_REQUEST)

    def test_game_registry_requires_display_name_and_host_server(self) -> None:
        valid = {"game-1": {"name": "Example", "server": "shop-1"}}
        self.assertEqual(discovery.validate_game_registry(valid), valid)

        with self.assertRaises(ServerError):
            discovery.validate_game_registry({"game-1": {"name": "Example"}})

    def test_registered_user_can_fetch_a_catalog_page(self) -> None:
        state = discovery.DiscoveryState(
            known_users={"alice": "192.0.2.10"},
            known_servers={"shop": "192.0.2.20"},
            known_games={
                "game-a": {"name": "A", "server": "shop"},
                "game-b": {"name": "B", "server": "shop"},
                "game-c": {"name": "C", "server": "shop"},
            },
        )
        client_socket, server_socket = socket.socketpair()
        try:
            request = {
                "action": "GET_GAME_CATALOG",
                "name": "alice",
                "limit": 2,
            }
            payload = json.dumps(request).encode("utf-8")
            client_socket.sendall(struct.pack("!I", len(payload)) + payload)
            authenticated = AuthenticatedSocket(
                server_socket,
                {"subjectAltName": (("DNS", "alice"),)},
            )

            discovery.handle_peer_message(
                authenticated,
                ("192.0.2.10", 1234),
                state,
            )

            response = discovery.receive_json(client_socket)
            self.assertEqual(list(response["games"]), ["game-a", "game-b"])
            self.assertEqual(response["games"]["game-a"]["server_ip"], "192.0.2.20")
            self.assertEqual(response["next_cursor"], "game-b")
        finally:
            client_socket.close()
            server_socket.close()

    def test_unregistered_user_cannot_fetch_catalog(self) -> None:
        state = discovery.DiscoveryState(
            known_users={},
            known_servers={},
            known_games={},
        )
        client_socket, server_socket = socket.socketpair()
        try:
            request = {"action": "GET_GAME_CATALOG", "name": "alice"}
            payload = json.dumps(request).encode("utf-8")
            client_socket.sendall(struct.pack("!I", len(payload)) + payload)
            authenticated = AuthenticatedSocket(
                server_socket,
                {"subjectAltName": (("DNS", "alice"),)},
            )

            with self.assertRaises(ServerError):
                discovery.handle_peer_message(
                    authenticated,
                    ("192.0.2.10", 1234),
                    state,
                )
        finally:
            client_socket.close()
            server_socket.close()

    def test_user_registration_does_not_return_server_registries(self) -> None:
        state = discovery.DiscoveryState(
            known_users={},
            known_servers={"private-server": "192.0.2.20"},
            known_games={},
        )
        client_socket, server_socket = socket.socketpair()
        try:
            request = {"action": "REGISTER_USER", "name": "alice"}
            payload = json.dumps(request).encode("utf-8")
            client_socket.sendall(struct.pack("!I", len(payload)) + payload)
            authenticated = AuthenticatedSocket(
                server_socket,
                {"subjectAltName": (("DNS", "alice"),)},
            )
            with tempfile.TemporaryDirectory() as temporary_directory:
                users_file = Path(temporary_directory) / "known_users.json"
                with patch.object(discovery, "known_users_file", users_file):
                    discovery.handle_peer_message(
                        authenticated,
                        ("192.0.2.10", 1234),
                        state,
                    )

            response = discovery.receive_json(client_socket)
            self.assertEqual(response, {"status": "OK"})
            self.assertEqual(state.known_users, {"alice": "192.0.2.10"})
        finally:
            client_socket.close()
            server_socket.close()

    def test_unknown_certificate_cannot_register_as_server(self) -> None:
        state = discovery.DiscoveryState(
            known_users={},
            known_servers={},
            known_games={},
        )
        client_socket, server_socket = socket.socketpair()
        try:
            request = {"action": "REGISTER_SERVER", "name": "untrusted-server"}
            payload = json.dumps(request).encode("utf-8")
            client_socket.sendall(struct.pack("!I", len(payload)) + payload)
            authenticated = AuthenticatedSocket(
                server_socket,
                {"subjectAltName": (("DNS", "untrusted-server"),)},
            )
            with self.assertRaises(ServerError):
                discovery.handle_peer_message(
                    authenticated,
                    ("192.0.2.10", 1234),
                    state,
                )
            self.assertEqual(state.known_servers, {})
        finally:
            client_socket.close()
            server_socket.close()

    def test_registered_server_can_register_and_receive_metadata(self) -> None:
        state = discovery.DiscoveryState(
            known_users={"alice": "192.0.2.10"},
            known_servers={"shop": "192.0.2.20"},
            known_games={"game-1": {"name": "One", "server": "shop"}},
        )
        client_socket, server_socket = socket.socketpair()
        try:
            request = {"action": "REGISTER_SERVER", "name": "shop"}
            payload = json.dumps(request).encode("utf-8")
            client_socket.sendall(struct.pack("!I", len(payload)) + payload)
            authenticated = AuthenticatedSocket(
                server_socket,
                {"subjectAltName": (("DNS", "shop"),)},
            )
            with tempfile.TemporaryDirectory() as temporary_directory:
                servers_file = Path(temporary_directory) / "known_servers.json"
                with patch.object(discovery, "known_servers_file", servers_file):
                    discovery.handle_peer_message(
                        authenticated,
                        ("192.0.2.20", 1234),
                        state,
                    )

            response = discovery.receive_json(client_socket)
            self.assertEqual(response["status"], "OK")
            self.assertIn("games", response)
            self.assertIn("alice", response["users"])
        finally:
            client_socket.close()
            server_socket.close()

    def test_client_collects_catalog_across_pages(self) -> None:
        pages = [
            {
                "status": "OK",
                "games": {"game-a": {"name": "A", "server": "shop"}},
                "next_cursor": "game-a",
            },
            {
                "status": "OK",
                "games": {"game-b": {"name": "B", "server": "shop"}},
                "next_cursor": None,
            },
        ]
        with patch.object(metadata_exchange, "send_request", side_effect=pages):
            catalog = metadata_exchange.get_game_catalog(
                "shop",
                "192.0.2.20",
                "alice",
                ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT),
            )
        self.assertEqual(list(catalog), ["game-a", "game-b"])

    def test_peer_sync_merges_all_lists_and_rejects_conflicts_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            state = discovery.DiscoveryState(
                known_users={"alice": "192.0.2.10"},
                known_servers={"local": "192.0.2.1"},
                known_games={"game-1": {"name": "One", "server": "local"}},
            )
            response = {
                "users": {"bob": "192.0.2.11"},
                "servers": {"remote": "192.0.2.2"},
                "games": {"game-2": {"name": "Two", "server": "remote"}},
            }
            with (
                patch.object(discovery, "known_users_file", temp / "known_users.json"),
                patch.object(discovery, "known_servers_file", temp / "known_servers.json"),
                patch.object(discovery, "known_games_file", temp / "known_games.json"),
            ):
                changed = discovery.merge_remote_metadata(
                    state,
                    "remote",
                    "192.0.2.2",
                    response,
                )
                self.assertEqual(changed, (True, True, True))
                self.assertIn("bob", state.known_users)
                self.assertIn("game-2", state.known_games)

                with self.assertRaises(ServerError):
                    discovery.merge_remote_metadata(
                        state,
                        "remote",
                        "192.0.2.2",
                        {
                            **response,
                            "users": {
                                **response["users"],
                                "charlie": "192.0.2.12",
                            },
                            "servers": {
                                **response["servers"],
                                "another": "192.0.2.3",
                            },
                            "games": {"game-1": {"name": "Changed", "server": "remote"}},
                        },
                    )
                self.assertEqual(
                    state.known_games["game-1"],
                    {"name": "One", "server": "local"},
                )
                self.assertNotIn("charlie", state.known_users)
                self.assertNotIn("another", state.known_servers)


if __name__ == "__main__":
    unittest.main()
