"""Exercise CLI defaults without downloading or running a speech model."""
import sys

import pytest
import torch
from av.error import InvalidDataError

from autocut_pro import __main__ as cli


@pytest.mark.parametrize(
    "cuda, options, expected",
    [
        (False, [], ("cpu", "int8")),
        (True, [], ("cuda", "float16")),
        (True, ["--device", "cpu"], ("cpu", "int8")),
        (True, ["--device", "cpu", "--compute-type", "float32"], ("cpu", "float32")),
    ],
)
def test_device_and_precision_defaults(monkeypatch, cuda, options, expected):
    def check_args(args):
        assert (args.device, args.compute_type) == expected
        return 0

    monkeypatch.setattr(torch.cuda, "is_available", lambda: cuda)
    monkeypatch.setattr(cli, "_cmd_transcribe", check_args)
    monkeypatch.setattr(sys, "argv", ["autocut_pro", "transcribe", __file__, *options])
    assert cli.main() == 0


def test_missing_input_shows_chinese_path(monkeypatch, capsys, tmp_path):
    path = tmp_path / "口播 未录制.mp4"
    monkeypatch.setattr(sys, "argv", ["autocut_pro", "cut", str(path)])
    with pytest.raises(SystemExit) as error:
        cli.main()
    assert error.value.code != 0
    message = capsys.readouterr().err
    assert "找不到输入文件" in message and path.name in message


@pytest.mark.parametrize("command", ["transcribe", "cut", "batch"])
def test_decoder_failure_reports_input_file(monkeypatch, capsys, tmp_path, command):
    path = tmp_path / "第 3 条.mp4"
    path.touch()

    def fail_decode(*args, **kwargs):
        raise InvalidDataError(1094995529, "Invalid data", "avcodec_send_packet()")

    monkeypatch.setattr(cli, "transcribe_video", fail_decode)
    target = tmp_path if command == "batch" else path
    monkeypatch.setattr(sys, "argv", ["autocut_pro", command, str(target), "--device", "cpu"])
    with pytest.raises(SystemExit) as error:
        cli.main()
    assert error.value.code == 1
    message = capsys.readouterr().err
    assert str(path) in message
    assert "avcodec_send_packet" not in message
