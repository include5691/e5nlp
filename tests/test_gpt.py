import pytest
from unittest.mock import patch, MagicMock

from e5nlp import gpt


def test_get_client_without_proxy(monkeypatch):
    monkeypatch.setattr(gpt, "client", None)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("HTTP_PROXY", raising=False)

    fake_client = MagicMock()
    with patch("e5nlp.gpt.OpenAI", return_value=fake_client) as mock_openai:
        res = gpt._get_client()

    assert res is fake_client
    mock_openai.assert_called_once_with(api_key="test-key")


def test_get_client_with_proxy(monkeypatch):
    monkeypatch.setattr(gpt, "client", None)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("HTTP_PROXY", "http://user:pass@127.0.0.1:8000")

    fake_http = MagicMock()
    fake_client = MagicMock()
    with (
        patch("e5nlp.gpt.httpx.Client", return_value=fake_http) as mock_httpx,
        patch("e5nlp.gpt.OpenAI", return_value=fake_client) as mock_openai,
    ):
        res = gpt._get_client()

    assert res is fake_client
    mock_httpx.assert_called_once_with(proxy="http://user:pass@127.0.0.1:8000")
    mock_openai.assert_called_once_with(api_key="test-key", http_client=fake_http)


def test_get_client_missing_api_key(monkeypatch):
    monkeypatch.setattr(gpt, "client", None)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("HTTP_PROXY", raising=False)

    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        gpt._get_client()
