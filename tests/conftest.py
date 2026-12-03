import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("BLOG_DB_PATH", str(tmp_path / "test.db"))
    for var in ("POSTS_JS_PATH", "LANDING_JS_PATH", "PIPELINE_WEBHOOK_URL"):
        monkeypatch.delenv(var, raising=False)
    with TestClient(app) as c:
        yield c
