PATIENT = {"full_name": "Nguyen Test", "dob": "1990-06-15", "sex": "F"}


def meas(marker, value, source="lab"):
    return {"source": source, "marker": marker, "value": value, "taken_at": "2026-12-01T08:00:00Z"}


def test_requires_auth(client):
    assert client.get("/patients").status_code == 401
    assert client.get("/patients", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_bad_login_is_audited(client, login):
    assert client.post("/auth/login", json={"username": "doc1", "password": "wrong"}).status_code == 401
    rows = client.get("/admin/audit", headers=login("admin1")).json()
    assert any(r["action"] == "login_failed" for r in rows)


def test_role_matrix(client, login):
    doc, view, adm = login("doc1"), login("view1"), login("admin1")
    assert client.post("/patients", json=PATIENT, headers=view).status_code == 403
    assert client.post("/patients", json=PATIENT, headers=doc).status_code == 201
    assert client.get("/patients", headers=view).status_code == 200
    assert client.get("/admin/audit", headers=doc).status_code == 403
    assert client.get("/admin/audit", headers=adm).status_code == 200


def test_validation(client, login):
    doc = login("doc1")
    assert client.post("/patients", json={**PATIENT, "sex": "X"}, headers=doc).status_code == 422
    assert client.get("/patients/999", headers=doc).status_code == 404


def test_appointment_flow(client, login):
    doc = login("doc1")
    pid = client.post("/patients", json=PATIENT, headers=doc).json()["id"]
    a = {"patient_id": pid, "start_at": "2026-12-20T09:00:00Z", "reason": "Check-up"}
    assert client.post("/appointments", json=a, headers=doc).status_code == 201
    got = client.get(f"/patients/{pid}/appointments", headers=doc).json()
    assert len(got) == 1 and got[0]["status"] == "scheduled"
    assert client.post("/appointments", json={**a, "patient_id": 999}, headers=doc).status_code == 404


def test_report_end_to_end(client, login):
    doc, view = login("doc1"), login("view1")
    pid = client.post("/patients", json=PATIENT, headers=doc).json()["id"]
    assert client.post(f"/patients/{pid}/reports", headers=doc).status_code == 422  # no data yet
    for m in (meas("glucose", 118), meas("resting_hr", 60, "wearable")):
        assert client.post(f"/patients/{pid}/measurements", json=m, headers=doc).status_code == 201
    assert client.post(f"/patients/{pid}/reports", headers=view).status_code == 403
    r = client.post(f"/patients/{pid}/reports", headers=doc)
    assert r.status_code == 201
    body = r.json()
    assert body["content"]["flags"] == ["Fasting glucose: 118 mg/dL (high)"]
    assert "outside the reference range" in body["summary"]
    assert len(client.get(f"/patients/{pid}/reports", headers=view).json()) == 1


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_refuses_default_secret_on_real_db():
    import pytest
    from app.config import Settings, check_production_settings

    with pytest.raises(RuntimeError):
        check_production_settings(Settings(database_url="postgresql+psycopg://x/y", jwt_secret="change-me"))
    check_production_settings(Settings(database_url="postgresql+psycopg://x/y", jwt_secret="x" * 40))
