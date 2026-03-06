# Real-time Audio Translation Script

## Features

This script can real-time translate audio from web videos and display subtitles. The main features include:

- **Real-time Audio Capture**: Captures system audio using BlackHole
- **Speech Recognition**: Converts audio to text using fast-whisper
- **Text Translation**: Translates text using local Ollama model
- **Floating Subtitle Window**: Displays translated subtitles in a draggable floating window
- **Configurable Parameters**: Supports adjusting input language, output language, and other parameters

## Environment Configuration

### System Requirements
- macOS (for BlackHole audio capture)
- Python 3.7 or higher

### Required Software
1. **BlackHole Audio Driver**: For capturing system audio
   - Download and install from: https://github.com/ExistentialAudio/BlackHole

2. **Ollama**: For running local translation models
   - Download and install from: https://ollama.com/
   - Pull the required model: `ollama pull huihui_ai/hy-mt1.5-abliterated:1.8b`

### Required Python Packages
```bash
pip install numpy scipy sounddevice openai-whisper ollama PyQt5
```

## Configuration Parameters

The script includes the following configurable parameters at the top:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `INPUT_LANG` | Input speech language | "ja" (Japanese) |
| `OUTPUT_LANG` | Output subtitle language | "中文口语" (Chinese colloquial) |
| `CAPTURE_DURATION` | Audio capture duration (seconds) | 2 |
| `SAMPLING_RATE` | Audio sampling rate | 16000 |
| `SUBTITLE_FONT` | Subtitle font settings | ("Hiragino Sans GB", 24, "bold") |
| `SUBTITLE_ALPHA` | Subtitle window transparency | 0.3 |
| `SUBTITLE_WIDTH` | Subtitle window width | 1000 |
| `SUBTITLE_HEIGHT` | Subtitle window height | 150 |
| `TRANSLATION_MODEL` | Local Ollama model | "huihui_ai/hy-mt1.5-abliterated:1.8b" |
| `WHISPER_MODEL` | fast-whisper model | "large-v3-turbo" |
| `DEVICE` | Device for model inference | "cpu" |

## How to Run

### Step 1: Set up audio routing
1. Open "Audio MIDI Setup" on your Mac
2. Create a new Aggregate Device
3. Add your speakers/headphones and BlackHole 2ch to the aggregate device
4. Set the aggregate device as your system output

### Step 2: Run the script

**Basic usage:**
```bash
python3 realtime_audio_translate.py
```

**Language selection:**
When you run the script, it will prompt you to select the input language interactively. You can choose from the following languages:

- 日语 (Japanese)
- 英语 (English) - default
- 简体中文 (Simplified Chinese)
- 粤语 (Cantonese)
- 韩语 (Korean)
- 法语 (French)
- 德语 (German)
- 西班牙语 (Spanish)
- 俄语 (Russian)
- 葡萄牙语 (Portuguese)
- 阿拉伯语 (Arabic)

Simply enter the number corresponding to your desired language, or press Enter to use the default (English).

### Step 3: Start playing video
- Open a web video and start playing
- The script will automatically capture the audio, transcribe it, translate it, and display subtitles

## Usage Tips

1. **Adjusting parameters**: Modify the configuration parameters at the top of the script to suit your needs
2. **Dragging the subtitle window**: Click and drag the subtitle window to move it to any position
3. **Audio routing**: Ensure BlackHole is properly set up to capture system audio
4. **Performance**: For better performance, you can change `DEVICE` to "mps" (for Apple Silicon) or "cuda" (for NVIDIA GPUs)

## Troubleshooting

### Common Issues
1. **No audio captured**: Check BlackHole setup and audio routing
2. **Model not found**: Ensure Ollama is running and the model is pulled
3. **Subtitle window not showing**: Check if the window is behind other windows
4. **Translation errors**: Ensure the translation model is working correctly

### Error Handling
The script includes basic error handling and will display error messages in the terminal if issues occur.

## Notes
- This script is designed for macOS due to BlackHole dependency
- For other operating systems, you'll need to use a different audio capture method
- The performance depends on your system specifications and the models used
