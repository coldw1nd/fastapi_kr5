import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import db

@pytest.fixture(autouse=True)
def clear_storage():
    db.clear()

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c