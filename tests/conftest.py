import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["LLM_BACKEND"] = "none"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password


@pytest.fixture()
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    S = sessionmaker(bind=engine, expire_on_commit=False)
    with S() as s:
        for name, role in (("admin1", "admin"), ("doc1", "clinician"), ("view1", "viewer")):
            s.add(User(username=name, password_hash=hash_password("pw-" + name + "-long"), role=role))
        s.commit()
        yield s


@pytest.fixture()
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture()
def login(client):
    def _login(name: str) -> dict:
        r = client.post("/auth/login", json={"username": name, "password": f"pw-{name}-long"})
        assert r.status_code == 200
        return {"Authorization": "Bearer " + r.json()["access_token"]}

    return _login
