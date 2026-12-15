"""Reference-inspired appearance presets for the Mark 58 LOOK panel."""
from dataclasses import dataclass


@dataclass(frozen=True)
class HudPreset:
    name: str
    centre: str
    accent: str
    backdrop: str
    glow: int
    glass: int
    blurb: str
    hidden: tuple[str, ...] = ()
    layout: str = "original"

    def options(self):
        return {
            "panels": "hud", "motion": "calm", "backdrop": self.backdrop,
            "layout": self.layout,
            "glow": self.glow, "glass": self.glass,
            "parallax": False, "scanlines": False,
            "modules": {k: k not in self.hidden
                        for k in ("systems", "windows", "network", "status", "tasks")},
        }


HUD_PRESETS = (
    HudPreset("Sajil Cockpit", "core", "#367aff", "grid", 95, 66,
              "The J.A.R.V.I.S. cobalt reactor, arcade-black panels and icon-only controls.",
              hidden=("windows", "network", "status"), layout="cockpit"),
    HudPreset("Command Deck", "deck", "#36CEFF", "grid", 82, 66,
              "Cyan instruments and a full command HUD."),
    HudPreset("Sentinel", "face", "#99E4FF", "plain", 78, 72,
              "Ice-blue avatar against a clean black backdrop.", ("windows", "network")),
    HudPreset("Ember Nexus", "deck", "#FF812E", "plain", 94, 42,
              "Warm amber rings with minimal panels.", ("systems", "windows", "network")),
    HudPreset("Flux Reactor", "core", "#249FFF", "hex", 98, 58,
              "Electric-blue 3D reactor with a dark hex grid.", ("windows",)),
)
