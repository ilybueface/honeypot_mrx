import pytest
import logging
from app.core.connection import Connection, Attempt


def test_connection_is_active_cannot_be_modified():
    conn = Connection(
        lure_name="ssh_lure",
        lure_type="low_interaction",
        address_of_attacker="192.168.1.50",
        port_of_attacker=22,
    )

    with pytest.raises(
        AttributeError, match="modifying the is_active attribute is not allowed"
    ):
        conn.is_active = False


def test_limit_of_connection_attempts():
    conn2 = Connection(
        lure_name="ftp_lure",
        lure_type="low_interaction",
        address_of_attacker="192.168.1.49",
        port_of_attacker=21,
        max_failed_attempts=3,
    )

    attempt = Attempt("mrx", "mrx12345", "10:36")
    conn2.add_attempt(attempt)
    conn2.add_attempt(attempt)
    conn2.add_attempt(attempt)
    conn2.add_attempt(attempt)
    assert len(conn2.attempts) == 3
    assert conn2.is_active is False


def _make_connection() -> Connection:
    return Connection(
        lure_name="ssh_lure",
        lure_type="low_interaction",
        address_of_attacker="192.168.1.50",
        port_of_attacker=22,
    )


def test_add_attempt_logs_single_info_without_password(caplog):
    conn = _make_connection()
    password = "S3cr3t-P@ssw0rd"

    with caplog.at_level(logging.INFO, logger="app.core.connection"):
        conn.add_attempt(Attempt("mrx", password, "10:36"))

    info_records = [
        r
        for r in caplog.records
        if r.name == "app.core.connection" and r.levelno == logging.INFO
    ]
    assert len(info_records) == 1

    message = info_records[0].getMessage()
    assert conn.id in message
    assert "mrx" in message
    assert password not in message


def test_long_username_is_truncated_in_log_but_stored_in_full(caplog):
    conn = _make_connection()
    long_username = "z" * 200
    limit = Connection.MAX_LOG_USERNAME_LENGTH

    with caplog.at_level(logging.INFO, logger="app.core.connection"):
        conn.add_attempt(Attempt(long_username, "pwd", "10:36"))

    info_records = [
        r
        for r in caplog.records
        if r.name == "app.core.connection" and r.levelno == logging.INFO
    ]
    assert len(info_records) == 1

    message = info_records[0].getMessage()
    assert message.count("z") <= limit
    assert "z" * limit in message
    assert "z" * (limit + 1) not in message

    assert conn.attempts[0].username == long_username
    assert len(conn.attempts[0].username) == 200
