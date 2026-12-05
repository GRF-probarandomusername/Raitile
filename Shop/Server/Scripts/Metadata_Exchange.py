"""Client-side access to the authenticated server metadata protocol."""

import argparse
import json
from pathlib import Path
import socket
import ssl
import sys
from typing import Any

if __package__:
    from . import Server_Discovery as discovery
    from .Error_Codes import ErrorCode, ServerError
else:
    import Server_Discovery as discovery
    from Error_Codes import ErrorCode, ServerError

client_ca_file = (
    Path(__file__).resolve().parent.parent.parent
    / "Client"
    / "Public key"
    / "ca.crt"
)


def create_client_tls_context(
    certificate_file: Path,
    private_key_file: Path,
    ca_file: Path,
) -> ssl.SSLContext:
    context = ssl.create_default_context(
        ssl.Purpose.SERVER_AUTH,
        cafile=str(ca_file),
    )
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(
        certfile=str(certificate_file),
        keyfile=str(private_key_file),
    )
    return context


def send_request(
    server_name: str,
    server_ip: str,
    message: dict[str, Any],
    tls_context: ssl.SSLContext,
    port: int = discovery.DISCOVERY_PORT,
) -> dict[str, Any]:
    with socket.create_connection(
        (server_ip, port),
        timeout=discovery.CONNECTION_TIMEOUT_SECONDS,
    ) as raw_connection:
        with tls_context.wrap_socket(
            raw_connection,
            server_hostname=server_name,
        ) as connection:
            discovery.send_json(connection, message)
            response = discovery.receive_json(connection)

    if response is None:
        raise ServerError(ErrorCode.CONNECTION_LOST, "Server closed before returning a response.")
    if response.get("status") != "OK":
        try:
            code = ErrorCode(response.get("code"))
        except (ValueError, TypeError):
            code = ErrorCode.INVALID_REQUEST
        raise ServerError(code, str(response.get("message", "Server rejected the request.")))
    return response


def register_user(
    server_name: str,
    server_ip: str,
    user_name: str,
    tls_context: ssl.SSLContext,
    port: int = discovery.DISCOVERY_PORT,
) -> dict[str, Any]:
    return send_request(
        server_name,
        server_ip,
        {"action": "REGISTER_USER", "name": user_name},
        tls_context,
        port,
    )


def get_game_catalog(
    server_name: str,
    server_ip: str,
    user_name: str,
    tls_context: ssl.SSLContext,
    port: int = discovery.DISCOVERY_PORT,
) -> dict[str, dict[str, Any]]:
    games: dict[str, dict[str, Any]] = {}
    cursor: str | None = None
    while True:
        response = send_request(
            server_name,
            server_ip,
            {
                "action": "GET_GAME_CATALOG",
                "name": user_name,
                "cursor": cursor,
            },
            tls_context,
            port,
        )
        page = discovery.validate_game_registry(response.get("games"))
        if any(game_id in games for game_id in page):
            raise ServerError(
                ErrorCode.INVALID_REQUEST,
                "Game catalog pagination returned duplicate IDs.",
            )
        games.update(page)

        next_cursor = response.get("next_cursor")
        if next_cursor is None:
            return games
        if not isinstance(next_cursor, str) or next_cursor not in page:
            raise ServerError(ErrorCode.INVALID_REQUEST, "Game catalog cursor is invalid.")
        cursor = next_cursor


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Register a user and retrieve a game catalog over mutual TLS."
    )
    parser.add_argument("action", choices=("register-user", "catalog"))
    parser.add_argument("--server-name", required=True)
    parser.add_argument("--server-ip", required=True)
    parser.add_argument("--user-name", required=True)
    parser.add_argument("--certificate", type=Path, required=True)
    parser.add_argument("--private-key", type=Path, required=True)
    parser.add_argument("--ca", type=Path, default=client_ca_file)
    parser.add_argument("--port", type=int, default=discovery.DISCOVERY_PORT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        tls_context = create_client_tls_context(
            args.certificate,
            args.private_key,
            args.ca,
        )

        if args.action == "register-user":
            response = register_user(
                args.server_name,
                args.server_ip,
                args.user_name,
                tls_context,
                args.port,
            )
            print(json.dumps(response, separators=(",", ":")))
            return 0

        register_user(
            args.server_name,
            args.server_ip,
            args.user_name,
            tls_context,
            args.port,
        )
        games = get_game_catalog(
            args.server_name,
            args.server_ip,
            args.user_name,
            tls_context,
            args.port,
        )
        output = json.dumps(games, indent=4)
        if args.output is None:
            print(output)
        else:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(output + "\n", encoding="utf-8")
        return 0
    except ServerError as error:
        print(str(error), file=sys.stderr)
        return 1
    except (OSError, ssl.SSLError) as error:
        print(f"[{ErrorCode.CONNECTION_LOST.value}] {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
