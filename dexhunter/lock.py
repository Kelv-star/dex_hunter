import socket
from typing import Optional

from config import INSTANCE_LOCK_PORT

_lock_socket: Optional[socket.socket] = None


def acquire_instance_lock() -> None:
    global _lock_socket
    if _lock_socket is not None:
        return

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("127.0.0.1", INSTANCE_LOCK_PORT))
        sock.listen(1)
    except OSError as exc:
        sock.close()
        raise RuntimeError(
            "Another Dex Hunter bot instance is already running."
        ) from exc

    _lock_socket = sock


def release_instance_lock() -> None:
    global _lock_socket
    if _lock_socket is None:
        return

    try:
        _lock_socket.close()
    except OSError:
        pass
    finally:
        _lock_socket = None
