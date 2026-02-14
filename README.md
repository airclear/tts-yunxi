# Edge-TTS 小说转语音工具

这是一个基于 Python 开发的命令行工具，利用微软 Edge TTS 接口将文本文件（如小说）转换为高质量的语音文件（MP3）。

## 功能特性

-   **智能分段**：自动处理长文本，按标点符号（`。` `！` `？`）进行智能断句，规避 API 长度限制。
-   **无损合并**：利用 `ffmpeg` 将多个音频片段无损合并为一个完整的 MP3 文件。
-   **高度可定制**：支持调整语速、音量，并可自由切换多种中文语音角色。
-   **进度展示**：提供友好的命令行进度条。
-   **异步驱动**：基于 `asyncio` 实现，转换效率高。

## 环境要求

-   Python 3.8+
-   [ffmpeg](https://ffmpeg.org/) (必须安装，用于音频合并)

## 快速开始

### 1. 安装依赖

首先，确保您的系统已安装 `ffmpeg`：
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg
```

然后安装 Python 依赖：
```bash
pip3 install -r requirements.txt
```

### 2. 基本用法

将 `input.txt` 转换为语音：
```bash
python3 tts_cli.py input.txt -o output.mp3
```

### 3. 高级参数

| 参数 | 缩写 | 说明 | 示例 |
| :--- | :--- | :--- | :--- |
| `--output` | `-o` | 输出文件路径 | `-o novel.mp3` |
| `--voice` | `-v` | 语音角色名称 | `-v zh-CN-XiaoxiaoNeural` |
| `--rate` | `-r` | 语速 (默认 +0%) | `-r +20%` 或 `-r -10%` |
| `--volume` | `-vol` | 音量 (默认 +0%) | `-vol +10%` |
| `--list-voices` | | 列出所有中文语音角色 | `python3 tts_cli.py --list-voices` |

## 常用中文语音推荐

| ShortName | 性别 | 风格描述 |
| :--- | :--- | :--- |
| `zh-CN-YunxiNeural` | 男 | 阳光、自然（推荐用于小说旁白） |
| `zh-CN-XiaoxiaoNeural` | 女 | 温柔、情感丰富 |
| `zh-CN-YunjianNeural` | 男 | 沉稳、播音感 |
| `zh-CN-XiaoyiNeural` | 女 | 活泼、日常 |
| `zh-HK-HiuMaanNeural` | 女 | 粤语（晓曼） |
| `zh-TW-HsiaoChenNeural` | 女 | 台湾腔 |

## 开发计划

- [ ] 增加简单的 Web 用户界面 (Gradio/Streamlit)
- [ ] 支持指定章节标题自动命名
- [ ] 支持多线程/并发请求以提升超长文本转换速度

## 许可证

MIT License
