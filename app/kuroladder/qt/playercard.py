"""Ranked profile art. Only the header follows the active queue. The triangle follows the equipped Act."""
import math
import random
from PySide6.QtCore import QPointF, QRectF, Qt, QSize
from PySide6.QtGui import QColor, QLinearGradient, QRadialGradient, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QSizePolicy
from .theme import LEAGUE, MEDAL, font
RANK_COLORS = {**LEAGUE, **MEDAL}
from . import widgets as W
from . import sc2common as S

LEAGUES = ("bronze", "silver", "gold", "platinum", "diamond", "masters", "grandmaster")

def strength(r):
    league = r.get("league")
    if league not in LEAGUES:
        return (-1, 0, 0)
    tier = r.get("tier")
    return (LEAGUES.index(league), 4 - tier if tier in (1, 2, 3) else 0, r.get("mmr") or 0)

def best_of_act(profile, key, current, stored, final):
    # A verified finishing league is also a lower bound on the highest league.
    rows = [stored, final]
    if current and profile.get("reward_period") == key and profile.get("is_player"):
        rows.extend(r for r in profile.get("races") or [] if r.get("ranked") and r.get("act_verified"))
    best = max(rows, key=strength)
    return dict(best) if best.get("league") in LEAGUES else {}

def rank_name(best):
    league = best.get("league")
    if league in MEDAL:
        return best.get("label") or league.capitalize()
    if league not in LEAGUES:
        return "Rank unavailable"
    tier = best.get("tier")
    return W.LNAME[league] + (f" {tier}" if tier in (1, 2, 3) and league != "grandmaster" else "")

def color(c, alpha=255):
    v = QColor(c)
    v.setAlpha(alpha)
    return v

def polygon(p, fill, points, outline=None, weight=1):
    p.setPen(QPen(outline, weight) if outline else Qt.NoPen)
    p.setBrush(fill)
    p.drawPolygon(QPolygonF([QPointF(x,y) for x,y in points]))

