import os
import sys
import tempfile
from pathlib import Path

import psycopg2
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

TEST_DATABASE_URL = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")

# server/app/connect.py reads DOCKER_DATABASE_URL and calls wait_for_db() at
# import time, so the env var and the psycopg2 stub must be in place first.
os.environ["DOCKER_DATABASE_URL"] = TEST_DATABASE_URL
psycopg2.connect = lambda *args, **kwargs: _FakeConnection()


class _FakeConnection:
    def close(self):
        pass


from server.app import main as main_module  # noqa: E402
from server.app.models import Base  # noqa: E402


@pytest.fixture()
def client():
    from fastapi.testclient import TestClient

    engine = main_module.engine
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    session = main_module.db_session()

    def override_get_db():
        try:
            yield session
        finally:
            pass

    main_module.app.dependency_overrides[main_module.get_db] = override_get_db
    with TestClient(main_module.app, follow_redirects=False) as test_client:
        yield test_client
    main_module.app.dependency_overrides.clear()
    session.close()
    Base.metadata.drop_all(bind=engine)
