import pytest
from fastapi import HTTPException

from app import config
from app.routers.auth import _development_otp
from app.services.email_service import send_verification_email


def test_development_otp_is_only_returned_outside_production(monkeypatch):
    monkeypatch.setattr(config, "APP_ENV", "development")
    assert _development_otp(False, "123456") == "123456"
    assert _development_otp(True, "123456") is None

    monkeypatch.setattr(config, "APP_ENV", "production")
    with pytest.raises(HTTPException) as error:
        _development_otp(False, "123456")

    assert error.value.status_code == 503


def test_production_smtp_configuration_error_does_not_log_otp(monkeypatch, capsys):
    monkeypatch.setattr(config, "APP_ENV", "production")
    monkeypatch.delenv("SMTP_USER", raising=False)
    monkeypatch.delenv("SMTP_PASS", raising=False)

    sent = send_verification_email("person@example.com", "Example", "123456")

    assert not sent
    assert "123456" not in capsys.readouterr().out
