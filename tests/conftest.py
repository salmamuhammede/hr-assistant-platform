import pytest

from app.config.settings import settings


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    """Every test gets its own empty database."""
    monkeypatch.setattr(settings, "db_path", str(tmp_path / "test.db"))
