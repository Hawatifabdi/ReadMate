"""AI tests use a fake provider: no key, no internet, no cost."""
import io
import json
import urllib.error

import pytest

from app import create_app
from app.services import ai_service

PASSAGE = "Do not take more than 2 tablets in 24 hours. Dr. Otieno said this on 4 May."


@pytest.fixture
def client():
    return create_app().test_client()


@pytest.fixture
def fake(monkeypatch):
    """Use the real code path, but replace the network call."""
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("AI_API_KEY", "test-key")
    monkeypatch.setenv("AI_MODEL", "gemini-3.8-flash")
    sent = {}

    def use(reply):
        def call(payload, model, api_key):
            sent.update(payload=payload, model=model, api_key=api_key)
            return reply if isinstance(reply, str) else json.dumps(reply)
        monkeypatch.setattr(ai_service, "call_gemini", call)
        return sent

    return use


def ask(client, **body):
    return client.post("/api/assist", json={"text": PASSAGE, **body})


@pytest.mark.parametrize("task", ["simplify", "explain", "summary"])
def test_text_tasks(client, fake, task):
    sent = fake({"result": "Take 2 tablets at most."})
    data = ask(client, task=task, language="sw").json
    assert data == {"task": task, "result": "Take 2 tablets at most.", "language": "sw"}
    assert "Reply in Kiswahili" in sent["payload"]["systemInstruction"]["parts"][0]["text"]


def test_voice_question(client, fake):
    sent = fake({"result": "The passage does not say.", "found_in_passage": False})
    data = ask(client, task="voice_question", question="What is the price?").json
    assert data["found_in_passage"] is False
    assert "What is the price?" in sent["payload"]["contents"][0]["parts"][0]["text"]


def test_visual_outline_in_code_fence(client, fake):
    fake('```json\n{"title": "Tablets", "steps": ["Take at most 2", "Wait 24 hours"]}\n```')
    data = ask(client, task="visual_outline").json
    assert data["title"] == "Tablets"
    assert data["steps"] == [{"id": 1, "label": "Take at most 2"}, {"id": 2, "label": "Wait 24 hours"}]
    assert data["result"] == "Tablets\n1. Take at most 2\n2. Wait 24 hours"


def test_define(client, fake):
    sent = fake({"result": "A small solid piece of medicine."})
    assert ask(client, task="define", question="tablets").status_code == 200
    assert 'Word: "tablets"' in sent["payload"]["contents"][0]["parts"][0]["text"]
    assert ask(client, task="define").status_code == 400


@pytest.mark.parametrize("task,reply", [
    ("simplify", "not json"),
    ("simplify", []),
    ("simplify", {"result": "  "}),
    ("voice_question", {"result": "Yes", "found_in_passage": "yes"}),
    ("visual_outline", {"title": "T", "steps": []}),
    ("visual_outline", {"steps": ["a"]}),
])
def test_bad_replies_are_rejected(client, fake, task, reply):
    fake(reply)
    response = ask(client, task=task, question="Why?")
    assert response.status_code == 502 and "reply" in response.json["error"]


def test_missing_key(client, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("AI_API_KEY", "")
    response = ask(client, language="sw")
    assert response.status_code == 501 and "haijaunganishwa" in response.json["error"]


def test_too_long(client, fake):
    fake({"result": "x"})
    assert client.post("/api/assist", json={"text": "a" * 20_001}).status_code == 413


@pytest.mark.parametrize("problem,status", [
    (urllib.error.HTTPError("u", 429, "", {}, io.BytesIO()), 429),
    (urllib.error.HTTPError("u", 403, "", {}, io.BytesIO()), 502),
    (urllib.error.HTTPError("u", 500, "", {}, io.BytesIO()), 502),
    (urllib.error.URLError(TimeoutError()), 504),
    (TimeoutError(), 504),
    (urllib.error.URLError("no internet"), 502),
])
def test_provider_failures(client, monkeypatch, caplog, problem, status):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("AI_API_KEY", "secret-key")

    def fail(*_args, **_kwargs):
        raise problem

    monkeypatch.setattr(ai_service.urllib.request, "urlopen", fail)
    response = ask(client)
    assert response.status_code == status and response.json["error"]
    assert "secret-key" not in response.get_data(as_text=True) + caplog.text
    assert "Otieno" not in caplog.text


@pytest.mark.parametrize("finish,ok", [("STOP", True), ("MAX_TOKENS", False)])
def test_reading_the_provider_response(monkeypatch, finish, ok):
    body = {"candidates": [{"finishReason": finish, "content": {"parts": [
        {"text": "thinking", "thought": True}, {"text": '{"result": "a"}'}]}}]}
    seen = {}

    def urlopen(request, timeout):
        seen.update(url=request.full_url, timeout=timeout, key=request.get_header("X-goog-api-key"))
        return io.BytesIO(json.dumps(body).encode())

    monkeypatch.setattr(ai_service.urllib.request, "urlopen", urlopen)
    if ok:
        assert ai_service.call_gemini({}, "m", "k") == '{"result": "a"}'
        assert seen["timeout"] == 30 and seen["key"] == "k" and "k=" not in seen["url"]
    else:
        with pytest.raises(ai_service.AIError):
            ai_service.call_gemini({}, "m", "k")
