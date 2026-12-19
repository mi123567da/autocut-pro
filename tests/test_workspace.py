"""Check the public editor and workspace using temporary files only."""
import io
import subprocess
import zipfile
from urllib.parse import unquote

from fastapi.testclient import TestClient

from autocut_pro.engine.audio import probe_video
from autocut_pro.models import Segment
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


def test_invalid_upload_explains_how_to_retry(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "WEB_PROJECTS_DIR", tmp_path / "工作区")
    with TestClient(server.app, raise_server_exceptions=False) as client:
        response = client.post("/api/projects/load", files={"file": ("损坏.mp4", b"bad data")})
        assert response.status_code == 400
        assert "播放" in response.json()["detail"]
        assert not list(tmp_path.rglob("损坏.mp4"))


def test_chinese_sample_export_links_and_empty_cut(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "WORKSPACE_ROOT", tmp_path.resolve())
    monkeypatch.setattr(server, "WEB_PROJECTS_DIR", tmp_path / "剪辑 项目")
    monkeypatch.setattr(server, "_PROJECTS", {})
    clips = tmp_path / "tmp" / "smoke_test"
    clips.mkdir(parents=True)
    source = clips / "中文 口播 #1（初稿）.mp4"
    subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i",
        "sine=frequency=440:duration=1", "-c:a", "aac", str(source),
    ], check=True)

    # Keep CI independent of model weights. The file export and downloads are real.
    def transcribe(path, **kwargs):
        seg = Segment(id=1, kind="speech", start=0, end=1, text="大家好！")
        return [seg], probe_video(path), [], {}

    monkeypatch.setattr(server, "transcribe_video", transcribe)
    with TestClient(server.app, raise_server_exceptions=False) as client:
        sample = client.get("/api/samples").json()["samples"][0]
        loaded = client.post("/api/projects/load", data={"sample_path": sample["path"]})
        project = "/api/projects/" + loaded.json()["project_id"]
        exported = client.post(project + "/export", json={"use_nvenc": False})
        assert exported.status_code == 200
        result = exported.json()
        with zipfile.ZipFile(io.BytesIO(client.get(result["zip_url"]).content)) as bundle:
            assert len(bundle.namelist()) == len(result["files"]) == 6
            for kind, url in result["files"].items():
                download = client.get(url)
                assert download.status_code == 200, kind
                name = unquote(url.rsplit("/", 1)[-1])
                assert download.content == bundle.read(name)
            assert "大家好！" in client.get(result["files"]["srt"]).text

        client.patch(project + "/segments", json={"updates": [{"id": 1, "keep": False}]})
        empty = client.post(project + "/export", json={})
        assert empty.status_code == 400
        assert "勾选" in empty.json()["detail"]
        assert source.is_file()
