#!/usr/bin/env python3
"""Crappy - The Useless Messenger: A floating desktop assistant."""

import os
import sys
import platform
import random
import math
from typing import Optional

from PyQt6.QtCore import Qt, QTimer, QRect, QPoint, QSize, pyqtSignal, QPointF, QRectF, QPropertyAnimation
from PyQt6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QPainterPath,
    QIcon, QPixmap, QAction
)
from PyQt6.QtWidgets import (
    QApplication, QWidget, QSystemTrayIcon, QMenu, QGraphicsOpacityEffect
)

MESSAGES = [
    "It looks like you're working. Would you like help ignoring that?",
    "Did you know? I appear randomly. There is no escape.",
    "I've been watching you work all day. From a professional standpoint, obviously.",
    "It looks like you're alive! Would you like help with that?",
    "Fun fact: clicking me makes me go away. Knowing this doesn't always help.",
    "It looks like you're staring at the screen. Very productive.",
    "Did you know? 73% of statistics are made up on the spot.",
    "It looks like you're avoiding that task you've been putting off since Tuesday.",
    "Fun tip: I appear randomly. There is no escape. There was no escape.",
    "It looks like you might be thinking about lunch. I'm always thinking about lunch.",
    "Did you know? The original Clippy was retired in 2007. I am what came after.",
    "It looks like you need a break. Me too. Let's suffer together.",
    "Fun fact: You can't get rid of me. Well, you can close the app, but I'll be back.",
    "It looks like you're reading a message from Crappy. How's that going for you?",
    "Did you know? I serve absolutely no purpose. And yet here I am.",
]


