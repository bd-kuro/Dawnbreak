"""Seasonal profile art. All shapes are painted in logical pixels. No remote assets."""
from math import cos, pi, sin

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF, QRadialGradient
from PySide6.QtWidgets import QSizePolicy, QWidget

from .theme import LEAGUE, MEDAL, font


# Highlight, body and shadow, indexed by the episode of the earned item.
_PALETTES = (
    ("Genesis", "#ffb9c1", "#ff365a", "#8c0925"),
    ("Eclipse", "#e1c9ff", "#a16aff", "#532398"),
    ("Overdrive", "#bcefff", "#22abff", "#1240ae"),
    ("Ascension", "#fff2b4", "#ffc247", "#a45212"),
)
_WHITE = "#fff6f7"
_INK = "#0d0914"


def _palette(no):
    return _PALETTES[(no // 3) % len(_PALETTES)]


def _tint(color, alpha):
    c = QColor(color)
    c.setAlpha(int(alpha))
    return c


def _ramp(a, b, c, span=30):
    g = QLinearGradient(-span * .25, -span, span * .25, span)
    for at, tone in ((0, a), (.52, b), (1, c)):
        g.setColorAt(at, QColor(tone))
    return g


def _poly(p, fill, *xy, edge=None, weight=.8):
    p.setPen(QPen(QColor(edge), weight) if edge else Qt.NoPen)
    p.setBrush(QBrush(fill if not isinstance(fill, str) else QColor(fill)) if fill else Qt.NoBrush)
    p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in xy]))


def _gem(p, x, y, w, h, hi, mid, low):
    _poly(p, hi, (x-w, y), (x, y-h), (x+w, y), (x, y+h))
    _poly(p, mid, (x-w, y), (x+w, y), (x, y+h))
    _poly(p, low, (x, y), (x+w, y), (x, y+h))
    _poly(p, _WHITE, (x-w, y), (x, y-h), (x, y))


def _shine(p, x, y, size, color):
    p.save()
    p.translate(x, y)
    p.scale(size, size)
    _poly(p, color, (0, -1), (.14, -.14), (1.6, 0), (.14, .14),
          (0, 1), (-.14, .14), (-1.6, 0), (-.14, -.14))
    p.restore()


def _label(p, text, x, y, width, height, size, color):
    face = font(size, 900, display=True)
    p.setFont(face)
    while size > 6 and p.fontMetrics().horizontalAdvance(text) > width-2:
        size -= 1
        face.setPixelSize(size)
        p.setFont(face)
    p.setPen(QColor(color))
    p.drawText(QRectF(x-width/2, y-height/2, width, height), Qt.AlignCenter, text)


def _wings(p, hi, mid, low):
    for side in (-1, 1):
        p.save()
        p.scale(side, 1)
        for i in range(3):
            y = -9 + i*7
            _poly(p, (hi, mid, low)[i], (12, y), (42-i*6, y-9), (34-i*6, y+1), (12, y+5))
        p.restore()


def paint_frame(painter, rect, kind, no, phase=0.0):
    """Decorate a portrait after painting it. phase is a fraction of one cycle."""
    p = painter
    r = QRectF(rect)
    if r.isEmpty() or kind not in ("frame", "border", "gm"):
        return
    _, hi, mid, low = _palette(no)
    p.save()
    try:
        p.setRenderHint(QPainter.Antialiasing)
        p.setClipRect(r, Qt.IntersectClip)
        p.translate(r.center())
        p.scale(r.width()/100, r.height()/100)
        p.setBrush(Qt.NoBrush)
        for inset, c, width in ((1.8, _INK, 3.6), (2.8, mid, 1.7), (5.4, low, 1)):
            p.setPen(QPen(QColor(c), width))
            p.drawRect(QRectF(-50+inset, -50+inset, 100-2*inset, 100-2*inset))
        for i in range(4):
            _poly(p, _ramp(hi, mid, low, 58), (-50, -50), (-20, -50), (-32, -44),
                  (-40, -40), (-44, -30), (-50, -22))
            _poly(p, hi, (-50, -50), (-28, -50), (-43, -46))
            _poly(p, low, (-48, -48), (-42, -41), (-48, -31))
            if kind == "frame":
                _gem(p, 0, -46, 10, 4, hi, mid, low)
            else:
                _poly(p, low, (-30, -46), (0, -42), (30, -46), (0, -49))
                _gem(p, 0, -45, 8, 5, hi, mid, low)
                _shine(p, 30 * sin(2*pi*phase+i*pi/2), -47, 3.6, _WHITE)
                if kind == "gm":
                    for x in (-15, 15):
                        _gem(p, x, -46, 5, 3, _WHITE, hi, mid)
            p.rotate(90)
    finally:
        p.restore()


