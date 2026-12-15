"""Cobalt optical-stack drawing adapted from Mohd Sajil's J.A.R.V.I.S. cockpit."""
import math
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (QBrush, QColor, QLinearGradient, QPainter, QPainterPath,
                         QPen, QPixmap, QPolygonF, QRadialGradient)


def mix(a, b, t):
    a, b = QColor(a), QColor(b)
    return QColor(*[round(x * (1 - t) + y * t) for x, y in zip(a.getRgb(), b.getRgb())])


def alpha(c, n):
    c = QColor(c)
    c.setAlpha(int(n))
    return c


def rect(r):
    return QRectF(-r, -r, r * 2, r * 2)


def polar(r, a):
    a = math.radians(a)
    return QPointF(r * math.cos(a), -r * math.sin(a))


def band(p, ri, ro, a, length, brush, edge=None, bevel=0):
    path = QPainterPath()
    path.arcMoveTo(rect(ro), a)
    path.arcTo(rect(ro), a, length)
    path.arcTo(rect(ri), a + length - bevel, -length + bevel * 2)
    path.closeSubpath()
    p.setBrush(QBrush(QColor(brush) if isinstance(brush, str) else brush))
    p.setPen(QPen(edge, 0.7) if edge else Qt.PenStyle.NoPen)
    p.drawPath(path)


def radial(r, stops):
    g = QRadialGradient(0, 0, r)
    for x, color in stops:
        g.setColorAt(x, QColor(color))
    return g


def disc(p, r, brush):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(QColor(brush) if isinstance(brush, str) else brush))
    p.drawEllipse(rect(r))


def ring(p, r, width, color, a=0, length=360):
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(color), width))
    p.drawArc(rect(r), round(a * 16), round(length * 16))


def ticks(p, n, r, size, color, width, major=5):
    p.setPen(QPen(color, width))
    for i in range(n):
        a = i * 360 / n
        p.drawLine(polar(r, a), polar(r + size * (1.9 if i % major == 0 else 1), a))


