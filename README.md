# AutoCut Pro

AutoCut Pro 在本机把中文口播剪成初稿。导入一段视频后，你可以对着波形逐句听原声，改字幕，决定哪些停顿、口癖和重录要删。导出后可以直接看 MP4，也可以拿字幕和剪辑清单继续精修。

第一次用，建议先在[浏览器工作台](#剪第一段口播)试一段带声音的短视频。要连续处理多条素材，可以用[命令行](#命令行转录与批量粗剪)。两种方式都能用 CPU 运行。

## 安装和启动

准备 Python 3.10 到 3.12，推荐 3.12。使用 3.10 或 3.11 时，请把下方 `py -3.12` 或 `python3.12` 里的版本号换成已安装的版本。

安装带 `ffprobe`、`libx264` 和 `ass` 滤镜的 FFmpeg，并将可执行文件所在的目录加入 PATH。开发验证使用 FFmpeg 8.1.1。烧录中文字幕还需要系统有中文字体。

在终端检查下面两个命令。两条都能显示版本号后，再继续安装。

```sh
ffmpeg -version
ffprobe -version
```

可以下载仓库 ZIP，解压后在含有 `pyproject.toml` 的目录打开终端。装了 Git 也可以直接克隆仓库。

```sh
git clone https://github.com/mi123567da/autocut-pro.git
cd autocut-pro
```

### Windows PowerShell

以下命令直接使用项目里的 Python，无需激活环境或更改 PowerShell 执行策略。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m autocut_pro serve --host 127.0.0.1 --port 8765
```

如果没有 `py` 命令，先用 `python --version` 确认版本，再用 `python -m venv .venv` 创建环境。以后可以双击 [scripts/启动工作台.bat](scripts/启动工作台.bat)，也可以只执行上面最后一行。

### macOS 和 Linux

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python -m autocut_pro serve --host 127.0.0.1 --port 8765
```

### 剪第一段口播

看到终端提示服务已启动后，打开 [http://127.0.0.1:8765](http://127.0.0.1:8765)。使用期间保持终端窗口打开，结束时按 `Ctrl+C` 停止服务。

1. 点「选择本地视频/音频」，选好文件后点「上传分析」。没有内置样本也能使用。首次分析可能要联网下载 Faster-Whisper 的 `small` 模型，完整缓存后可离线处理。
2. 在「静音」「口癖」「重录」里逐项检查建议。勾选表示保留。想听将被删掉的原声，先取消「预览时自动跳过已删片段」，再点片段的时间。
3. 点字幕文字直接修改。用中文输入法确认候选词后，再按回车或移开焦点保存。用「起」「终」按钮微调切点，每次调整 0.1 秒。
4. 需要字幕直接出现在画面上时，勾选「烧录中文字幕 (ASS)」。点「一键导出粗剪视频与工程文件」，切到「粗剪成片预览」试听切点。改过字幕或勾选后，重新导出才能更新成片。

点「打包 ZIP」可一次下载 MP4、SRT、ASS、AutoCut Markdown 清单、EDL JSON 和 Premiere XML。**ZIP 里的 MP4 是粗剪成片，压缩包不含原片。** 即使不烧录字幕，也会生成独立的 SRT 和 ASS。纯音频素材导出的 MP4 只有音轨。

### 在本机预览 Markdown 清单

清单记录的是原片时间。解压 ZIP 后，把原片的副本放到 `.md` 和 `.srt` 所在的同一目录，再用允许播放本地 HTML 视频的 Markdown 预览器打开清单。命令行另选输出目录时也要这样做。

清单中 `<source src="…">` 指向原片文件名。中文和空格经过 URL 编码，例如 `%20` 表示空格。保留解码后的文件名即可。若上传时特殊符号已被替换，可从工作区项目目录复制同名素材。清单保留了 AutoCut 的勾选格式和英文完成标记，本项目不提供原版 `-c` 回读命令。

### 调整删减建议

- 停顿删得太多时，调高「剔除超长静音」的阈值。默认从 0.8 秒开始建议删减。
- 自定义口癖词可以写成 `然后，那个、对吧`。如果把不同句子误判为重录，可以调高重录相似度，默认值为 65%。
- 调滑块会保留手动勾选。「应用自动建议」会覆盖手动勾选，「重置默认建议」还会恢复默认规则。

把焦点移出输入框后可以使用这些快捷键。焦点在按钮上时，空格会触发该按钮。

| 按键 | 作用 |
| --- | --- |
| 空格 | 播放或暂停 |
| ↑ / ↓ | 定位到当前筛选结果中的上一段或下一段 |
| X | 切换当前可见片段的保留状态 |
| Ctrl+Z / Ctrl+Y | 撤销或重做勾选、字幕修改。时间微调请用相反方向的按钮还原 |

## 命令行转录与批量粗剪

下面以 Windows PowerShell 为例。把 `素材/口播 第一期.mp4` 换成自己的文件，保留路径两边的双引号。macOS 和 Linux 激活虚拟环境后，把每行开头的 `.\.venv\Scripts\python.exe` 换成 `python`。

```powershell
.\.venv\Scripts\python.exe -m autocut_pro transcribe "素材/口播 第一期.mp4" --device cpu --out-dir "输出/校对"
.\.venv\Scripts\python.exe -m autocut_pro cut "素材/口播 第一期.mp4" -o "输出/口播 初剪.mp4" --device cpu --cpu-encode --burn-subtitles
.\.venv\Scripts\python.exe -m autocut_pro batch "素材" --out-dir "输出/批量" --device cpu --cpu-encode
```

| 命令 | 到哪里看结果 |
| --- | --- |
| `transcribe` | `输出/校对` 里的 `_pro_project.json` 包含原始时间和所有片段，`_pro.md` 列出勾选建议。**`_pro.srt` 只包含保留的语句，时间对应粗剪后的成片。** |
| `cut` | `输出/口播 初剪.mp4` 和同名的字幕、清单、JSON、XML。此命令会重新识别原片，不会读取你改过的 Markdown |
| `batch` | `输出/批量` 里每份素材对应一组 `_pro_cut` 文件，汇总见 `batch_summary.json`。只扫描当前目录，跳过文件名以 `_pro_cut` 结尾的素材 |

同名输出会被覆盖。批量处理前，请给不同扩展名但主文件名相同的素材分别命名。想保留旧版本，可以换一个输出目录。

命令行默认识别中文。检测到 CUDA 时默认使用 `float16`，否则用 CPU 和 `int8`。可以用 `--device cpu` 指定 CPU 识别，`--cpu-encode` 指定用 libx264 编码视频。两项可以分别设置。用下面的命令查看其他参数。

```powershell
.\.venv\Scripts\python.exe -m autocut_pro batch --help
.\.venv\Scripts\python.exe -m autocut_pro cut --help
```

GPU 用户可按 [PyTorch 安装指南](https://pytorch.org/get-started/locally/) 选择适合本机的构建。需要 CUDA 12 运行库时，可在已激活的虚拟环境中执行 `python -m pip install -e ".[gpu]"`。

## 项目文件与隐私

工作台默认只监听本机地址，供单人使用。点击「上传分析」会把文件复制到本机服务，语音识别和剪辑都在本机完成。请勿把工作台端口直接暴露到公网。

- 默认工作区是启动服务时的当前目录。要换位置，可以在启动前设置环境变量 `AUTOCUT_WORKSPACE`，例如在 PowerShell 执行 `$env:AUTOCUT_WORKSPACE = "D:\口播 项目"`。
- 每个项目保存在工作区的 `tmp/web_projects/<项目 ID>/`。其中 `project_state.json` 记录编辑状态，`exports/` 存放导出结果。「历史项目」显示最近修改的 20 项。
- **「删除项目」会直接删除工作区里的素材副本和导出文件。** 请先下载需要保留的内容。换电脑使用 XML 时可能需要重新关联原片。分享 JSON 或 XML 前请检查其中的本地路径。

## 常见问题

| 遇到的情况 | 建议操作 |
| --- | --- |
| 打不开工作台 | 先看终端里的启动信息。如果 8765 端口被占用，把启动命令中的端口改成 8766，再打开 [对应地址](http://127.0.0.1:8766) |
| 首次分析耗时较长 | 查看启动终端的模型下载进度，确认能访问模型源。内存或显存不足时可取消「批量识别」，再试一段短片 |
| 工作台显示「无法读取媒体文件」 | 先用播放器检查文件能否完整播放，或换一份带声音的 MP4 再试 |
| 没有可导出的片段 | 切到「全部」，清空搜索框并勾选至少一段。也可以点「全部保留」后重新筛选 |
| 导出报错或字幕显示方框 | 检查 FFmpeg 版本和中文字体。可先关闭硬件加速和字幕烧录，分别验证视频导出和独立字幕 |
| 没有样本或性能对比数据 | 仓库不附带个人录音、视频、模型权重或实验数据。基准面板需要本地的 `outputs/benchmark/benchmark_report.json`，不影响正常剪辑 |

## 测试与贡献

在项目根目录运行。以下命令与上面的 Windows 示例使用同一个虚拟环境。

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q -rs
```

常规测试会用 FFmpeg 生成短片，检查剪辑、响度处理、中文文件名、字幕和工作台下载。另有 5 项测试依赖固定的口播样本 `tmp/smoke_test/sample_talk.mp4`。其中 4 项还要准备 CUDA、`small` 模型并设置 `AUTOCUT_E2E=1`。缺少参考样本时会显示跳过原因。

欢迎提交可复现的问题或修复。请附运行平台、Python 和 FFmpeg 版本、复现步骤以及去除个人路径的日志。请勿提交个人素材或模型缓存。

## 来源与许可

本项目基于 [mli/autocut](https://github.com/mli/autocut) 独立开发。主要改动包括 PyAV 解码、Silero VAD 语音分段、Faster-Whisper 转录、口癖与重复片段检测、浏览器工作台、批量处理及 FFmpeg 导出。

采用 [Apache License 2.0](LICENSE)。上游版本、署名和主要改动见 [NOTICE](NOTICE)。依赖和模型遵循各自的许可。