def _award(p, kind, no, league, rank, phase):
    name, hi, mid, low = _palette(no)
    metal = _ramp(_WHITE, hi, low)
    glass = _ramp(hi, mid, low)
    accent = LEAGUE.get(league, MEDAL.get(league, hi))
    if kind == "badge":
        _poly(p, low, (-22, 4), (22, 4), (19, 34), (0, 25), (-19, 34))
        _poly(p, metal, (0, -36), (28, -22), (23, 11), (0, 28), (-23, 11), (-28, -22))
        _poly(p, _INK, (0, -31), (23, -19), (19, 9), (0, 23), (-19, 9), (-23, -19))
        for x in (-11, 11):
            _gem(p, x, -5, 4, 10, hi, mid, low)
        _gem(p, 0, -5, 9, 22, hi, accent, low)
    elif kind == "card":
        for angle, tone in ((-17, low), (0, mid), (12, hi)):
            p.save()
            p.rotate(angle)
            _poly(p, _INK, (-20, -32), (13, -32), (20, -25), (20, 32), (-20, 32), edge=tone, weight=1.5)
            p.restore()
        p.rotate(12)
        _poly(p, glass, (-18, -30), (11, -30), (-18, 4))
        _poly(p, low, (-18, 30), (18, -12), (18, 30))
        _gem(p, 0, -6, 10, 17, hi, mid, low)
        _label(p, f"E{no//3+1} A{no%3+1}", 0, 19, 38, 16, 8, _WHITE)
    elif kind == "banner":
        width = max(37, min(112, p.viewport().width()/2-9))
        for side in (-1, 1):
            p.save()
            p.scale(side, 1)
            _poly(p, glass, (0, -12), (width, -22), (width-11, -2), (width, 14), (0, 15))
            _poly(p, low, (width-16, 9), (width, 14), (width-19, 20))
            p.restore()
        _poly(p, _INK, (-width+6, -16), (width-4, -16), (width-11, 17),
              (-width+2, 17), edge=hi)
        _label(p, name.upper(), -1, -1, 2*width-21, 30, min(18, int((2*width-16)/7.8)), _WHITE)
        for j in range(no%3+1):
            _gem(p, (j-no%3/2)*9, 18, 3.5, 6, hi, mid, low)
    elif kind in ("frame", "border"):
        # Preview only. The live portrait is rendered separately by Face.
        if kind == "border":
            _wings(p, hi, mid, low)
        p.setBrush(QBrush(_ramp(_INK, low, _INK)))
        p.setPen(Qt.NoPen)
        p.drawRect(QRectF(-32, -32, 64, 64))
        p.setBrush(QColor("#22182f"))
        p.drawEllipse(QRectF(-9, -17, 18, 20))
        p.drawEllipse(QRectF(-21, 6, 42, 25))
        paint_frame(p, QRectF(-34, -34, 68, 68), kind, no, phase)
    elif kind == "emblem":
        for i in range(6):
            _poly(p, glass, (0, -36), (10, -21), (6, -8), (-4, -17))
            _poly(p, hi, (0, -36), (2, -22), (-4, -17))
            p.rotate(60)
        _gem(p, 0, 0, 8, 11, hi, accent, low)
    elif kind == "gm":
        _wings(p, hi, mid, low)
        _poly(p, metal, (0, -34), (23, -9), (16, 15), (0, 32), (-16, 15), (-23, -9))
        _poly(p, _INK, (0, -28), (19, -7), (13, 13), (0, 26), (-13, 13), (-19, -7))
        _label(p, "GM", 0, -4, 34, 19, 13, hi)
        value = str(rank or "").lstrip("#")
        if value.isdigit() and len(value) <= 3:
            _label(p, "#"+value, 0, 9, 29, 14, 9, _WHITE)
        else:
            _gem(p, 0, 10, 5, 7, hi, mid, low)
        t = 2*pi*phase
        _shine(p, 20*cos(t), 31*sin(t), 5+1.7*sin(t), _WHITE)
    elif kind == "crown":
        _poly(p, glass, (-34, -18), (-15, -4), (0, -30), (15, -4),
              (34, -18), (22, 16), (-22, 16), edge=hi)
        _poly(p, metal, (-22, 19), (22, 19), (20, 25), (-20, 25))
        for side in (-1, 1):
            _poly(p, low, (32*side, -15), (15*side, 0), (19*side, 15))
            _gem(p, 31*side, -20, 4, 6, hi, mid, low)
        _gem(p, 0, 1, 10, 14, hi, low, _INK)
        _shine(p, 0, -30, 6, _WHITE)
    elif kind in ("trophy", "worldcup", "champion"):
        if kind == "champion":
            _wings(p, hi, mid, low)
            for x, y in ((-13, -29), (0, -35), (13, -29)):
                _shine(p, x, y, 4, _WHITE)
        if kind == "worldcup":
            p.setBrush(QBrush(_ramp(hi, mid, low, 21)))
            p.setPen(QPen(QColor(hi), 1.5))
            p.drawEllipse(QPointF(0, -16), 19, 19)
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(low), 1.2))
            p.drawEllipse(QPointF(0, -16), 9, 19)
            p.drawEllipse(QPointF(0, -16), 19, 7)
            p.rotate(-22)
            p.setPen(QPen(QColor(_WHITE), 1.4))
            p.drawArc(QRectF(-24, -22, 59, 15), 155*16, 211*16)
            p.rotate(22)
            for side in (-1, 1):
                _poly(p, metal, (24*side, -12), (17*side, 8), (-5*side, 25), (0, 10))
            _shine(p, -10, -29, 6, _WHITE)
        else:
            for side in (-1, 1):
                _poly(p, None, (14*side, -15), (28*side, -15), (23*side, -1),
                      (11*side, 4), edge=hi, weight=3)
            _poly(p, metal, (-19, -21), (19, -21), (14, 1), (5, 11), (4, 23),
                  (-4, 23), (-5, 11), (-14, 1))
            _poly(p, glass, (-14, -18), (14, -18), (10, 0), (0, 10), (-10, 0))
            _poly(p, low, (0, 10), (0, -18), (14, -18), (10, 0))
            _gem(p, 0, -6, 6, 10, _WHITE, hi, mid)
        _poly(p, metal, (-6, 21), (6, 21), (17, 27), (17, 32), (-17, 32), (-17, 27))
        _poly(p, hi, (-18, 31), (18, 31), (18, 34), (-18, 34))