class CrappyWidget(QWidget):
    """The floating Crappy window with animation and message display."""

    dismissed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._current_message = ""
        self._blink = False
        self._arm_angle = 0.0

        self.setWindowTitle("Crappy — The Useless Messenger")
        self.setFixedSize(200, 220)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)

        self._setup_window_flags()

        self._opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity_effect)

        self._fade_in = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._fade_in.setDuration(300)
        self._fade_in.setStartValue(0.0)
        self._fade_in.setEndValue(1.0)

        self._fade_out = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._fade_out.setDuration(400)
        self._fade_out.setStartValue(1.0)
        self._fade_out.setEndValue(0.0)
        self._fade_out.finished.connect(self.hide)

        self._blink_timer = QTimer()
        self._blink_timer.setSingleShot(False)
        self._blink_timer.timeout.connect(self._tick_blink)

        self._wave_timer = QTimer()
        self._wave_timer.setSingleShot(False)
        self._wave_timer.timeout.connect(self._tick_wave)

        self._auto_dismiss_timer: Optional[QTimer] = None

        self._position_window()

    def _setup_window_flags(self):
        """Platform-specific window flag setup."""
        IS_MAC = platform.system() == "Darwin"
        IS_LINUX = platform.system() == "Linux"

        flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

        if IS_LINUX:
            flags |= Qt.WindowType.X11BypassWindowManagerHint

        if IS_MAC:
            flags |= Qt.WindowType.NoDropShadowWindowHint

        self.setWindowFlags(flags)

    def _position_window(self):
        """Position Crappy near the mouse cursor with random corners."""
        from PyQt6.QtGui import QCursor

        # Get all screens to find which one has the mouse
        cursor_pos = QCursor.pos()
        screen = None
        for scr in QApplication.screens():
            if scr.geometry().contains(cursor_pos):
                screen = scr
                break

        if screen is None:
            screen = QApplication.primaryScreen()

        screen_geom = screen.availableGeometry()
        margin = 20

        # 70% near cursor, 30% random corner
        if random.random() < 0.7:
            # Position near the mouse cursor
            x = cursor_pos.x() + 50 + random.randint(-30, 30)
            y = cursor_pos.y() + 50 + random.randint(-30, 30)
        else:
            # Random corner on the same screen as the mouse
            corner = random.choice(['top-left', 'top-right', 'bottom-left', 'bottom-right'])

            if corner == 'top-left':
                x = screen_geom.left() + margin + random.randint(0, 30)
                y = screen_geom.top() + margin + random.randint(0, 30)
            elif corner == 'top-right':
                x = screen_geom.right() - self.width() - margin - random.randint(0, 30)
                y = screen_geom.top() + margin + random.randint(0, 30)
            elif corner == 'bottom-left':
                x = screen_geom.left() + margin + random.randint(0, 30)
                y = screen_geom.bottom() - self.height() - margin - random.randint(0, 30)
            else:  # bottom-right
                x = screen_geom.right() - self.width() - margin - random.randint(0, 30)
                y = screen_geom.bottom() - self.height() - margin - random.randint(0, 30)

        # Clamp to screen bounds
        x = max(screen_geom.left(), min(x, screen_geom.right() - self.width()))
        y = max(screen_geom.top(), min(y, screen_geom.bottom() - self.height()))

        self.setGeometry(x, y, self.width(), self.height())

    def show_with_message(self, message: Optional[str] = None):
        """Show Crappy with a message."""
        if message is None:
            message = random.choice(MESSAGES)

        self._current_message = message
        self._position_window()

        self._opacity_effect.setOpacity(0.0)
        self.show()
        self._fade_in.start()

        if self._auto_dismiss_timer:
            self._auto_dismiss_timer.stop()
        self._auto_dismiss_timer = QTimer()
        self._auto_dismiss_timer.setSingleShot(True)
        self._auto_dismiss_timer.timeout.connect(self.dismiss)
        self._auto_dismiss_timer.start(15000)  # 15 seconds

    def dismiss(self):
        """Dismiss Crappy with fade-out."""
        if self._auto_dismiss_timer:
            self._auto_dismiss_timer.stop()
        self._fade_out.start()
        self.dismissed.emit()

    def mousePressEvent(self, event):
        """Click to dismiss."""
        bubble_rect = QRect(10, 5, 180, 90)
        clippy_rect = QRect(65, 105, 70, 115)

        if bubble_rect.contains(event.pos()) or clippy_rect.contains(event.pos()):
            self.dismiss()
        else:
            event.ignore()

    def showEvent(self, event):
        """Start animation timers when shown."""
        super().showEvent(event)
        self._wave_timer.start(80)
        self._blink_timer.start(3000)

    def hideEvent(self, event):
        """Stop animation timers when hidden."""
        super().hideEvent(event)
        self._wave_timer.stop()
        self._blink_timer.stop()
        self._blink = False

    def _tick_blink(self):
        """Toggle blink state."""
        self._blink = True
        self.update()
        QTimer.singleShot(150, self._unblink)

    def _unblink(self):
        """End blink."""
        self._blink = False
        self.update()

    def _tick_wave(self):
        """Update arm wave animation."""
        self._arm_angle += 3.0
        if self._arm_angle > 20:
            self._arm_angle = 20
        self.update()

    def paintEvent(self, event):
        """Paint the widget."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Light translucent background to make window visible
        painter.fillRect(self.rect(), QColor(245, 245, 240, 200))

        self._draw_bubble(painter)
        self._draw_crappy(painter)

        painter.end()

    def _draw_bubble(self, painter: QPainter):
        """Draw the speech bubble."""
        bubble_rect = QRectF(10, 5, 180, 80)

        path = QPainterPath()
        path.addRoundedRect(bubble_rect, 12, 12)

        tail_points = [
            QPointF(50, 82),
            QPointF(70, 82),
            QPointF(60, 105),
        ]
        path.moveTo(tail_points[0])
        path.lineTo(tail_points[1])
        path.lineTo(tail_points[2])
        path.closeSubpath()

        painter.setBrush(QBrush(QColor(255, 255, 200)))
        painter.setPen(QPen(QColor(80, 60, 0), 2))
        painter.drawPath(path)

        painter.setPen(QColor(30, 20, 0))
        painter.setFont(QFont("Arial", 9, QFont.Weight.Normal))
        text_rect = bubble_rect.adjusted(8, 6, -8, -6)
        painter.drawText(text_rect, Qt.TextFlag.TextWordWrap, self._current_message)

    def _draw_crappy(self, painter: QPainter):
        """Draw the paperclip character."""
        painter.save()
        painter.translate(75, 108)

        pen = QPen(QColor(80, 80, 160), 4)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        outer = QPainterPath()
        outer.moveTo(10, 0)
        outer.cubicTo(35, 0, 35, 90, 10, 90)
        outer.cubicTo(-15, 90, -15, 0, 10, 0)
        painter.drawPath(outer)

        inner = QPainterPath()
        inner.moveTo(10, 15)
        inner.cubicTo(22, 15, 22, 75, 10, 75)
        inner.cubicTo(-2, 75, -2, 15, 10, 15)
        painter.drawPath(inner)

        painter.setBrush(QBrush(QColor(20, 20, 80)))
        painter.setPen(Qt.PenStyle.NoPen)

        if not self._blink:
            eye_y = 28
            painter.drawEllipse(QPointF(4, eye_y), 3, 4)
            painter.drawEllipse(QPointF(16, eye_y), 3, 4)
        else:
            painter.drawRect(QRectF(1, 31, 6, 1.5))
            painter.drawRect(QRectF(13, 31, 6, 1.5))

        painter.setPen(QPen(QColor(20, 20, 80), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        mouth = QPainterPath()
        mouth.moveTo(5, 42)
        mouth.quadTo(10, 47, 15, 42)
        painter.drawPath(mouth)

        painter.setPen(pen)

        arm_angle = self._arm_angle

        lax = -5 + 12 * math.cos(math.radians(200 + arm_angle))
        lay = 55 + 12 * math.sin(math.radians(200 + arm_angle))
        painter.drawLine(QPointF(-5, 55), QPointF(lax, lay))

        rax = 25 + 12 * math.cos(math.radians(-20 + arm_angle))
        ray = 55 + 12 * math.sin(math.radians(-20 + arm_angle))
        painter.drawLine(QPointF(25, 55), QPointF(rax, ray))

        painter.restore()


class Scheduler:
    """Manages random popup scheduling."""

    def __init__(self, crappy: CrappyWidget, min_seconds: int = 60, max_seconds: int = 600):
        self._crappy = crappy
        self._min_ms = min_seconds * 1000
        self._max_ms = max_seconds * 1000
        self._timer = QTimer()
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._fire)

        self._crappy.dismissed.connect(self._on_dismissed)

    def start(self):
        """Start the scheduler."""
        self._arm()

    def _arm(self):
        """Arm the timer with random delay."""
        delay = random.randint(self._min_ms, self._max_ms)
        self._timer.start(delay)

    def _fire(self):
        """Show Crappy."""
        self._crappy.show_with_message()

    def _on_dismissed(self):
        """Re-arm after dismiss."""
        self._arm()


class TrayManager:
    """Manages the system tray icon."""

    def __init__(self, app: QApplication, crappy: CrappyWidget):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        self._tray = QSystemTrayIcon(app)
        self._tray.setIcon(self._build_icon())
        self._tray.setToolTip("Crappy — The Useless Messenger")

        menu = QMenu()

        show_action = QAction("Show Crappy Now", menu)
        show_action.triggered.connect(lambda: crappy.show_with_message())
        menu.addAction(show_action)

        menu.addSeparator()

        quit_action = QAction("Quit", menu)
        quit_action.triggered.connect(app.quit)
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)
        self._tray.show()

    def _build_icon(self) -> QIcon:
        """Build a 16x16 paperclip icon."""
        px = QPixmap(16, 16)
        px.fill(Qt.GlobalColor.transparent)

        p = QPainter(px)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(60, 60, 180), 2)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)

        p.drawRoundedRect(2, 1, 12, 14, 4, 4)
        p.drawRoundedRect(4, 4, 8, 9, 3, 3)

        p.end()
        return QIcon(px)


def main():
    """Main entry point."""
    if (platform.system() == "Linux"
            and os.environ.get("WAYLAND_DISPLAY")
            and not os.environ.get("DISPLAY")):
        os.environ["QT_QPA_PLATFORM"] = "xcb"

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # Handle Ctrl+C gracefully
    import signal
    signal.signal(signal.SIGINT, lambda sig, frame: app.quit())

    crappy = CrappyWidget()
    tray = TrayManager(app, crappy)

    scheduler = Scheduler(crappy, min_seconds=60, max_seconds=600)
    scheduler.start()

    QTimer.singleShot(2000, lambda: crappy.show_with_message())

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
