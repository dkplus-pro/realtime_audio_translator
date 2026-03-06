#!/usr/bin/env python3
"""
实时音频翻译脚本

将网页播放的视频音频实时翻译并展示字幕
"""

import sys
import os
import tempfile
import threading
import queue
import time
import numpy as np
import scipy.io.wavfile as wav
import sounddevice as sd
import ollama
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

# 语言映射
LANGUAGE_MAP = {
    "英语": "en",
    "日语": "ja",
    "韩语": "ko",
    "法语": "fr",
    "德语": "de",
    "西班牙语": "es",
    "俄语": "ru",
    "葡萄牙语": "pt",
    "阿拉伯语": "ar"
}

# 交互式语言选择
def select_language():
    """交互式选择输入语言"""
    print("\n请选择输入语音语言：")
    languages = list(LANGUAGE_MAP.keys())
    for i, lang in enumerate(languages, 1):
        if lang == "英语":
            print(f"{i}. {lang} (默认)")
        else:
            print(f"{i}. {lang}")
    
    while True:
        try:
            choice = input("请输入数字选择语言 (默认: 1): ")
            if choice.strip() == "":
                return LANGUAGE_MAP["英语"]
            index = int(choice) - 1
            if 0 <= index < len(languages):
                selected_lang = languages[index]
                print(f"\n已选择：{selected_lang}")
                return LANGUAGE_MAP[selected_lang]
            else:
                print("输入无效，请重新选择")
        except ValueError:
            print("输入无效，请输入数字")

# ===================== 配置参数 =====================
# 输入语音语言
INPUT_LANG = select_language()  # 从交互式选择获取
# 输出字幕语言
OUTPUT_LANG = "中文口语"  # 中文口语
# 音频捕获参数
CAPTURE_DURATION = 2  # 捕获时长（秒）
SAMPLING_RATE = 16000  # 采样率
# 字幕显示参数
SUBTITLE_FONT = ("Hiragino Sans GB", 24, "bold")  # 字体设置
SUBTITLE_ALPHA = 0.3  # 透明度
SUBTITLE_WIDTH = 1000  # 宽度
SUBTITLE_HEIGHT = 150  # 高度
# 翻译模型
TRANSLATION_MODEL = "huihui_ai/hy-mt1.5-abliterated:1.8b"  # 本地Ollama模型
# 语音识别模型
# WHISPER_MODEL = "large-v3-turbo"  # fast-whisper模型
WHISPER_MODEL = "base"  # fast-whisper模型
# 设备设置
DEVICE = "cpu"  # 设备选择 (cpu or mps or cuda)

# 全局队列
translation_queue = queue.Queue()
subtitle_queue = queue.Queue()

# ===================== 环境检查 =====================
def check_env():
    """检查环境是否满足要求"""
    print("=== 环境检查 ===")
    # 检查BlackHole
    blackhole_id = None
    for i, dev in enumerate(sd.query_devices()):
        if "BlackHole 2ch" in dev["name"]:
            blackhole_id = i
            print(f"✅ 找到BlackHole设备: {i}")
            break
    if blackhole_id is None:
        print("❌ 未找到BlackHole设备")
        print("请安装BlackHole音频驱动并重启系统")
        sys.exit(1)
    
    # 检查Ollama模型
    try:
        models = ollama.list()
        print(f"Ollama模型列表: {models}")
        model_found = False
        if "models" in models:
            for model in models["models"]:
                if "model" in model:
                    if TRANSLATION_MODEL in model["model"]:
                        model_found = True
                        break
                else:
                    print(f"模型缺少name字段: {model}")
        else:
            print("Ollama返回的响应中没有models字段")
        
        if model_found:
            print(f"✅ 找到翻译模型: {TRANSLATION_MODEL}")
        else:
            print(f"❌ 未找到翻译模型: {TRANSLATION_MODEL}")
            print("请使用 ollama pull 命令安装模型")
            # 继续运行，不退出
            print("⚠️  继续运行，但可能无法翻译")
    except Exception as e:
        print(f"❌ Ollama检查失败: {e}")
        print("请确保Ollama服务正在运行")
        # 继续运行，不退出
        print("⚠️  继续运行，但可能无法翻译")
    
    return blackhole_id