class RewardArt(QWidget):
    """A reusable 96px reward illustration. The caller supplies eligibility and captions."""

    def __init__(self, kind, no, league=None, rank=None, parent=None, animated=True):
        super().__init__(parent)
        self.kind, self.no = kind, max(0, int(no))
        self.league, self.rank = str(league or "").lower(), rank
        self.setMinimumWidth(88)
        self.setFixedHeight(96)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setAccessibleName(f"{_palette(self.no)[0]} {kind}, Episode {self.no//3+1}, Act {self.no%3+1}")
        self.phase = 0.0
        self._timer = None
        if animated and kind in ("border", "gm"):
            self._timer = QTimer(self)
            self._timer.setInterval(50)
            self._timer.timeout.connect(self._tick)

    def sizeHint(self):
        return QSize(190, 96)

    def showEvent(self, event):
        super().showEvent(event)
        if self._timer is not None:
            self._timer.start()

    def hideEvent(self, event):
        if self._timer is not None:
            self._timer.stop()
        super().hideEvent(event)

    def _tick(self):
        self.phase = (self.phase + .01) % 1.0
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            w = self.width() / 2
            p.translate(w, self.height()/2)
            _, hi, mid, low = _palette(self.no)
            clip = QPainterPath()
            clip.addRoundedRect(QRectF(-w+.5, -47.5, w*2-1, 95), 9, 9)
            p.setClipPath(clip)
            glow = QRadialGradient(0, 2, max(75, w*.87))
            glow.setColorAt(0, _tint(low, 225))
            glow.setColorAt(.6, QColor("#1b1328"))
            glow.setColorAt(1, QColor("#0b0911"))
            p.fillPath(clip, QColor(_INK))
            p.fillPath(clip, glow)
            for side in (-1, 1):
                p.save()
                p.scale(side, side)
                _poly(p, _tint(mid, 27), (w, -48), (w*.51, 21), (w*.71, -48))
                _poly(p, _tint(hi, 14), (w*.81, -48), (w*.51, 21), (w*.12, 48))
                _poly(p, _tint(mid, 45), (w, -48), (w*.51, 21), (w, -15))
                _poly(p, _tint(low, 70), (w, -15), (w*.51, 21), (w, 48))
                _poly(p, _tint(hi, 94), (w*.51, 21), (w-2, -48), (w, -48))
                for i in range(3):
                    x = w-13-i*4
                    _poly(p, _tint(hi, 175-40*i), (x, 32), (x+2, 32), (x, 38), (x-2, 38))
                p.restore()
            p.setPen(QPen(_tint(mid, 100), 1))
            p.setBrush(Qt.NoBrush)
            p.drawPath(clip)
            _award(p, self.kind, self.no, self.league, self.rank, self.phase)
        finally:
            p.end()
