import os
import random
import sys

from PyQt5 import uic
from PyQt5.QtCore import QPointF, Qt, QTimer
from PyQt5.QtGui import QColor, QPainter, QPen, QPixmap
from PyQt5.QtWidgets import QApplication, QGraphicsDropShadowEffect, QWidget

UI_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.ui")


NAMES = ["Đèn", "Quạt", "Máy lạnh", "Tivi"]


def drawing(i, on):
    """Hình SVG của thiết bị thứ i (0 đến 3) khi bật hoặc tắt."""
    if i == 0:  # đèn
        rays = ('<path stroke="#f59f00" d="M60 4v8M28 16l6 6M92 16l-6 6M16 46h9M104 46h-9"/>'
                if on else "")
        return f'''{rays}<path d="M49 78C49 67 35 61 35 44a25 25 0 0 1 50 0C85 61 71 67 71 78Z"
          fill="{'#ffd83d' if on else '#e2e8f0'}"/><path d="M53 78l-3-28 10 7 10-7-3 28"/>
          <path d="M49 85h22M49 92h22M54 99h12" stroke-width="5"/>'''
    if i == 1:  # quạt
        color = "#38bdf8" if on else "#cbd5e1"
        blades = "".join(
            f'<ellipse cx="60" cy="29" rx="11" ry="17" fill="{color}" '
            f'transform="rotate({angle} 60 46)"/>' for angle in (0, 120, 240))
        wind = ('<path stroke="#38bdf8" d="M102 34h14M104 46h14M102 58h14"/>' if on else "")
        return f'''<circle cx="60" cy="46" r="38"/>{blades}<circle cx="60" cy="46" r="8"
          fill="#475569"/><path d="M60 84v18M40 104h40" stroke-width="6"/>{wind}'''
    if i == 2:  # máy lạnh
        wind = ('<path stroke="#38bdf8" stroke-width="4" d="M34 76q-8 10 0 22'
                'M60 76q-8 10 0 22M86 76q-8 10 0 22"/>' if on else "")
        return f'''<rect x="10" y="24" width="100" height="42" rx="10" fill="#f8fafc"/>
          <path d="M22 55h76"/><circle cx="96" cy="37" r="4" stroke="none"
          fill="{'#22c55e' if on else '#94a3b8'}"/>{wind}'''
    screen = "#3b82f6" if on else "#334155"  # tivi
    picture = ('<circle cx="39" cy="39" r="8" fill="#fde047" stroke="none"/>'
               '<path d="M16 72l29-25 17 15 15-12 27 22Z" fill="#22c55e" stroke="none"/>'
               if on else "")
    return f'''<rect x="10" y="18" width="100" height="66" rx="6" fill="{screen}"/>
      {picture}<path d="M60 84v14M38 100h44" stroke-width="5"/>'''


def device_pixmap(i, on):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="110" '
           'viewBox="0 0 120 110" fill="none" stroke="#475569" stroke-width="3" '
           f'stroke-linecap="round" stroke-linejoin="round">{drawing(i, on)}</svg>')
    pix = QPixmap()
    pix.loadFromData(svg.encode(), "SVG")
    return pix


class Chart(QWidget):
    """Nhiệt độ (trục trái, 20-40 °C) và độ ẩm (trục phải, 0-100 %)."""

    def __init__(self):
        super().__init__()
        self.temps = []
        self.hums = []
        self.setMinimumWidth(360)

    def add(self, temp, hum):
        self.temps = (self.temps + [temp])[-40:]
        self.hums = (self.hums + [hum])[-40:]
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        left, top = 38, 36
        w, h = self.width() - 90, self.height() - top - 12
        orange, blue = QColor("#f97316"), QColor("#1c7ed6")

        # Chú thích
        p.setPen(orange)
        p.drawText(left, 16, "● Nhiệt độ (°C)")
        p.setPen(blue)
        p.drawText(left + 140, 16, "● Độ ẩm (%)")

        # Lưới và hai trục
        for k in range(5):
            y = int(top + h * k / 4)
            p.setPen(QColor("#dbe3ef"))
            p.drawLine(left, y, left + w, y)
            p.setPen(orange)
            p.drawText(5, y + 5, f"{40 - 5 * k}°")
            p.setPen(blue)
            p.drawText(left + w + 8, y + 5, f"{100 - 25 * k}%")

        for values, low, high, color in ((self.temps, 20, 40, orange),
                                         (self.hums, 0, 100, blue)):
            p.setPen(QPen(color, 3))
            points = [QPointF(left + w * i / 39, top + h * (high - v) / (high - low))
                      for i, v in enumerate(values)]
            for start, end in zip(points, points[1:]):
                p.drawLine(start, end)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi(UI_FILE, self)

        # Đặt file logo.png cạnh main.py để hiện logo trường
        logo = QPixmap(os.path.join(os.path.dirname(UI_FILE), "logo.png"))
        if not logo.isNull():
            self.lblLogo.setPixmap(logo.scaled(
                180, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        for i in range(1, 5):
            getattr(self, f"name{i}").setText(NAMES[i - 1])
            button = getattr(self, f"btn{i}")
            button.toggled.connect(lambda on, i=i: self.set_light(i, on))
            getattr(self, f"bulb{i}").setPixmap(device_pixmap(i - 1, False))

        for box in (self.room1, self.room2, self.chartBox):
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(28)
            shadow.setOffset(0, 8)
            shadow.setColor(QColor(30, 64, 120, 50))
            box.setGraphicsEffect(shadow)

        self.chart = Chart()
        self.chartLayout.addWidget(self.chart)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.read_sensors)
        self.timer.start(1000)
        self.read_sensors()

    def set_light(self, i, on):
        getattr(self, f"bulb{i}").setPixmap(device_pixmap(i - 1, on))
        getattr(self, f"btn{i}").setText("BẬT" if on else "TẮT")
        print(f"{NAMES[i - 1]}: {'ON' if on else 'OFF'}")  # gửi lệnh phần cứng tại đây

    def read_sensors(self):
        # Số liệu GIẢ LẬP, thay bằng dữ liệu từ cảm biến thật
        for room in (1, 2):
            temp = random.uniform(28, 31)
            hum = random.uniform(60, 70)
            getattr(self, f"temp{room}").setText(f"Nhiệt độ: {temp:.1f} °C")
            getattr(self, f"hum{room}").setText(f"Độ ẩm: {hum:.1f} %")
            if room == 1:  # biểu đồ hiển thị số liệu phòng khách
                self.chart.add(temp, hum)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