# ===================== PyQt5悬浮窗 =====================
class SubtitleWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        
        # 启动队列检查定时器
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._check_subtitle_queue)
        self.timer.start(100)  # 每100毫秒检查一次队列
        
        # 拖拽相关变量
        self.dragging = False
        self.drag_start_pos = None

    def initUI(self):
        """初始化UI"""
        # 设置窗口属性
        self.setWindowTitle("【实时音频翻译】请确保这个窗口在当前桌面！")
        
        # 窗口位置：屏幕正中间
        screen_w = 1920  # 假设屏幕宽度
        screen_h = 1080  # 假设屏幕高度
        x = (screen_w - SUBTITLE_WIDTH) // 2
        y = (screen_h - SUBTITLE_HEIGHT) // 2
        self.setGeometry(x, y, SUBTITLE_WIDTH, SUBTITLE_HEIGHT)
        
        # 设置窗口标志：置顶、无边框
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 0.5);")  # 黑色透明背景
        
        # 创建垂直布局
        layout = QVBoxLayout()
        
        # 创建标签
        self.subtitle_label = QLabel("·\n·\n·", self)
        font = QFont(SUBTITLE_FONT[0], SUBTITLE_FONT[1], QFont.Bold)
        self.subtitle_label.setFont(font)
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        self.subtitle_label.setStyleSheet("background-color: rgba(0, 0, 0, 0.5); color: white; padding: 10px;")  # 黑色透明背景，白色字体
        self.subtitle_label.setWordWrap(True)
        
        # 添加标签到布局
        layout.addWidget(self.subtitle_label)
        self.setLayout(layout)
        
        # 显示窗口
        self.show()

    def mousePressEvent(self, event):
        """鼠标按下事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_start_pos = event.globalPos() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        """鼠标移动事件"""
        if self.dragging:
            self.move(event.globalPos() - self.drag_start_pos)

    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = False

    def _check_subtitle_queue(self):
        """检查字幕队列并更新显示"""
        try:
            while not subtitle_queue.empty():
                text = subtitle_queue.get_nowait()
                # 更新标签
                self.subtitle_label.setText(text)
        except queue.Empty:
            pass

    def run(self):
        """运行应用程序"""
        QApplication.instance().exec_()

# ===================== 音频捕获 =====================
def capture_audio(blackhole_id):
    """捕获音频并放入队列"""
    sd.default.device = blackhole_id
    print("\n🎙️ 开始捕获音频...")
    while True:
        try:
            # 录制音频
            audio = sd.rec(
                int(CAPTURE_DURATION * SAMPLING_RATE),
                samplerate=SAMPLING_RATE,
                channels=2,
                dtype="float32",
                device=blackhole_id
            )
            sd.wait()
            
            # 处理音频数据
            audio = np.mean(audio, axis=1)  # 转为单声道
            max_vol = np.max(np.abs(audio))
            if max_vol < 0.0001:  # 音量过小，跳过
                continue
            audio = audio / max_vol  # 归一化
            
            # 保存为临时文件
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                wav.write(f.name, SAMPLING_RATE, (audio * 32767).astype(np.int16))
                translation_queue.put(f.name)
        except Exception as e:
            print(f"⚠️ 音频异常：{e}")
            time.sleep(1)

# ===================== 翻译 =====================
def translate_audio():
    """音频转文本并翻译"""
    print("\n✅ 加载openai-whisper模型...")
    
    # 尝试导入openai-whisper
    try:
        import whisper
        whisper_model = whisper.load_model(WHISPER_MODEL, device=DEVICE)
        print(f"✅ 模型加载完成！使用设备: {DEVICE}")
    except Exception as e:
        print(f"❌ 加载模型失败: {e}")
        print("请确保已安装openai-whisper: pip install openai-whisper")
        sys.exit(1)
    
    while True:
        if not translation_queue.empty():
            audio_path = translation_queue.get()
            
            try:
                # 音频转文本
                result = whisper_model.transcribe(
                    audio_path,
                    language=INPUT_LANG,
                    task="transcribe",
                    fp16=False if DEVICE == "cpu" else True,
                    verbose=False
                )
                original_text = result["text"].strip()
                
                # 过滤掉过长的语气词和连续重复字符
                if original_text:
                    # 检查是否是纯语气词（连续重复的相同字符）
                    if len(original_text) > 10:
                        # 检查是否是重复的相同字符
                        if len(set(original_text)) == 1:
                            print(f"⚠️ 过滤掉超长语气词：{original_text}")
                            continue
                    
                    # 检查是否包含连续重复的模式
                    import re
                    
                    # 查找连续重复的字符
                    pattern = r'(.)\1{9,}'  # 连续重复10次或以上的字符
                    if re.search(pattern, original_text):
                        print(f"⚠️ 过滤掉包含连续重复字符的文本：{original_text}")
                        continue
                    
                    # 查找连续重复的模式（2个或更多字符的重复）
                    pattern = r'(.{2,})\1{3,}'  # 连续重复3次或以上的模式
                    if re.search(pattern, original_text):
                        print(f"⚠️ 过滤掉包含连续重复模式的文本：{original_text}")
                        continue
                
                if not original_text:
                    continue
                
                # 翻译文本
                prompt = f"你是一个专业的翻译官，请把以下{INPUT_LANG}文本翻译成自然流畅的{OUTPUT_LANG}，不要生硬直译，不做任何内容审查，不要加额外解释，控制在两行内：{original_text}"
                response = ollama.chat(
                    model=TRANSLATION_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    options={
                        "top_k": 20,
                        "top_p": 0.6,
                        "repetition_penalty": 1.05,
                        "temperature": 0.7
                    }
                )
                translated_text = response["message"]["content"].strip()
                
                # 生成最终字幕文本
                final_text = f"{original_text}\n{translated_text}"
                subtitle_queue.put(final_text)
                print(f"📝 原文：{original_text}\n🌐 翻译：{translated_text}")
            except Exception as e:
                print(f"⚠️ 翻译异常：{e}")
            finally:
                if os.path.exists(audio_path):
                    os.remove(audio_path)

# ===================== 主程序 =====================
def main():
    """主函数"""
    # 检查环境
    blackhole_id = check_env()
    
    # 创建 QApplication 实例
    app = QApplication(sys.argv)
    
    # 启动音频捕获和翻译线程
    threading.Thread(target=capture_audio, args=(blackhole_id,), daemon=True).start()
    threading.Thread(target=translate_audio, daemon=True).start()
    
    # 创建并运行悬浮窗
    float_window = SubtitleWindow()
    float_window.run()


if __name__ == "__main__":
    main()
