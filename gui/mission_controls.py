"""The live Mission Controls panel. No artwork, permissions or I/O."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class MissionSwitch(QPushButton):
    def __init__(self, name: str, callback, description: str):
        super().__init__()
        self.label = name
        self.description = description
        self.setCheckable(True)
        self.setMinimumHeight(37)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clicked.connect(lambda _checked: callback())
        self.display(False)

    def nextCheckState(self):
        # The switch reflects the app's state, not an optimistic UI toggle.
        pass

    def display(self, active: bool, available: bool = True, unavailable: str = "Unavailable"):
        self.setChecked(active)
        self.setEnabled(available)
        word = ("ON" if active else "OFF") if available else unavailable
        self.setText(f"{self.label}\n{word}")
        self.setAccessibleName(f"{self.label}: {word}")
        self.setAccessibleDescription(self.description)
        self.setToolTip(self.description if available else unavailable)


class MissionControls(QFrame):
    def __init__(self, *, mic, ptt, wake, motion, audio, looks, stop_voice):
        super().__init__()
        self.setObjectName("MissionControls")
        self.setStyleSheet("""
            QFrame#MissionControls {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #071b2b, stop:1 #020810);
                border: 1px solid #224b68; border-top: 2px solid #42c4ff; border-radius: 4px;
            }
            QLabel#MissionTitle { color:#afe8ff; font-size:11px; font-weight:bold; letter-spacing:2px; }
            QLabel#MissionHint { color:#8fb6cf; font-size:10px; }
            QPushButton {
                background:#071522; color:#b7ddf0; border:1px solid #254964;
                border-radius:3px; padding:3px 5px; font-weight:bold; font-size:10px;
            }
            QPushButton:checked { background:#0b3048; color:#e0f7ff; border:1px solid #60d1ff; }
            QPushButton:hover, QPushButton:focus { background:#12384d; border:2px solid #99e8ff; }
            QPushButton:disabled { background:#0a121b; color:#91a6b5; border:1px solid #33495b; }
        """)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 6, 8, 7)
        outer.setSpacing(5)
        header = QHBoxLayout()
        label = QLabel("MISSION CONTROLS  /  01")
        label.setObjectName("MissionTitle")
        header.addWidget(label)
        header.addStretch()
        hint = QLabel("LIVE INPUT")
        hint.setObjectName("MissionHint")
        header.addWidget(hint)
        outer.addLayout(header)
        grid = QGridLayout()
        grid.setHorizontalSpacing(5)
        grid.setVerticalSpacing(5)
        specs = (
            ("mic", "Microphone", mic, "Toggle microphone mute."),
            ("ptt", "Push to talk", ptt, "Hold the configured keyboard shortcut to speak while enabled."),
            ("wake", "Wake word", wake, "Toggle the installed local wake word detector. Setup remains in Controls."),
            ("motion", "Reactor motion", motion, "Switch the reactor between gentle motion and still."),
        )
        self.switches = {}
        for index, (key, title, callback, desc) in enumerate(specs):
            switch = MissionSwitch(title, callback, desc)
            self.switches[key] = switch
            grid.addWidget(switch, 0, index)
            grid.setColumnStretch(index, 1)
        outer.addLayout(grid)
        station = QWidget()
        actions = QHBoxLayout(station)
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(5)
        for title, callback in (("Audio devices", audio), ("Change look", looks), ("Stop speaking", stop_voice)):
            button = QPushButton(title)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(25)
            button.clicked.connect(lambda _checked, fn=callback: fn())
            actions.addWidget(button, 1)
        outer.addWidget(station)

    def sync(self, *, mic, ptt, wake, wake_ready, motion):
        self.switches["mic"].display(mic)
        self.switches["ptt"].display(ptt)
        self.switches["wake"].display(wake and wake_ready, wake_ready, "Needs setup")
        self.switches["motion"].display(motion)
