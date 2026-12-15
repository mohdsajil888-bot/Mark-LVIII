"""Original procedural reactor for the Community HUD, drawn with QPainter."""
from math import cos, sin, tau
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPen, QPolygonF, QRadialGradient


def _alpha(color, value):
    shade = QColor(color)
    shade.setAlpha(value)
    return shade


def _oval(radius):
    return QRectF(-radius, -radius, radius * 2, radius * 2)


def _part(radius, angle):
    return QPointF(radius * cos(angle), radius * sin(angle))


def _disc(p, r, stops):
    g = QRadialGradient(QPointF(-0.11*r, -0.18*r), r*1.18)
    for where, color in stops:
        g.setColorAt(where, QColor(color))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(g)
    p.drawEllipse(_oval(r))


def _ring(p, radius, color, width):
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(color, width))
    p.drawEllipse(_oval(radius))


def paint_community_reactor(p: QPainter, x: float, y: float, radius: float, phase: float,
                            accent: QColor, muted: bool = False):
    """A metallic, ten-segment core with steady light and slow mechanical motion."""
    if radius < 2:
        return
    p.save()
    try:
        p.translate(x, y)
        p.scale(radius, radius)
        blue = QColor("#6aa8c7") if muted else QColor(accent)
        ice = QColor("#e0f8ff")
        pulse = (1.0 + sin(phase * 31.0 * tau / 36.0)) * 0.5
        halo = QRadialGradient(QPointF(0, 0), 1.23)
        for where, opacity in ((0, 0), (0.72, 18), (0.86, 57), (0.94, 26), (1, 0)):
            halo.setColorAt(where, _alpha(blue, int(opacity * (0.82 + 0.44 * pulse))))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(halo)
        p.drawEllipse(_oval(1.23))
        _disc(p, .94, ((0,"#29414f"),(.55,"#14202a"),(.77,"#080d13"),(.92,"#394b57"),(1,"#020509")))
        _ring(p,.922,QColor("#6d8491"),.012)
        _ring(p,.889,QColor("#0a111a"),.023)
        _ring(p,.864,_alpha(blue,110),.011)
        _disc(p,.843,((0,"#102632"),(.58,"#0b1a25"),(.80,"#172f40"),(.91,"#04111d"),(1,"#03070b")))

        # A stationary, lightly engraved outer frame makes the moving assembly readable.
        for i in range(60):
            a = tau*i/60
            p.setPen(QPen(_alpha(ice, 120 if i%5==0 else 48), .008 if i%5==0 else .004))
            p.drawLine(_part(.904,a), _part(.875 if i%5==0 else .894,a))

        p.save()
        try:
            p.rotate(phase * 31.0)
            for i in range(10):
                angle = tau*i/10
                # Chamfered radial face, with an offset dark side for visual depth.
                face = QPolygonF([_part(.50,angle-.19),_part(.78,angle-.132),
                                  _part(.81,angle-.077),_part(.81,angle+.086),
                                  _part(.77,angle+.137),_part(.50,angle+.19)])
                p.setPen(QPen(_alpha(blue,118),.009))
                p.setBrush(QColor("#01080f"))
                p.drawPolygon(face.translated(.013,.017))
                light = QLinearGradient(_part(.47,angle-.2),_part(.84,angle+.10))
                for loc, color in ((0,"#132936"),(.32,"#355a6e"),(.48,"#6f98aa"),(.55,"#103346"),(.91,"#112636"),(1,"#030b12")):
                    light.setColorAt(loc,QColor(color))
                p.setBrush(light)
                p.drawPolygon(face)
                p.setPen(QPen(_alpha(blue,88),.024))
                p.drawLine(_part(.55,angle-.088),_part(.775,angle-.066))
                p.setPen(QPen(_alpha(ice,230),.006))
                p.drawLine(_part(.56,angle-.088),_part(.766,angle-.066))
                p.setPen(QPen(_alpha(blue,190),.012))
                p.drawLine(_part(.79,angle-.05),_part(.79,angle+.052))
            for i in range(10):
                a = i*36
                p.setPen(QPen(_alpha(blue,130),.032))
                p.drawArc(_oval(.835),16*a,16*17)
                p.setPen(QPen(_alpha(ice,200),.006))
                p.drawArc(_oval(.833),16*(a+2),16*14)
        finally:
            p.restore()
        _disc(p,.505,((0,"#06212b"),(.65,"#163645"),(.85,"#1c4d63"),(.96,"#071420"),(1,"#02070b")))
        _ring(p,.491,QColor("#607984"),.012)
        _ring(p,.456,_alpha(blue,int(72 + 44 * pulse)),.055 + .012 * pulse)
        _ring(p,.452,blue,.024)
        _ring(p,.448,_alpha(ice,200),.008)
        _disc(p,.401,((0,"#73e1fd"),(.13,"#198ac1"),(.32,"#155575"),(.68,"#061c29"),(.91,"#092b40"),(1,"#040b11")))
        _ring(p,.375,_alpha(blue,110),.014)
        _ring(p,.318,_alpha(blue,160),.009)
        for i in range(24):
            a = tau*i/24
            p.setPen(QPen(_alpha(ice,105),.007))
            p.drawLine(_part(.348,a),_part(.365,a))
        _ring(p,.219,QColor("#173c4d"),.039)
        for width, opacity in ((.070,int(27 + 18 * pulse)),(.033,int(96 + 40 * pulse)),(.013,246)):
            _ring(p,.147,_alpha(blue,opacity),width)
        _disc(p,.114,((0,"#e7fbff"),(.22,"#6cd9ff"),(.58,"#1d80b4"),(.94,"#0d3e58"),(1,"#071722")))
        _ring(p,.089,_alpha(ice,155),.007)
    finally:
        p.restore()
