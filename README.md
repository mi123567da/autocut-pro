# AutoCut Pro

把一段中文口播剪成可继续编辑的初稿。导入素材后，工作台将波形、字幕和删减建议放在同一条时间线上。可以逐句试听，恢复误删的停顿，调整切点，再导出视频或剪辑清单。

基于 [mli/autocut](https://github.com/mli/autocut) 独立开发。主要改动包括 PyAV 解码、Silero VAD 语音分段、Faster-Whisper 转录、口癖与重复片段检测、浏览器工作台、批量处理及 FFmpeg 导出。

## 快速开始

建议使用 Python 3.12，支持 3.10 至 3.12。先安装带 ffprobe、libx264 和 ASS 字幕支持的 FFmpeg，并确保两个命令都能在终端运行。开发验证使用 FFmpeg 8.1.1。

```sh
git clone https://github.com/mi123567da/autocut-pro.git
cd autocut-pro
python -m venv .venv
```

Windows PowerShell 执行 `.\.venv\Scripts\Activate.ps1`，macOS 或 Linux 执行 `source .venv/bin/activate`。下面的命令都在已激活的虚拟环境中运行。

```sh
python -m pip install --upgrade pip
python -m pip install -e .
python -m autocut_pro serve --host 127.0.0.1 --port 8765
```

打开 [本机工作台](http://127.0.0.1:8765)。Windows 安装完成后也可以双击 `scripts/启动工作台.bat`。在终端按 Ctrl+C 停止服务。

1. 选择一段有权处理的音视频。首次使用会下载语音模型，已有缓存时可离线处理。
2. 在工作台检查静音、口癖和重录建议，尤其留意句首短词和有意义的停顿。
3. 按需导出 MP4、字幕或用于二次编辑的工程文件。先保留原片，试听每个切点后再发布。

## 命令行

以下示例使用 CPU。将文件名替换为自己的素材路径。

```sh
python -m autocut_pro transcribe input.mp4 --device cpu --compute-type int8
python -m autocut_pro cut input.mp4 -o rough-cut.mp4 --device cpu --compute-type int8 --cpu-encode --burn-subtitles
python -m autocut_pro batch --help
```

GPU 用户可按 [PyTorch 安装指南](https://pytorch.org/get-started/locally/) 选择匹配本机的构建。CUDA 12 运行库可选 `python -m pip install -e ".[gpu]"`。识别和视频编码分别检测硬件支持。使用中文硬字幕时，请确保系统提供中文字体。

## 文件与隐私

- 工作台仅供本机单人使用，默认监听回环地址。请勿把端口直接暴露到公网。
- 上传副本、字幕和项目数据保存在启动目录的 `tmp/web_projects/`，也可在启动前设置 `AUTOCUT_WORKSPACE` 指向独立工作区。使用后按需清理本地项目。
- 仓库不包含个人录音、视频、模型权重和实验数据。基准面板需要本地的 `outputs/benchmark/benchmark_report.json`。缺少基准数据不影响剪辑。

## 测试与贡献

```sh
python -m pip install -e ".[dev]"
python -m pytest -q -rs
```

常规测试会用 FFmpeg 生成短片，验证剪辑、响度处理、字幕导出和工作台资源。另有五项回归依赖固定的中文口播片段，公开仓库会注明跳过原因。维护者在隔离工作区放入原始 `tmp/smoke_test/sample_talk.mp4` 后，可运行语音分段回归。另四项需要设置 `AUTOCUT_E2E=1`，并准备 CUDA 环境和 small 模型。请勿提交个人素材或模型缓存。

欢迎提交可复现的问题或修复。请附运行平台、Python 和 FFmpeg 版本、最小复现步骤以及去除个人路径的日志。

## 许可

采用 [Apache License 2.0](LICENSE)。上游版本和主要改动见 [NOTICE](NOTICE)。依赖和模型遵循各自的许可。
