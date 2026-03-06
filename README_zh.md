# 实时音频翻译脚本

## 功能特点

本脚本可以实时翻译网页视频的音频并显示字幕，主要功能包括：

- **实时音频捕获**：使用BlackHole捕获系统音频
- **语音识别**：使用fast-whisper将音频转换为文本
- **文本翻译**：使用本地Ollama模型进行文本翻译
- **悬浮字幕窗口**：在可拖动的悬浮窗口中显示翻译字幕
- **可配置参数**：支持调整输入语言、输出语言等参数

## 环境配置

### 系统要求
- macOS（用于BlackHole音频捕获）
- Python 3.7或更高版本

### 所需软件
1. **BlackHole音频驱动**：用于捕获系统音频
   - 从以下地址下载并安装：https://github.com/ExistentialAudio/BlackHole

2. **Ollama**：用于运行本地翻译模型
   - 从以下地址下载并安装：https://ollama.com/
   - 拉取所需模型：`ollama pull huihui_ai/hy-mt1.5-abliterated:1.8b`

### 所需Python包
```bash
pip install numpy scipy sounddevice openai-whisper ollama PyQt5
```

## 配置参数

脚本顶部包含以下可配置参数：

| 参数 | 描述 | 默认值 |
|------|------|--------|
| `INPUT_LANG` | 输入语音语言 | "ja" (日语) |
| `OUTPUT_LANG` | 输出字幕语言 | "中文口语" (中文口语) |
| `CAPTURE_DURATION` | 音频捕获时长（秒） | 2 |
| `SAMPLING_RATE` | 音频采样率 | 16000 |
| `SUBTITLE_FONT` | 字幕字体设置 | ("Hiragino Sans GB", 24, "bold") |
| `SUBTITLE_ALPHA` | 字幕窗口透明度 | 0.3 |
| `SUBTITLE_WIDTH` | 字幕窗口宽度 | 1000 |
| `SUBTITLE_HEIGHT` | 字幕窗口高度 | 150 |
| `TRANSLATION_MODEL` | 本地Ollama模型 | "huihui_ai/hy-mt1.5-abliterated:1.8b" |
| `WHISPER_MODEL` | fast-whisper模型 | "large-v3-turbo" |
| `DEVICE` | 模型推理设备 | "cpu" |

## 如何运行

### 步骤1：设置音频路由
1. 在Mac上打开"音频MIDI设置"
2. 创建一个新的聚合设备
3. 将你的扬声器/耳机和BlackHole 2ch添加到聚合设备中
4. 将聚合设备设置为系统输出

### 步骤2：运行脚本

**基本用法：**
```bash
python3 realtime_audio_translate.py
```

**语言选择：**
运行脚本时，它会提示你交互式选择输入语言。你可以从以下语言中选择：

- 日语 (Japanese)
- 英语 (English) - 默认
- 简体中文 (Simplified Chinese)
- 粤语 (Cantonese)
- 韩语 (Korean)
- 法语 (French)
- 德语 (German)
- 西班牙语 (Spanish)
- 俄语 (Russian)
- 葡萄牙语 (Portuguese)
- 阿拉伯语 (Arabic)

只需输入对应语言的数字，或按Enter键使用默认语言（英语）。

### 步骤3：开始播放视频
- 打开网页视频并开始播放
- 脚本会自动捕获音频，转录它，翻译它，并显示字幕

## 使用技巧

1. **调整参数**：修改脚本顶部的配置参数以满足你的需求
2. **拖动字幕窗口**：点击并拖动字幕窗口将其移动到任意位置
3. **音频路由**：确保BlackHole正确设置以捕获系统音频
4. **性能**：为了获得更好的性能，你可以将`DEVICE`更改为"mps"（适用于Apple Silicon）或"cuda"（适用于NVIDIA GPU）

## 故障排除

### 常见问题
1. **没有捕获到音频**：检查BlackHole设置和音频路由
2. **模型未找到**：确保Ollama正在运行且模型已拉取
3. **字幕窗口不显示**：检查窗口是否在其他窗口后面
4. **翻译错误**：确保翻译模型正常工作

### 错误处理
脚本包含基本的错误处理，如果出现问题，将在终端中显示错误消息。

## 注意事项
- 此脚本设计用于macOS，因为依赖于BlackHole
- 对于其他操作系统，你需要使用不同的音频捕获方法
- 性能取决于你的系统规格和使用的模型