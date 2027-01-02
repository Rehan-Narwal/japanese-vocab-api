import os

import pytest
from dotenv import load_dotenv
from sqlalchemy.engine import make_url

load_dotenv()

# 1. Safety net: refuse to run unless we are clearly pointed at a test database.
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL must be set in .env")

db_name = make_url(TEST_DATABASE_URL).database or ""
if "test" not in db_name:
    raise RuntimeError(
        f"Refusing to run: database name '{db_name}' does not contain 'test'."
    )

# 2. Point the whole app at the test database BEFORE importing it.
#    database.py reads DATABASE_URL and builds its engine the moment it is imported.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
from database import Base, engine  # noqa: E402


@pytest.fixture(autouse=True)
def clean_tables():
    """Every test starts with empty tables."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    """Register and log in a test user, return the Authorization header."""
    user = {"username": "tester", "email": "tester@example.com", "password": "secret123"}
    client.post("/register", json=user)
    response = client.post(
        "/login", json={"email": user["email"], "password": user["password"]}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def fake_jisho(monkeypatch):
    """Replace the real Jisho call with a fixed answer: a word with no kanji form."""

    words = {
        "sayonara": {"japanese": "", "reading": "さよなら", "meaning": "goodbye"},
        "arigatou": {"japanese": "", "reading": "ありがとう", "meaning": "thanks"},
        "suru": {"japanese": "為る", "reading": "する", "meaning": "to do"},
    }

    def fake_fetch(word):
        return words[word]  

    monkeypatch.setattr(main, "fetch_jisho_word", fake_fetch)