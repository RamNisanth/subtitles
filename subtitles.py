import sys
import time
import threading
from PyQt5 import QtWidgets, QtCore, QtGui
import pysrt
import webvtt

class Subtitle:
    def __init__(self, start, end, text):
        self.start = start
        self.end = end
        self.text = text

def parse_srt(file_path):
    subs = pysrt.open(file_path)
    return [Subtitle(s.start.ordinal/1000, s.end.ordinal/1000, s.text) for s in subs]

def parse_vtt(file_path):
    subs = webvtt.read(file_path)
    result = []
    for s in subs:
        start = time_to_seconds(s.start)
        end = time_to_seconds(s.end)
        result.append(Subtitle(start, end, s.text))
    return result

def time_to_seconds(t):
    h, m, s = t.split(':')
    s, ms = s.split('.')
    return int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000

class FloatingSubtitle(QtWidgets.QWidget):
    def __init__(self, subtitles):
        super().__init__()
        self.subtitles = subtitles
        self.offset = 0  # seconds
        self.start_time = None
        self.current_index = 0
        self.init_ui()
        self.running = False

    def init_ui(self):
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint | 
                            QtCore.Qt.WindowStaysOnTopHint |
                            QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.resize(800, 100)
        self.move(100, 500)

        self.label = QtWidgets.QLabel(self)
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setStyleSheet("color: black; font-size: 24px; background-color: rgba(255,255,255,150);")
        self.label.setGeometry(0, 0, 800, 100)

        # Offset adjustment
        self.offset_input = QtWidgets.QLineEdit(self)
        self.offset_input.setPlaceholderText("Offset in seconds")
        self.offset_input.setGeometry(10, 10, 150, 30)
        self.offset_input.returnPressed.connect(self.update_offset)

        # Start button
        self.start_btn = QtWidgets.QPushButton("Start", self)
        self.start_btn.setGeometry(170, 10, 100, 30)
        self.start_btn.clicked.connect(self.start_subtitles)

    def update_offset(self):
        try:
            self.offset = float(self.offset_input.text())
        except:
            self.offset = 0

    def start_subtitles(self):
        self.start_time = time.time()
        if not self.running:
            self.running = True
            threading.Thread(target=self.run_subtitles, daemon=True).start()

    def run_subtitles(self):
        while self.running:
            elapsed = time.time() - self.start_time + self.offset
            if self.current_index < len(self.subtitles):
                sub = self.subtitles[self.current_index]
                if elapsed >= sub.start and elapsed <= sub.end:
                    self.label.setText(sub.text)
                elif elapsed > sub.end:
                    self.current_index += 1
                    if self.current_index < len(self.subtitles):
                        self.label.setText(self.subtitles[self.current_index].text)
                    else:
                        self.label.setText("")
            time.sleep(0.05)

def main():
    app = QtWidgets.QApplication(sys.argv)

    # Load subtitle file
    subtitle_file, _ = QtWidgets.QFileDialog.getOpenFileName(None, "Open Subtitle", "", "Subtitle Files (*.srt *.vtt)")
    if not subtitle_file:
        sys.exit()

    if subtitle_file.endswith('.srt'):
        subs = parse_srt(subtitle_file)
    else:
        subs = parse_vtt(subtitle_file)

    window = FloatingSubtitle(subs)
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