def landscape(p, rect, league, no):
    """Faceted ridgelines, a lunar halo, and the current race's league color."""
    p.save()
    w, h = rect.width(), rect.height()
    p.translate(rect.topLeft())
    accent = QColor(RANK_COLORS.get(league, LEAGUE["unranked"]))
    dusk = QColor(("#ff3459","#9650ff","#43bbff","#f9bc56")[(no // 3) % 4])
    light = accent.lighter(148)
    cx, cy = .705*w, .42*h
    radius = min(h*.285, w*.099)
    sky = QLinearGradient(0,0,w,h*.45)
    for pos, tone in ((0,"#0b0913"),(.38,"#12101f"),(.69,accent.darker(325)),(1,"#100c1a")):
        sky.setColorAt(pos, QColor(tone))
    p.fillRect(QRectF(0,0,w,h), sky)
    halo = QRadialGradient(cx,cy,radius*2.6)
    for pos, a in ((0,186),(.5,88),(1,0)):
        halo.setColorAt(pos,color(accent,a))
    p.fillRect(QRectF(0,0,w,h), halo)
    rng = random.Random(733 + no)
    for _ in range(92):
        x, y = rng.uniform(w*.22,w), rng.uniform(0,h*.72)
        p.setPen(QPen(color(light, rng.randrange(55,202)), rng.uniform(.5,2)))
        p.drawPoint(QPointF(x,y))
    p.setBrush(Qt.NoBrush)
    for scale, a in ((1.11,146),(1.27,67),(1.72,44)):
        p.setPen(QPen(color(light,a),.8))
        p.drawEllipse(QPointF(cx,cy),radius*scale,radius*scale)
    disc=QLinearGradient(cx,cy-radius,cx,cy+radius)
    disc.setColorAt(0,color('#fff6fb',238))
    disc.setColorAt(.54,color(light,223))
    disc.setColorAt(1,color(accent,112))
    p.setBrush(disc)
    p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(cx,cy),radius,radius)
    for i in range(3):
        y = cy + radius * (.02+i*.16)
        p.setPen(QPen(color(accent,154),1+i*.55))
        p.drawLine(QPointF(cx-radius*1.13,y),QPointF(cx+radius*1.28,y))
    for i in range(7):
        x,y=rng.uniform(.34,.97)*w,rng.uniform(.03,.39)*h
        p.setPen(QPen(color(light,116),.8))
        p.drawLine(QPointF(x,y),QPointF(x-.067*w,y+.083*h))
    for layer in range(3):
        y = (.49 + .185*layer)*h
        for j in range(11):
            x = w*(.22+j*.084)
            dx = w*rng.uniform(.08,.19)
            top = y + h*rng.uniform(-.19,.16)
            base = h*1.1
            shadow = ("#23223d","#131226","#0c0a14")[layer]
            polygon(p,color(shadow,242),[(x-dx,base),(x,top),(x+dx,base)])
            polygon(p,color(accent,108-layer*31),[(x-dx,base),(x,top),(x-dx*.37,base)])
            polygon(p,color(light,104-layer*39),[(x-dx*.33,top+(base-top)*.33),(x,top),
                                               (x-dx*.07,top+(base-top)*.23)])
            polygon(p,color(dusk,56-layer*17),[(x,top),(x+dx*.48,base),(x+dx,base)])
    fog=QLinearGradient(0,0,w,0)
    for pos,a in ((0,196),(.26,227),(.48,198),(.61,60),(.7,0),(.8,140),(1,244)):
        fog.setColorAt(pos,color("#07060f",a))
    p.fillRect(QRectF(0,0,w,h),fog)
    for i in range(3):
        x=w-8-5*i
        polygon(p,color(accent,180-i*35),[(x-7,15),(x-2,6),(x,6),(x-5,15)])
    p.restore()

class PlayerCard(QWidget):
    def __init__(self, card, league):
        super().__init__()
        self.card = card
        self.league = league
        self.setObjectName("player_card")
        self.body = QHBoxLayout(self)
        self.body.setContentsMargins(21,18,20,18)
        self.body.setSpacing(16)
        if card:
            self.setToolTip(f"{S.act_tag(card[1]['no'])} player card  ·  Color follows your current rank")
    def paintEvent(self, event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w,h=self.width()-1,self.height()-1
        path=QPainterPath()
        path.moveTo(.5,12)
        for x,y in [(12,.5),(w,.5),(w,h-12),(w-12,h),(.5,h)]:
            path.lineTo(x,y)
        path.closeSubpath()
        p.setClipPath(path)
        if self.card:
            landscape(p,QRectF(self.rect()),self.league,self.card[1]["no"])
        else:
            p.fillPath(path,QColor("#110f19"))
        accent=RANK_COLORS.get(self.league,"#9587a4")
        p.setClipping(False)
        p.setPen(QPen(color(accent,151 if self.card else 46),1.2))
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)
        if self.card:
            p.fillRect(QRectF(1,23,3,h-46),color(accent))
        p.end()

def triangle(p, cx, top, width, row):
    """Each lit facet counts one win. The tint represents a single Act peak."""
    dx = width/5
    dy = dx*math.sqrt(3)/2
    tone = color(RANK_COLORS.get(row["best"].get("league"),"#9a91ac"))
    points = [(cx, top-7),(cx-width*.5-6,top+5*dy+4),(cx+width*.5+6,top+5*dy+4)]
    polygon(p, color("#0a0814",235), points, color(tone.lighter(128)),1.3)
    for r in range(5):
        for k in range(2*r+1):
            x = cx + (k-r)*dx/2
            y = top + r*dy
            up = k%2==0
            lit = r*r+k < (row["wins"] or 0)
            apex = y+1 if up else y+dy-1
            base = y+dy-.6 if up else y+.6
            fill=QLinearGradient(x-dx*.28,apex,x+dx*.38,base)
            if lit:
                fill.setColorAt(0, tone.lighter(186 if up else 122))
                fill.setColorAt(1, tone.darker(114 if up else 203))
            else:
                fill.setColorAt(0,color(tone,64))
                fill.setColorAt(1,color(tone,21))
            polygon(p,fill,[(x,apex),(x-dx*.5+1.1,base),(x+dx*.5-1.1,base)],color(tone,117),.65)
    for sign in (-1,1):
        x = cx+sign*(width*.5+10)
        polygon(p, tone, [(x,top+5*dy+3),(x+sign*5,top+5*dy+3),(x-sign*9,top+5*dy-21)])

class ActTriangle(QWidget):
    def __init__(self, row, preview=False):
        super().__init__()
        self.preview=preview
        self.setObjectName("act_triangle")
        self.setFixedHeight(96 if preview else 166)
        if not preview:
            self.setFixedWidth(161)
        self.setSizePolicy(QSizePolicy.Expanding if preview else QSizePolicy.Fixed,QSizePolicy.Fixed)
        self.set_row(row)

    def set_row(self, row):
        self.row = row
        best=row["best"]
        wins=row["wins"]
        detail=("Current rank: " if row.get("race_view") else "") + rank_name(best)
        if best.get("race"):
            detail+="  ·  "+W.cap(best["race"])
        if best.get("mmr"):
            detail+=f"  ·  {round(best['mmr'])} MMR"
        self.setToolTip(f"{S.act_tag(row['no'])}   {detail}\n"+
                        (f"{wins} ranked wins. One facet per win, up to 25." if wins is not None else "Act win count unavailable."))
        self.setAccessibleName(self.toolTip().replace("\n","  "))
        self.update()
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        row=self.row
        tone=RANK_COLORS.get(row["best"].get("league"),"#bab1c7")
        w, h=self.width(),self.height()
        if self.preview:
            p.fillRect(self.rect(),color("#100d1a"))
            triangle(p,w/2,13,79,row)
        else:
            p.setPen(color("#d5cbe1"))
            p.setFont(font(11,700))
            caption = "CURRENT" if row.get("race_view") else "ACT PEAK"
            p.drawText(QRectF(0,0,w,17),Qt.AlignCenter,S.act_tag(row["no"])+"   /   "+caption)
            triangle(p,w/2,29,91,row)
            p.setPen(color(tone).lighter(128))
            p.setFont(font(14,700))
            p.drawText(QRectF(0,116,w,22),Qt.AlignCenter,rank_name(row["best"]))
            p.setFont(font(12,600))
            p.setPen(color("#d5cbe1"))
            bits = [W.cap(row["best"].get("race"))] if row["best"].get("race") else []
            if row["wins"] is not None:
                bits.append(f"{row['wins']} " + ("win" if row["wins"] == 1 else "wins"))
            p.drawText(QRectF(0,139,w,19),Qt.AlignCenter,"   ·   ".join(bits))
        p.end()

def race_triangle(win, p, row):
    """A local display choice. Never change the queue, Act peak or reward evidence."""
    badge = ActTriangle(row)
    key, name = row.get("key"), p.get("name")
    if not (p.get("is_player") and name and row.get("current") and key and key == p.get("reward_period")):
        return badge
    views = {"best": row}
    for entry in p.get("races") or []:
        race = entry.get("race")
        if (race in ("terran", "zerg", "protoss", "random") and entry.get("ranked")
                and entry.get("act_verified") and entry.get("league") in LEAGUES):
            views[race] = dict(row, best=dict(entry), wins=entry.get("s_wins"), race_view=True)
    if len(views) == 1:
        return badge
    pref = "sc2_triangle_race"
    selected = win.prefs.get(pref, {}).get(name, {}).get(key, "best")
    if selected not in views:
        selected = "best"
    badge.set_row(views[selected])

    def change(choice):
        if choice in views:
            badge.set_row(views[choice])
            win.prefs.setdefault(pref, {}).setdefault(name, {})[key] = choice
            win.save_prefs()

    options = [(race, "Act peak" if race == "best" else W.cap(race)) for race in views]
    selector = W.combo(options, selected, change, width=161)
    selector.setObjectName("triangle_race")
    selector.setAccessibleName("Triangle race")
    selector.setToolTip("Show the Act peak across all races or the current rank and Act wins for one race.")
    box = QWidget()
    layout = QVBoxLayout(box)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(3)
    layout.addWidget(badge)
    layout.addWidget(selector)
    return box

class CardPreview(QWidget):
    def __init__(self,row):
        super().__init__()
        self.row=row
        self.setFixedHeight(96)
        self.setToolTip("The card background changes with your current rank.")
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        landscape(p,QRectF(self.rect()),self.row["active_league"],self.row["no"])
        p.setFont(font(16,700))
        p.setPen(color("#f7f2ff"))
        p.drawText(QRectF(15,15,self.width()-30,24),Qt.AlignLeft,S.act_tag(self.row["no"]))
        p.setFont(font(12,700))
        p.drawText(QRectF(15,46,self.width()-30,24),Qt.AlignLeft,W.LNAME.get(self.row["active_league"], (self.row["active_league"] or "Unranked").capitalize()))
        p.end()
