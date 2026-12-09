import json
from types import SimpleNamespace

import cloud_memory


def test_google_service_account_accepts_standard_secrets_block(monkeypatch):
    service_account = {
        "type": "service_account",
        "client_email": "unit-test@example.test",
        "private_key": "test-key-not-a-real-credential",
    }
    monkeypatch.delenv("GCP_SERVICE_ACCOUNT", raising=False)
    monkeypatch.delenv("GOOGLE_SERVICE_ACCOUNT_JSON", raising=False)
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.setattr(
        cloud_memory,
        "st",
        SimpleNamespace(secrets={"gcp_service_account": service_account}),
    )

    assert cloud_memory.get_google_service_account_info() == service_account


def test_google_service_account_accepts_json_environment_secret(monkeypatch):
    service_account = {"type": "service_account", "client_email": "unit-test@example.test"}
    monkeypatch.setenv("GCP_SERVICE_ACCOUNT", json.dumps(service_account))
    monkeypatch.delenv("GOOGLE_SERVICE_ACCOUNT_JSON", raising=False)
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.setattr(cloud_memory, "st", None)

    assert cloud_memory.get_google_service_account_info() == service_account


def test_google_service_account_ignores_invalid_optional_credentials(monkeypatch):
    monkeypatch.setenv("GCP_SERVICE_ACCOUNT", "not-json")
    monkeypatch.delenv("GOOGLE_SERVICE_ACCOUNT_JSON", raising=False)
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.setattr(cloud_memory, "st", None)

    assert cloud_memory.get_google_service_account_info() is None


def test_delete_shared_memory_updates_local_fallback_atomically(tmp_path, monkeypatch):
    memory_file = tmp_path / "memory.json"
    memory_file.write_text(
        json.dumps(
            [
                {"client_id": "sample_client", "content": "remove this"},
                {"client_id": "sample_client", "content": "keep this"},
                {"client_id": "another_client", "content": "remove this"},
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cloud_memory, "LOCAL_FALLBACK_FILE", str(memory_file))
    monkeypatch.setattr(cloud_memory, "_supabase_settings", lambda: ("", ""))
    monkeypatch.setattr(cloud_memory, "_mysql_configured", lambda: False)

    deleted, backends = cloud_memory.delete_shared_memory(
        "sample_client", "remove this"
    )

    assert deleted is True
    assert backends == "Local JSON"
    assert json.loads(memory_file.read_text(encoding="utf-8")) == [
        {"client_id": "sample_client", "content": "keep this"},
        {"client_id": "another_client", "content": "remove this"},
    ]


def test_delete_shared_memory_uses_supabase_returned_rows(tmp_path, monkeypatch):
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def read(self):
            return b'[{"id":1}]'

    memory_file = tmp_path / "missing.json"
    requests_seen = []

    def fake_urlopen(request, timeout):
        requests_seen.append((request, timeout))
        return Response()

    monkeypatch.setattr(cloud_memory, "LOCAL_FALLBACK_FILE", str(memory_file))
    monkeypatch.setattr(
        cloud_memory,
        "_supabase_settings",
        lambda: ("https://project.example", "publishable-test-key"),
    )
    monkeypatch.setattr(cloud_memory, "_mysql_configured", lambda: False)
    monkeypatch.setattr(cloud_memory.urllib.request, "urlopen", fake_urlopen)

    deleted, backends = cloud_memory.delete_shared_memory(
        "sample_client", "remove & verify"
    )

    assert deleted is True
    assert backends == "Supabase"
    assert len(requests_seen) == 1
    request, timeout = requests_seen[0]
    assert request.method == "DELETE"
    assert "Prefer" in request.headers
    assert request.headers["Prefer"] == "return=representation"
    assert timeout == 12
