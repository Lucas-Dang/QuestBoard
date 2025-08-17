import pytest
import socket
import safety  # ensure monkey-patch active


def test_block_remote_host():
    s = socket.socket()
    with pytest.raises(RuntimeError):
        s.connect(("8.8.8.8", 53))  # should be blocked by guard


def test_allow_localhost_connect():
    s = socket.socket()
    # Success OR ConnectionRefusedError are both OK.
    # Only a RuntimeError from our guard would be bad.
    try:
        s.connect(("localhost", 80))  # no server needed; just ensure not blocked
    except ConnectionRefusedError:
        pass  # allowed: OS refused, but our guard did not block
    except RuntimeError:
        pytest.fail("Localhost connect was blocked by safety guard")


def test_allow_localhost_connect_ex():
    s = socket.socket()
    try:
        rc = s.connect_ex(("localhost", 80))
        assert isinstance(rc, int)  # should return errno int, not raise RuntimeError
    except RuntimeError:
        pytest.fail("Localhost connect_ex was blocked by safety guard")
