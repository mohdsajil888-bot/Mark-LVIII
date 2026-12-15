"""Clickable cockpit controls adapted from Mohd Sajil's J.A.R.V.I.S. UI."""
from PyQt6.QtCore import QByteArray, QSize, Qt
from PyQt6.QtGui import QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QPushButton


PATHS = {
    "brand": "M3 7 12 2 21 7 21 17 12 22 3 17Z M8 14 12 16 15 14 15 8 10 8",
    "mic": "M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0Z M5 11a7 7 0 0 0 14 0M12 18v4M9 22h6",
    "muted": "M9 5a3 3 0 0 1 6 0v6M9 9v3a3 3 0 0 0 4 3M5 11a7 7 0 0 0 12 6M19 11v2M12 18v4M2 2l20 20",
    "talk": "M3 10v4M7 6v12M12 3v18M17 7v10M21 10v4",
    "wake": "M3 8q-2 4 0 8M7 6q-4 6 0 12M17 6q4 6 0 12M21 8q2 4 0 8M10 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0",
    "motion": "M3 10a9 9 0 1 1 2 8M3 4v6h6M10 8l6 4-6 4Z",
    "still": "M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M10 9v6M14 9v6",
    "audio": "M3 16v-4a9 9 0 1 1 18 0v4M3 13h4v7H5l-2-2ZM21 13h-4v7h2l2-2Z",
    "look": "M4 6h8M16 6h4M4 12h2M10 12h10M4 18h10M18 18h2M12 4h4v4h-4ZM6 10h4v4H6ZM14 16h4v4h-4Z",
    "stop": "M5 5h14v14H5Z",
    "plus": "M4 12h16M12 4v16",
    "send": "M5 12l7-7 7 7M12 5v15",
    "history": "M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2",
    "studio": "M3 3h6v6H3ZM15 15h6v6h-6ZM9 6h6q3 0 3 3v6M6 9v6q0 3 3 3h2",
    "desk": "M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z",
    "shield": "M12 2 4 5v6q0 7 8 11 8-4 8-11V5ZM9 12l2 2 4-5",
    "workspace": "M2 6h7l2 2h11v12H2ZM2 10h20",
    "more": "M5 12h.5M12 12h.5M19 12h.5",
    "down": "M6 9l6 6 6-6",
    "pulse": "M2 12h5l3-8 4 16 3-8h5",
    "list": "M4 6l2 2 3-4M12 6h9M4 16l2 2 3-4M12 16h9",
    "chat": "M4 4h16v13h-9l-6 4v-4H4Z M8 9h8M8 12h5",
}


def icon(name, color="#c3d2ec", size=20):
    svg = f'<svg viewBox="0 0 24 24" width="24" height="24" xmlns="http://www.w3.org/2000/svg"><path d="{PATHS[name]}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    pix = QPixmap(size * 2, size * 2)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    QSvgRenderer(QByteArray(svg.encode())).render(p)
    p.end()
    pix.setDevicePixelRatio(2)
    return QIcon(pix)


class SajilControls(QFrame):
    def __init__(self, **callbacks):
        super().__init__()
        self.setAccessibleName("Sajil cockpit controls")
        self.setStyleSheet("""
            QFrame {background:#060e1c; border:1px solid #192849; border-radius:6px;}
            QPushButton {background:#0a1528; border:1px solid #24375b; border-radius:4px;}
            QPushButton:checked {background:#163568; border-color:#527fff;}
            QPushButton:hover, QPushButton:focus {border:2px solid #9ab6ff;}
            QPushButton:disabled {background:#080e19; border-color:#17263d;}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 4, 5, 4)
        layout.setSpacing(4)
        self.buttons = {}
        for key, label in (
            ("mic", "Microphone mute"), ("talk", "Push-to-talk mode"), ("wake", "Wake word"),
            ("motion", "Reactor motion"), ("audio", "Audio devices"), ("look", "Choose a look"),
            ("stop", "Stop speaking"),
        ):
            b = QPushButton()
            b.setIcon(icon(key))
            b.setIconSize(QSize(17, 17))
            b.setFixedSize(34, 30)
            b.setAccessibleName(label)
            b.setToolTip(label)
            b.setCheckable(key in ("mic", "talk", "wake", "motion"))
            b.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            b.clicked.connect(lambda _=False, cb=callbacks[key]: cb())
            layout.addWidget(b)
            self.buttons[key] = b

    def sync(self, *, mic, ptt, wake, wake_ready, motion):
        b = self.buttons["mic"]
        b.setIcon(icon("mic" if mic else "muted"))
        b.setAccessibleName("Mute microphone" if mic else "Unmute microphone")
        b.setToolTip(b.accessibleName())
        b.setChecked(not mic)
        self.buttons["talk"].setChecked(ptt)
        self.buttons["wake"].setChecked(wake)
        self.buttons["wake"].setEnabled(wake_ready)
        self.buttons["motion"].setChecked(motion)
        self.buttons["motion"].setIcon(icon("motion" if motion else "still"))