class SajilReactor:
    key = None

    def build(self, side):
        blue = QColor(self.accent)
        ice = mix(blue, "#ffffff", 0.78)
        dark = mix(blue, "#00010a", 0.64)
        white = QColor("#f6fcff")

        def layer():
            pix = QPixmap(side, side)
            pix.fill(Qt.GlobalColor.transparent)
            p = QPainter(pix)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.translate(side / 2, side / 2)
            p.scale(side / 600, side / 600)
            return pix, p

        self.back, p = layer()
        disc(
            p,
            300,
            radial(
                300,
                [
                    (0, blue),
                    (0.55, dark),
                    (0.73, alpha(blue, 76)),
                    (0.84, alpha(blue, 26)),
                    (1, alpha(blue, 0)),
                ],
            ),
        )
        for r, w, c in [
            (266, 0.7, alpha(blue, 92)),
            (242, 0.9, alpha(blue, 152)),
            (222, 2, blue),
            (219, 5, dark),
        ]:
            ring(p, r, w, c)
        ticks(p, 180, 246, 4, alpha(ice, 139), 0.85)
        for i in range(4):
            a = i * 90
            ring(p, 266, 2.5, blue, a - 12, 24)
            ring(p, 267, 3, ice, a - 3, 6)
            ring(p, 239, 2, alpha(blue, 180), a + 15, 60)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(ice)
            p.drawPolygon(QPolygonF([polar(257, a), polar(263, a - 0.9), polar(263, a + 0.9)]))
            for j in range(4):
                ring(p, 272, 2, alpha(ice, 140), a + 40 + j * 2.7, 1.6)
        disc(p, 220, "#020409")
        metal = QLinearGradient(-130, -213, 100, 202)
        for pos, c in [
            (0, "#8694ae"),
            (0.14, "#273447"),
            (0.32, "#0a101e"),
            (0.6, "#424e65"),
            (0.77, "#080e1a"),
            (0.94, "#34425a"),
            (1, "#8191ad"),
        ]:
            metal.setColorAt(pos, QColor(c))
        disc(p, 218, metal)
        disc(p, 214, "#030916")
        ticks(p, 160, 205, 4, mix(blue, ice, 0.4), 1, 8)
        p.end()

        self.rotor, p = layer()
        disc(
            p,
            204,
            radial(
                204,
                [
                    (0, "#030711"),
                    (0.64, dark),
                    (0.71, blue),
                    (0.81, ice),
                    (0.88, blue),
                    (0.94, dark),
                    (1, "#02050a"),
                ],
            ),
        )
        ring(p, 199, 2, "#51617b")
        ring(p, 194, 3, "#01040b")
        ring(p, 186, 2, ice)
        light = radial(
            185, [(0, dark), (0.76, blue), (0.8, ice), (0.88, white), (0.96, ice), (1, blue)]
        )
        for i in range(12):
            a = i * 30
            band(p, 144, 183, a + 4, 22, light, ice, 1)
            for j in range(1, 6):
                ring(p, 145 + j * 6, 0.6, alpha(blue, 85), a + 5, 20)
            band(p, 188, 201, a + 5, 20, metal, QColor("#4a5b73"), 1)
            ring(p, 194, 2, "#010613", a + 7, 16)
            ring(p, 194, 1.5, ice, a + 10, 10)
            band(p, 127, 206, a - 5, 10, QColor("#02050c"), QColor("#5e7797"), -1)
            band(p, 130, 204, a - 4, 8, metal, QColor("#324869"), -0.8)
            band(p, 136, 199, a - 3, 6, QColor("#070d18"), QColor("#132443"), -0.2)
            band(p, 153, 197, a - 1.5, 3, metal)
            ring(p, 146, 4, blue, a - 2, 4)
            ring(p, 146, 1.5, white, a - 1.6, 3.2)
            for r in (160, 189):
                p.setPen(QPen(QColor("#718096"), 0.7))
                p.setBrush(QColor("#00040a"))
                p.drawEllipse(polar(r, a), 3, 3)
        disc(p, 139, "#030711")
        ring(p, 136, 2, "#7993b8")
        ring(p, 131, 2, blue)
        for i in range(36):
            band(p, 117, 128, i * 10 + 1, 8, metal, QColor("#455676"))
            ring(p, 123, 2, ice if i % 3 else blue, i * 10 + 2, 6)
        p.end()

        self.core, p = layer()
        disc(
            p,
            116,
            radial(
                116,
                [
                    (0, white),
                    (0.4, white),
                    (0.51, ice),
                    (0.61, blue),
                    (0.69, dark),
                    (0.76, blue),
                    (0.85, dark),
                    (1, "#040917"),
                ],
            ),
        )
        for r, w, c in [
            (115, 2, "#040815"),
            (110, 1, ice),
            (105, 3, "#020712"),
            (94, 2, blue),
            (80, 4, "#010614"),
            (76, 1.3, ice),
            (63, 2, ice),
            (59, 3, blue),
            (53, 1, white),
        ]:
            ring(p, r, w, c)
        ticks(p, 120, 96, 4, ice, 1.4)
        for i in range(12):
            a = i * 30
            band(p, 82, 92, a + 2, 26, ice if i % 3 else white, blue, 2)
            ring(p, 68, 4, white, a + 4, 22)
            ring(p, 114, 3, blue, a + 5, 20)
        p.end()
        self.glow, p = layer()
        disc(
            p,
            235,
            radial(
                235,
                [
                    (0, alpha(ice, 60)),
                    (0.2, alpha(white, 100)),
                    (0.32, alpha(blue, 95)),
                    (0.46, alpha(blue, 20)),
                    (0.55, alpha(blue, 5)),
                    (0.7, alpha(blue, 125)),
                    (0.79, alpha(blue, 83)),
                    (0.9, alpha(blue, 22)),
                    (1, alpha(blue, 0)),
                ],
            ),
        )
        p.end()

    def paint(self, p, x, y, diameter, t, accent, glow):
        if diameter < 4:
            return
        side = max(720, min(1600, int(diameter * (p.device().devicePixelRatioF() or 1.0) * 1.5)))
        if self.key != (side, accent):
            self.accent = accent
            self.build(side)
            self.key = (side, accent)
        p.save()
        try:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            p.translate(x, y)
            for pix, angle in ((self.back, 0), (self.rotor, t * 2.5),
                               (self.core, -t * 7.5), (self.glow, 0)):
                p.save()
                try:
                    p.rotate(angle)
                    if pix is self.glow:
                        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Screen)
                        p.setOpacity(max(0.0, min(1.0, glow * (.67 + .24 * math.sin(t * math.pi / 2)))))
                    p.drawPixmap(rect(diameter / 2), pix, QRectF(pix.rect()))
                finally:
                    p.restore()
        finally:
            p.restore()
