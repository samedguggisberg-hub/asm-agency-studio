import json

import cloud_memory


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
