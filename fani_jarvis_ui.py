import math
import random
import sys

try:
    from PyQt6.QtCore import QPointF, QRectF, QTimer, Qt
    from PyQt6.QtGui import (
        QBrush,
        QColor,
        QFont,
        QLinearGradient,
        QPainter,
        QPainterPath,
        QPen,
        QRadialGradient,
    )
    from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget
except ImportError:
    from PySide6.QtCore import QPointF, QRectF, QTimer, Qt
    from PySide6.QtGui import (
        QBrush,
        QColor,
        QFont,
        QLinearGradient,
        QPainter,
        QPainterPath,
        QPen,
        QRadialGradient,
    )
    from PySide6.QtWidgets import QApplication, QMainWindow, QWidget


class JarvisHUD(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(1100, 700)

        self.ring_angle = 0.0
        self.inner_angle = 0.0
        self.spark_angle = 0.0
        self.pulse = 0.0
        self.scan_y = 0
        self.wave_phase = 0.0

        width = 1100
        height = 700
        self.stars = [
            (random.randint(0, width), random.randint(0, height), random.randint(1, 3))
            for _ in range(150)
        ]

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(16)

    def resizeEvent(self, event):
        width = max(self.width(), 1)
        height = max(self.height(), 1)
        self.stars = [
            (random.randint(0, width), random.randint(0, height), random.randint(1, 3))
            for _ in range(max(120, (width * height) // 5000))
        ]
        super().resizeEvent(event)

    def animate(self):
        self.ring_angle = (self.ring_angle + 0.7) % 360
        self.inner_angle = (self.inner_angle - 0.35) % 360
        self.spark_angle = (self.spark_angle + 1.8) % 360
        self.pulse = (self.pulse + 0.05) % (math.tau)
        self.wave_phase = (self.wave_phase + 0.08) % (math.tau)
        self.scan_y = (self.scan_y + 2) % max(self.height(), 1)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        cx, cy = w // 2, h // 2
        scale = min(w / 1100, h / 700)
        scale = max(0.75, min(scale, 1.35))

        self.draw_background(painter, w, h, cx, cy)
        self.draw_grid(painter, w, h)
        self.draw_neural_network(painter, w, h, cx, cy)
        self.draw_stars(painter)
        self.draw_corner_brackets(painter, w, h)
        self.draw_header(painter, w)

        painter.save()
        painter.translate(cx, cy - 8)
        painter.scale(scale, scale)
        self.draw_beams(painter)
        self.draw_glow(painter)
        self.draw_rings(painter)
        self.draw_globe(painter)
        self.draw_center_core(painter)
        self.draw_orbit_points(painter)
        painter.restore()

        self.draw_panels(painter, w, h)
        self.draw_side_charts(painter, w, h)
        self.draw_scanner(painter, w, h)
        self.draw_scan_cracks(painter, w, h)

    def draw_background(self, painter, w, h, cx, cy):
        background = QRadialGradient(cx, cy - 40, max(w, h) * 0.95)
        background.setColorAt(0, QColor(10, 22, 34))
        background.setColorAt(0.3, QColor(7, 14, 24))
        background.setColorAt(0.7, QColor(3, 8, 14))
        background.setColorAt(1, QColor(0, 1, 2))
        painter.fillRect(self.rect(), QBrush(background))

        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 255, 220, 6))
        painter.drawEllipse(QRectF(cx - w * 0.32, cy - h * 0.25, w * 0.64, h * 0.5))
        painter.setBrush(QColor(255, 196, 107, 7))
        painter.drawEllipse(QRectF(cx - w * 0.16, cy - h * 0.15, w * 0.32, h * 0.24))
        painter.setBrush(QColor(0, 120, 160, 8))
        painter.drawEllipse(QRectF(cx - w * 0.2, cy - h * 0.12, w * 0.4, h * 0.24))
        painter.restore()

    def draw_grid(self, painter, w, h):
        painter.save()
        painter.setPen(QPen(QColor(0, 255, 220, 7), 1))
        for x in range(0, w, 56):
            painter.drawLine(x, 0, x, h)
        for y in range(0, h, 56):
            painter.drawLine(0, y, w, y)

        painter.setPen(QPen(QColor(255, 196, 107, 7), 1))
        for y in range(0, h, 128):
            painter.drawLine(0, y, w, y)
        painter.restore()

    def draw_neural_network(self, painter, w, h, cx, cy):
        painter.save()
        points = []
        offset_y = cy - h * 0.18
        for row in range(3):
            for col in range(5):
                wave_x = math.sin(self.wave_phase + row * 0.75 + col * 0.45)
                wave_y = math.cos(self.wave_phase + col * 0.4)
                x = cx + (col - 2) * (w * 0.06) + wave_x * 12
                y = offset_y + (row - 1) * (h * 0.065) + wave_y * 8
                points.append((x, y))

        painter.setPen(QPen(QColor(0, 255, 220, 32), 1))
        for index, (x1, y1) in enumerate(points):
            for x2, y2 in points[index + 1:index + 4]:
                if math.hypot(x2 - x1, y2 - y1) < max(w, h) * 0.16:
                    painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        painter.setPen(Qt.PenStyle.NoPen)
        for index, (x, y) in enumerate(points):
            node_color = QColor(255, 196, 107, 140) if index % 3 == 0 else QColor(0, 255, 220, 130)
            painter.setBrush(node_color)
            painter.drawEllipse(QPointF(x, y), 3.4, 3.4)
            painter.setBrush(QColor(node_color.red(), node_color.green(), node_color.blue(), 28))
            painter.drawEllipse(QPointF(x, y), 9.0, 9.0)
        painter.restore()

    def draw_stars(self, painter):
        painter.save()
        for x, y, size in self.stars:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(180, 255, 250, 30 + size * 35))
            painter.drawEllipse(x, y, size, size)
        painter.restore()

    def draw_corner_brackets(self, painter, w, h):
        painter.save()
        painter.setPen(QPen(QColor(0, 255, 220, 120), 2))
        painter.drawLine(18, 18, 190, 18)
        painter.drawLine(18, 18, 18, 126)
        painter.drawLine(w - 190, 18, w - 18, 18)
        painter.drawLine(w - 18, 18, w - 18, 126)
        painter.drawLine(18, h - 18, 190, h - 18)
        painter.drawLine(18, h - 126, 18, h - 18)
        painter.drawLine(w - 190, h - 18, w - 18, h - 18)
        painter.drawLine(w - 18, h - 126, w - 18, h - 18)
        painter.restore()

    def draw_header(self, painter, w):
        painter.save()
        title_x = int(w / 2 - 220)
        title_y = 36

        painter.setPen(QColor(180, 255, 250, 100))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Medium))
        painter.drawText(52, title_y + 6, "FANI JARVIS / VISUAL CORE")

        painter.setPen(QColor(232, 247, 247))
        painter.setFont(QFont("Segoe UI", 25, QFont.Weight.Bold))
        painter.drawText(title_x, title_y + 18, "JARVIS ACTIVE GRID")

        painter.setPen(QColor(255, 196, 107, 170))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(QRectF(title_x, title_y + 45, 440, 20), Qt.AlignmentFlag.AlignCenter, "IMMERSIVE VOICE OPERATING SYSTEM")

        painter.setPen(QColor(0, 255, 220, 165))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        chips = [(w - 270, 24, 78, 28, "ONLINE"), (w - 186, 24, 86, 28, "VOICE"), (w - 96, 24, 50, 28, "HUD")]
        for x, y, width, height, text in chips:
            chip = QLinearGradient(x, y, x + width, y + height)
            chip.setColorAt(0, QColor(0, 40, 52, 205))
            chip.setColorAt(1, QColor(0, 18, 26, 185))
            painter.setPen(QPen(QColor(255, 196, 107, 95), 1))
            painter.setBrush(chip)
            painter.drawRoundedRect(QRectF(x, y, width, height), 10, 10)
            painter.drawText(QRectF(x, y + 2, width, height), Qt.AlignmentFlag.AlignCenter, text)
        painter.restore()

    def draw_beams(self, painter):
        painter.save()
        painter.rotate(-11)
        beam = QLinearGradient(-320, 0, 320, 0)
        beam.setColorAt(0, QColor(0, 0, 0, 0))
        beam.setColorAt(0.5, QColor(0, 255, 220, 36))
        beam.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setPen(QPen(QBrush(beam), 11))
        painter.drawLine(-360, -80, 360, 80)

        painter.rotate(22)
        beam2 = QLinearGradient(-300, 0, 300, 0)
        beam2.setColorAt(0, QColor(0, 0, 0, 0))
        beam2.setColorAt(0.5, QColor(255, 196, 107, 16))
        beam2.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setPen(QPen(QBrush(beam2), 9))
        painter.drawLine(-340, 18, 340, -18)
        painter.restore()

    def draw_glow(self, painter):
        painter.save()
        intensity = 85 + int(35 * (0.5 + 0.5 * math.sin(self.pulse)))
        glow = QRadialGradient(0, 0, 280)
        glow.setColorAt(0, QColor(0, 255, 220, intensity))
        glow.setColorAt(0.45, QColor(0, 145, 190, 65))
        glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(-255, -255, 510, 510)
        painter.restore()

    def draw_rings(self, painter):
        painter.save()
        self.draw_ring_ticks(painter)
        ring_specs = [
            (214, 3, 180, 1.0, [14, 10]),
            (182, 2, 145, -0.7, [6, 11]),
            (145, 2, 120, 0.45, [3, 13]),
        ]
        for radius, thickness, alpha, speed, dash in ring_specs:
            pen = QPen(QColor(0, 255, 220, alpha), thickness)
            pen.setDashPattern(dash)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.save()
            painter.rotate(self.ring_angle * speed)
            painter.drawEllipse(QRectF(-radius, -radius, radius * 2, radius * 2))
            painter.restore()

        painter.setPen(QPen(QColor(255, 196, 107, 110), 1))
        painter.save()
        painter.rotate(self.inner_angle)
        painter.drawEllipse(QRectF(-102, -102, 204, 204))
        painter.restore()
        painter.restore()

    def draw_ring_ticks(self, painter):
        painter.save()
        painter.rotate(self.ring_angle * 0.8)
        painter.setPen(QPen(QColor(0, 255, 220, 100), 2))
        for angle in range(0, 360, 15):
            painter.save()
            painter.rotate(angle)
            painter.drawLine(0, -222, 0, -202)
            if angle % 30 == 0:
                painter.drawLine(0, 202, 0, 222)
            painter.restore()
        painter.restore()

    def draw_globe(self, painter):
        painter.save()
        clip = QPainterPath()
        clip.addEllipse(QRectF(-136, -136, 272, 272))
        painter.setClipPath(clip)

        sphere = QRadialGradient(-58, -70, 202)
        sphere.setColorAt(0, QColor(248, 244, 228, 235))
        sphere.setColorAt(0.1, QColor(255, 208, 134, 205))
        sphere.setColorAt(0.35, QColor(0, 220, 206, 150))
        sphere.setColorAt(0.62, QColor(0, 98, 138, 230))
        sphere.setColorAt(1, QColor(0, 14, 22, 255))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(sphere)
        painter.drawEllipse(QRectF(-136, -136, 272, 272))

        orb_glow = QRadialGradient(-34, -42, 160)
        orb_glow.setColorAt(0, QColor(255, 255, 255, 42))
        orb_glow.setColorAt(0.45, QColor(255, 196, 107, 18))
        orb_glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(orb_glow)
        painter.drawEllipse(QRectF(-116, -116, 232, 232))

        painter.setPen(QPen(QColor(210, 255, 250, 60), 1))
        for y in (-88, -52, -16, 20, 56):
            width = math.sqrt(max(1, 136 * 136 - y * y)) * 2
            painter.drawEllipse(QRectF(-width / 2, y - 1, width, 2))

        painter.setPen(QPen(QColor(255, 196, 107, 34), 1))
        for x in (-92, -52, -12, 36, 88):
            painter.save()
            painter.translate(x, 0)
            painter.scale(0.54, 1)
            painter.drawEllipse(QRectF(-136, -136, 272, 272))
            painter.restore()

        contour = QPen(QColor(0, 255, 220, 62), 2)
        contour.setDashPattern([7, 10])
        painter.setPen(contour)

        left_arc = QPainterPath()
        left_arc.moveTo(-104, -18)
        left_arc.cubicTo(-60, -60, -10, -60, 50, -18)
        left_arc.cubicTo(88, 6, 100, 40, 84, 76)
        painter.drawPath(left_arc)

        right_arc = QPainterPath()
        right_arc.moveTo(-90, 54)
        right_arc.cubicTo(-30, 20, 18, 16, 80, 46)
        painter.drawPath(right_arc)

        painter.restore()

        painter.save()
        painter.setPen(QPen(QColor(255, 196, 107, 96), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QRectF(-136, -136, 272, 272))

        highlight = QRadialGradient(-60, -68, 174)
        highlight.setColorAt(0, QColor(255, 250, 232, 92))
        highlight.setColorAt(1, QColor(255, 255, 255, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(highlight)
        painter.drawEllipse(QRectF(-104, -106, 140, 140))
        painter.restore()

    def draw_center_core(self, painter):
        painter.save()
        core = QRadialGradient(0, 0, 90)
        core.setColorAt(0, QColor(255, 255, 248, 255))
        core.setColorAt(0.18, QColor(255, 205, 142, 205))
        core.setColorAt(0.45, QColor(0, 220, 206, 170))
        core.setColorAt(0.72, QColor(0, 120, 160, 110))
        core.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(core)
        painter.drawEllipse(-56, -56, 112, 112)

        halo = QRadialGradient(0, 0, 70)
        halo.setColorAt(0, QColor(255, 255, 255, 35))
        halo.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(halo)
        painter.drawEllipse(-40, -40, 80, 80)

        painter.setBrush(QColor(255, 255, 255, 245))
        painter.drawEllipse(-8, -8, 16, 16)
        painter.setPen(QPen(QColor(255, 196, 107, 150), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(-26, -26, 52, 52)

        painter.setPen(QPen(QColor(0, 255, 220, 105), 1))
        for angle in range(0, 360, 45):
            painter.save()
            painter.rotate(angle + self.inner_angle * 0.2)
            painter.drawLine(0, -18, 0, -38)
            painter.restore()
        painter.restore()

    def draw_orbit_points(self, painter):
        painter.save()
        painter.rotate(self.spark_angle)
        for index in range(12):
            angle = math.radians(index * 36)
            x = math.cos(angle) * 194
            y = math.sin(angle) * 194
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 196, 107, 150) if index % 3 == 0 else QColor(0, 255, 220, 150))
            painter.drawEllipse(QPointF(x, y), 4.5, 4.5)
            painter.setPen(QPen(QColor(0, 255, 220, 55), 1))
            painter.drawLine(0, 0, int(x), int(y))
        painter.restore()

    def draw_side_charts(self, painter, w, h):
        margin = max(24, int(w * 0.03))
        card_w = int(max(188, min(w * 0.18, 232)))
        left_x = margin
        right_x = w - card_w - margin
        top_y = int(h * 0.33)
        lower_y = int(h * 0.58)

        self.draw_chart_card(painter, left_x, top_y, card_w, 104, "SIGNAL FLOW", [28, 38, 22, 50, 42, 60, 36, 72], "teal")
        self.draw_chart_card(painter, left_x, lower_y, card_w, 104, "COMMAND LOAD", [15, 25, 18, 34, 28, 44, 40, 55], "amber")
        self.draw_chart_card(painter, right_x, top_y, card_w, 104, "SCAN MAP", [26, 20, 36, 30, 52, 46, 68, 58], "teal")
        self.draw_chart_card(painter, right_x, lower_y, card_w, 104, "RESPONSE", [22, 42, 30, 48, 34, 66, 40, 74], "amber")

    def draw_chart_card(self, painter, x, y, width, height, title, values, accent="teal"):
        painter.save()
        card = QLinearGradient(x, y, x + width, y + height)
        card.setColorAt(0, QColor(0, 24, 34, 185))
        card.setColorAt(1, QColor(0, 10, 16, 150))
        border = QColor(0, 255, 220, 65) if accent == "teal" else QColor(255, 196, 107, 70)
        painter.setPen(QPen(border, 1))
        painter.setBrush(card)
        painter.drawRoundedRect(QRectF(x, y, width, height), 16, 16)

        painter.setPen(QColor(240, 248, 248))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(x + 14, y + 22, title)

        line_color = QColor(0, 255, 220, 180) if accent == "teal" else QColor(255, 196, 107, 170)
        dot_color = QColor(255, 196, 107, 130) if accent == "teal" else QColor(0, 255, 220, 120)
        self.draw_sparkline(painter, x + 14, y + height - 14, x + width - 14, values, line_color, dot_color, amplitude=0.26)
        painter.restore()

    def draw_panels(self, painter, w, h):
        left_w = int(w * 0.23)
        right_w = int(w * 0.23)
        top_y = int(h * 0.14)
        bottom_y = int(h * 0.73)

        self.draw_panel(
            painter,
            48,
            top_y,
            left_w,
            142,
            "SYSTEM: ONLINE",
            "CPU 12%  |  RAM 4.1 GB",
            [22, 55, 88, 70, 48, 92, 120],
        )
        self.draw_panel(
            painter,
            w - right_w - 48,
            top_y,
            right_w,
            142,
            "CORE: QWEN",
            "MODEL READY  |  TOOL BUS STABLE",
            [40, 62, 44, 96, 74, 60, 108],
        )
        self.draw_small_card(painter, 48, bottom_y, 180, 118, "LATENCY", "38 ms", [12, 28, 18, 40, 22, 50, 25])
        self.draw_small_card(painter, w - 228, bottom_y, 180, 118, "ENERGY", "98%", [16, 46, 34, 56, 28, 62, 40])
        self.draw_center_strip(painter, w, h)

    def draw_scanner(self, painter, w, h):
        painter.save()
        y = self.scan_y
        painter.setPen(QPen(QColor(255, 196, 107, 95), 2))
        painter.drawLine(70, y, w - 70, y)

        band = QLinearGradient(70, y - 22, w - 70, y + 22)
        band.setColorAt(0, QColor(0, 255, 220, 0))
        band.setColorAt(0.5, QColor(255, 196, 107, 100))
        band.setColorAt(1, QColor(0, 255, 220, 0))
        painter.setPen(QPen(QBrush(band), 6))
        painter.drawLine(110, y, w - 110, y)

        painter.setPen(QPen(QColor(0, 255, 220, 45), 1))
        for x in range(90, w - 90, 38):
            painter.drawLine(x, y - 10, x, y + 10)

        painter.setPen(QPen(QColor(255, 196, 107, 22), 1))
        for x in range(0, w, 120):
            painter.drawLine(x, 0, x, h)
        painter.restore()

    def draw_scan_cracks(self, painter, w, h):
        painter.save()
        painter.setPen(QPen(QColor(255, 196, 107, 42), 1))
        cracks = [
            [(w * 0.18, h * 0.14), (w * 0.27, h * 0.22), (w * 0.31, h * 0.18)],
            [(w * 0.82, h * 0.14), (w * 0.74, h * 0.21), (w * 0.69, h * 0.17)],
            [(w * 0.2, h * 0.86), (w * 0.28, h * 0.78), (w * 0.33, h * 0.82)],
            [(w * 0.8, h * 0.86), (w * 0.71, h * 0.77), (w * 0.66, h * 0.81)],
        ]
        for crack in cracks:
            path = QPainterPath()
            path.moveTo(crack[0][0], crack[0][1])
            for point in crack[1:]:
                path.lineTo(point[0], point[1])
            painter.drawPath(path)
        painter.restore()

    def draw_center_strip(self, painter, w, h):
        painter.save()
        strip_w = int(w * 0.36)
        strip_h = 54
        x = int(w / 2 - strip_w / 2)
        y = int(h * 0.835)
        footer = QLinearGradient(x, y, x + strip_w, y + strip_h)
        footer.setColorAt(0, QColor(0, 30, 42, 140))
        footer.setColorAt(0.5, QColor(0, 52, 62, 210))
        footer.setColorAt(1, QColor(0, 22, 32, 140))
        painter.setPen(QPen(QColor(255, 196, 107, 70), 1))
        painter.setBrush(footer)
        painter.drawRoundedRect(QRectF(x, y, strip_w, strip_h), 20, 20)

        painter.setPen(QColor(210, 255, 255))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(QRectF(x + 16, y + 7, 140, 16), Qt.AlignmentFlag.AlignLeft, "VOICE CORE")
        painter.drawText(QRectF(x + 16, y + 24, 170, 16), Qt.AlignmentFlag.AlignLeft, "READY FOR COMMANDS")

        painter.setPen(QColor(255, 196, 107, 170))
        painter.drawText(QRectF(x + strip_w - 178, y + 7, 160, 16), Qt.AlignmentFlag.AlignRight, "NEURAL LINK")
        painter.drawText(QRectF(x + strip_w - 178, y + 24, 160, 16), Qt.AlignmentFlag.AlignRight, "STABLE  99.8%")
        painter.restore()

    def draw_footer(self, painter, w, h):
        painter.save()
        strip_w = 420
        strip_h = 56
        x = w / 2 - strip_w / 2
        y = h - 88
        footer = QLinearGradient(x, y, x + strip_w, y + strip_h)
        footer.setColorAt(0, QColor(0, 30, 42, 170))
        footer.setColorAt(0.5, QColor(0, 60, 70, 210))
        footer.setColorAt(1, QColor(0, 22, 32, 170))
        painter.setPen(QPen(QColor(0, 255, 220, 100), 2))
        painter.setBrush(footer)
        painter.drawRoundedRect(QRectF(x, y, strip_w, strip_h), 20, 20)

        painter.setPen(QColor(210, 255, 255))
        painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        painter.drawText(QRectF(x + 18, y + 8, 150, 18), Qt.AlignmentFlag.AlignLeft, "VOICE CORE")
        painter.drawText(QRectF(x + 18, y + 28, 190, 18), Qt.AlignmentFlag.AlignLeft, "READY FOR COMMANDS")

        painter.setPen(QColor(0, 255, 220, 180))
        painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        painter.drawText(QRectF(x + 252, y + 8, 150, 18), Qt.AlignmentFlag.AlignRight, "NEURAL LINK")
        painter.drawText(QRectF(x + 252, y + 28, 150, 18), Qt.AlignmentFlag.AlignRight, "STABLE  99.8%")
        painter.restore()

    def draw_panel(self, painter, x, y, width, height, title, data, bars):
        painter.save()
        panel = QLinearGradient(x, y, x + width, y + height)
        panel.setColorAt(0, QColor(0, 34, 44, 210))
        panel.setColorAt(1, QColor(0, 16, 24, 175))
        painter.setPen(QPen(QColor(255, 196, 107, 80), 1))
        painter.setBrush(panel)
        painter.drawRoundedRect(QRectF(x, y, width, height), 18, 18)

        painter.setPen(QPen(QColor(0, 255, 220, 70), 1))
        painter.drawLine(x + 18, y + 40, x + width - 18, y + 40)

        painter.setPen(QColor(240, 248, 248))
        painter.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        painter.drawText(x + 16, y + 28, title)

        painter.setPen(QColor(255, 196, 107))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(x + 16, y + 60, data)

        chart_top = y + 78
        chart_bottom = y + height - 18
        chart_left = x + 16
        chart_right = x + width - 16
        painter.setPen(QPen(QColor(0, 255, 220, 40), 1))
        painter.drawLine(chart_left, chart_top, chart_right, chart_top)

        self.draw_sparkline(painter, chart_left, chart_bottom, chart_right, bars)
        painter.restore()

    def draw_small_card(self, painter, x, y, width, height, label, value, bars):
        painter.save()
        card = QLinearGradient(x, y, x + width, y + height)
        card.setColorAt(0, QColor(0, 28, 38, 195))
        card.setColorAt(1, QColor(0, 12, 18, 160))
        painter.setPen(QPen(QColor(255, 196, 107, 72), 1))
        painter.setBrush(card)
        painter.drawRoundedRect(QRectF(x, y, width, height), 18, 18)

        painter.setPen(QColor(180, 240, 240))
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(x + 14, y + 26, label)

        painter.setPen(QColor(255, 196, 107))
        painter.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        painter.drawText(x + 14, y + 56, value)

        self.draw_mini_bars(painter, x + 14, y + 86, width - 28, bars)
        painter.restore()

    def draw_sparkline(self, painter, left, bottom, right, bars, line_color=None, dot_color=None, amplitude=0.42):
        painter.save()
        line = QPainterPath()
        steps = max(len(bars) - 1, 1)
        for index, bar_height in enumerate(bars[:7]):
            x = left + (right - left) * (index / steps)
            y = bottom - bar_height * amplitude
            if index == 0:
                line.moveTo(x, y)
            else:
                prev_x = left + (right - left) * ((index - 1) / steps)
                prev_y = bottom - bars[index - 1] * amplitude
                ctrl_x = (prev_x + x) / 2
                line.cubicTo(ctrl_x, prev_y, ctrl_x, y, x, y)

        if line_color is None:
            line_color = QColor(0, 255, 220, 170)
        if dot_color is None:
            dot_color = QColor(255, 196, 107, 145)

        painter.setPen(QPen(line_color, 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(line)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(dot_color)
        for index, bar_height in enumerate(bars[:7]):
            x = left + (right - left) * (index / steps)
            y = bottom - bar_height * amplitude
            painter.drawEllipse(QPointF(x, y), 3.2, 3.2)
        painter.restore()

    def draw_mini_bars(self, painter, x, y, width, bars):
        painter.save()
        count = min(7, len(bars))
        gap = 10
        bar_width = max(12, int((width - gap * (count - 1)) / count))
        for index, bar_height in enumerate(bars[:count]):
            left = x + index * (bar_width + gap)
            top = y + 24 - bar_height * 0.4
            bar = QLinearGradient(left, top, left, y + 24)
            bar.setColorAt(0, QColor(0, 255, 220, 190))
            bar.setColorAt(1, QColor(255, 196, 107, 85))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(bar)
            painter.drawRoundedRect(QRectF(left, top, bar_width, bar_height * 0.4), 4, 4)
        painter.restore()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FANI JARVIS - Premium Interface")
        self.setMinimumSize(1100, 700)
        self.setCentralWidget(JarvisHUD())
        self.setStyleSheet("background-color: #02070b;")
        self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())