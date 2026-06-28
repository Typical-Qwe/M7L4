import pytest
import sqlite3
import os

from registration.registration import (
    create_db,
    add_user,
    authenticate_user,
    display_users
)

@pytest.fixture(scope="function")
def setup_database():
    if os.path.exists("users.db"):
        os.remove("users.db")

    create_db()

    yield

    if os.path.exists("users.db"):
        os.remove("users.db")

@pytest.fixture
def connection():
    conn = sqlite3.connect("users.db")
    yield conn
    conn.close()

def test_create_db(setup_database, connection):
    cursor = connection.cursor()

    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
    )

    assert cursor.fetchone() is not None


def test_add_new_user(setup_database, connection):
    result = add_user(
        "alex",
        "alex@mail.com",
        "12345"
    )

    assert result is True

    cursor = connection.cursor()
    cursor.execute(
        "SELECT username FROM users WHERE username='alex'"
    )

    assert cursor.fetchone()[0] == "alex"

def test_add_existing_user(setup_database):
    add_user(
        "alex",
        "alex@mail.com",
        "12345"
    )

    result = add_user(
        "alex",
        "another@mail.com",
        "55555"
    )

    assert result is False

def test_success_authentication(setup_database):

    add_user(
        "user1",
        "user1@mail.com",
        "pass"
    )

    result = authenticate_user(
        "user1",
        "pass"
    )

    assert result is True

def test_wrong_password(setup_database):

    add_user(
        "user1",
        "user1@mail.com",
        "pass"
    )


    result = authenticate_user(
        "user1",
        "wrong"
    )

    assert result is False

def test_wrong_username(setup_database):

    result = authenticate_user(
        "unknown",
        "123"
    )

    assert result is False

def test_display_users(setup_database, capsys):

    add_user(
        "test",
        "test@mail.com",
        "123"
    )

    display_users()
    output = capsys.readouterr().out

    assert "test" in output