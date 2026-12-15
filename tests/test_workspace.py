"""Check the public editor and workspace using temporary files only."""
from fastapi.testclient import TestClient

from autocut_pro.web import server


def test_editor_assets():
    with TestClient(server.app) as client:
        assert "AutoCut Pro" in client.get("/").text
        for resource in ("app.js", "style.css"):
            assert client.get("/static/" + resource).status_code == 200


def test_reference_media_list(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "WORKSPACE_ROOT", tmp_path.resolve())
    clips = tmp_path / "tmp" / "smoke_test"
    clips.mkdir(parents=True)
    for name in ["talk.mp4", "talk_cut.mp4", "text.txt"]:
        (clips / name).touch()
    (tmp_path / "unlisted.mp4").touch()
    assert [s["name"] for s in server.list_samples()["samples"]] == ["talk.mp4"]
