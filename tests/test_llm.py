import httpx

from app import llm
from app.config import settings

REPORT = {"flags": ["Fasting glucose: 110 mg/dL (high)"], "missing_markers": ["crp"],
          "patient": {"age": 36, "sex": "F"}, "sections": {}}


def test_fallback_when_backend_none(monkeypatch):
    monkeypatch.setattr(settings, "llm_backend", "none")
    out = llm.summarize(REPORT)
    assert "1 marker(s) outside" in out and "crp" in out


def test_ollama_success_sends_only_deidentified_report(monkeypatch):
    monkeypatch.setattr(settings, "llm_backend", "ollama")
    seen = {}

    def handler(req: httpx.Request):
        seen["body"] = req.read().decode()
        return httpx.Response(200, json={"response": "- glucose is high"})

    out = llm.summarize(REPORT, httpx.Client(transport=httpx.MockTransport(handler)))
    assert out == "- glucose is high"
    assert "full_name" not in seen["body"]


def test_ollama_down_falls_back(monkeypatch):
    monkeypatch.setattr(settings, "llm_backend", "ollama")

    def handler(req):
        raise httpx.ConnectError("refused")

    out = llm.summarize(REPORT, httpx.Client(transport=httpx.MockTransport(handler)))
    assert "outside the reference range" in out
