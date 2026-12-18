"""Local LLM (Ollama) summary of a structured report, with a deterministic fallback.

Only the de-identified structured report is ever sent to the model, and the
model runs on our own server, so health data never leaves the network.
"""
import logging

import httpx

from .config import settings

log = logging.getLogger("medprofile.llm")

PROMPT = (
    "You are assisting a clinician. Summarise this structured health report in at most "
    "5 short bullet points. Mention only what is in the data. Do not diagnose and do not "
    "give treatment advice. If data is missing, say so.\n\nREPORT (JSON):\n{report}"
)


def fallback_summary(report: dict) -> str:
    flags = report["flags"]
    if not flags:
        head = "All measured markers are within the reference ranges."
    else:
        head = f"{len(flags)} marker(s) outside the reference range: " + "; ".join(flags) + "."
    if report["missing_markers"]:
        head += f" Not measured: {', '.join(report['missing_markers'])}."
    return head


def summarize(report: dict, client: httpx.Client | None = None) -> str:
    if settings.llm_backend != "ollama":
        return fallback_summary(report)
    import json

    body = {"model": settings.ollama_model, "stream": False,
            "prompt": PROMPT.format(report=json.dumps(report, ensure_ascii=False))}
    try:
        own = client is None
        client = client or httpx.Client(timeout=settings.llm_timeout_s)
        try:
            r = client.post(f"{settings.ollama_url}/api/generate", json=body)
            r.raise_for_status()
            text = r.json().get("response", "").strip()
        finally:
            if own:
                client.close()
        return text or fallback_summary(report)
    except (httpx.HTTPError, ValueError) as e:
        log.warning("LLM unavailable, using fallback: %s", e)
        return fallback_summary(report)
