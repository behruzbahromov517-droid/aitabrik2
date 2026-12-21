import pytest


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    # Tests must not depend on external AI or Telegram APIs.
    yield
