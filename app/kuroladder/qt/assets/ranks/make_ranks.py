"""Generate KuroLadder rank emblems (SVG sources). Pure geometry, mirrored for symmetry."""
import math, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
CX = 256.0

# palette per league: (dark, base, light, bright/highlight, core gem light, core gem dark)
PAL = {
    "unranked":    ("#2a2633", "#4a4458", "#6c637b", "#9a90ab", "#8d84a0", "#3a3446"),
    "bronze":      ("#4a2a17", "#8a5230", "#c07f52", "#f0c39c", "#e8a877", "#6e3f22"),
    "silver":      ("#4d5563", "#8b95a4", "#b3bdca", "#f4f7fb", "#e6ecf3", "#6f7a8a"),
    "gold":        ("#6b4a10", "#b98a26", "#e6b84a", "#fff1b8", "#ffe08a", "#8a6214"),
    "platinum":    ("#1f5a58", "#3f9e99", "#68d5cd", "#d8fffb", "#a8f3ec", "#2a7572"),
    "diamond":     ("#1d3d78", "#3f74cf", "#6ea8ff", "#dbe9ff", "#a9cbff", "#284f9a"),
    "masters":     ("#4a2278", "#8a4fd0", "#c98bff", "#f0e0ff", "#dcb6ff", "#65339e"),
    "grandmaster": ("#5c0a1e", "#b31236", "#ff4264", "#ffd1da", "#ff8aa0", "#8a0f2a"),
}
LEVEL = {"unranked": 0, "bronze": 1, "silver": 2, "gold": 3, "platinum": 4, "diamond": 5, "masters": 6, "grandmaster": 7}
ORDER = ["bronze", "silver", "gold", "platinum", "diamond", "masters"]


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def pts(p):
    return " ".join(f"{f(x)},{f(y)}" for x, y in p)


def mirror(p):
    return [(2 * CX - x, y) for x, y in p]


def poly(p, fill, extra=""):
    return f'<polygon points="{pts(p)}" fill="{fill}"{extra}/>'


def sym(half, fill, extra=""):
    """half: points from top centre going down the left side to bottom centre. Mirrors to the right."""
    full = list(half) + list(reversed(mirror(half)))[1:-1] if len(half) > 2 else list(half)
    # simpler: build full outline explicitly
    left = list(half)
    right = mirror(list(reversed(half)))
    full = left + right[1:-1] if right[0] == left[-1] else left + right
    return poly(full, fill, extra)


def shield_half(top, bot, hw, shoulder, waist=0.62):
    """Left half of a heraldic shield: top centre, top-left corner, shoulder, lower side, bottom point."""
    h = bot - top
    return [(CX, top), (CX - hw, top + shoulder), (CX - hw, top + h * waist), (CX - hw * 0.55, bot - h * 0.10), (CX, bot)]


def inset(half, d, top_d=None):
    top_d = d if top_d is None else top_d
    out = []
    n = len(half)
    for i, (x, y) in enumerate(half):
        if i == 0:
            out.append((x, y + top_d * 1.2))
        elif i == n - 1:
            out.append((x, y - top_d * 1.6))
        else:
            out.append((x + d, y + (top_d - d) * 0.3))
    return out


def shard(cx, top, bot, w, light, dark, edge=None):
    """Faceted diamond shard (the KuroLadder mark)."""
    mid = top + (bot - top) * 0.60
    L = [(cx, top), (cx - w, mid), (cx, bot)]
    R = [(cx, top), (cx + w, mid), (cx, bot)]
    s = poly(L, light) + poly(R, dark)
    if edge:
        s += f'<polygon points="{pts([(cx, top), (cx - w, mid), (cx, bot), (cx + w, mid)])}" fill="none" stroke="{edge}" stroke-width="2.2" stroke-linejoin="round"/>'
    return s


def defs(lg):
    d, b, l, hi, gl, gd = PAL[lg]
    return f'''<defs>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{hi}"/><stop offset=".28" stop-color="{l}"/><stop offset=".5" stop-color="{b}"/><stop offset=".72" stop-color="{l}"/><stop offset="1" stop-color="{d}"/></linearGradient>
<linearGradient id="rimv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hi}"/><stop offset=".45" stop-color="{l}"/><stop offset="1" stop-color="{d}"/></linearGradient>
<linearGradient id="field" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1624"/><stop offset="1" stop-color="#08060c"/></linearGradient>
<linearGradient id="fieldtint" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{b}" stop-opacity=".38"/><stop offset=".6" stop-color="{d}" stop-opacity=".18"/><stop offset="1" stop-color="{d}" stop-opacity=".05"/></linearGradient>
<linearGradient id="wing" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hi}"/><stop offset=".5" stop-color="{l}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<linearGradient id="wingback" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{l}"/><stop offset="1" stop-color="{d}"/></linearGradient>
<radialGradient id="gem" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".25" stop-color="{gl}"/><stop offset=".7" stop-color="{l}"/><stop offset="1" stop-color="{gd}"/></radialGradient>
<radialGradient id="aura" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{l}" stop-opacity=".55"/><stop offset=".55" stop-color="{b}" stop-opacity=".22"/><stop offset="1" stop-color="{b}" stop-opacity="0"/></radialGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".22"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
</defs>'''


def pair(left_pts, fill, extra=""):
    return poly(left_pts, fill, extra) + poly(mirror(left_pts), fill, extra)


def wings(lg, style):
    """Layered blade wings behind the shield, living outside the shield edge."""
    K = ' stroke="#0a0810" stroke-width="6" stroke-linejoin="round"'
    s = ""
    if style == "blades":
        s += pair([(124, 150), (22, 84), (70, 168), (124, 206)], "url(#wingback)", K)
        s += pair([(124, 196), (30, 166), (74, 226), (124, 262)], "url(#wing)", K)
        s += pair([(124, 240), (58, 244), (90, 292), (126, 312)], "url(#wing)", K)
        s += pair([(40, 104), (76, 162), (68, 168), (32, 110)], PAL[lg][3], ' opacity=".7"')
    elif style == "wings":
        s += pair([(130, 140), (8, 44), (62, 128), (128, 176)], "url(#wingback)", K)
        s += pair([(128, 172), (6, 118), (64, 182), (128, 218)], "url(#wingback)", K)
        s += pair([(126, 214), (14, 196), (70, 244), (128, 270)], "url(#wingback)", K)
        s += pair([(126, 262), (44, 272), (84, 312), (130, 326)], "url(#wingback)", K)
        s += pair([(124, 150), (30, 76), (72, 140), (124, 182)], "url(#wing)", K)
        s += pair([(124, 190), (28, 150), (74, 200), (124, 230)], "url(#wing)", K)
        s += pair([(124, 232), (36, 222), (80, 258), (126, 278)], "url(#wing)", K)
        s += pair([(24, 62), (70, 128), (62, 134), (16, 70)], PAL[lg][3], ' opacity=".7"')
    return s


def crown(lg, apex=False):
    d, b, l, hi, gl, gd = PAL[lg]
    if apex:
        c = [(256, 18), (296, 86), (340, 36), (346, 118), (166, 118), (172, 36), (216, 86)]
        base = [(160, 112), (352, 112), (346, 142), (166, 142)]
    else:
        c = [(256, 40), (290, 96), (328, 56), (332, 122), (180, 122), (184, 56), (222, 96)]
        base = [(174, 116), (338, 116), (334, 144), (178, 144)]
    s = poly(c, "url(#rimv)", ' stroke="#0a0810" stroke-width="6" stroke-linejoin="round"')
    s += poly(base, "url(#rim)", ' stroke="#0a0810" stroke-width="5" stroke-linejoin="round"')
    # crown gems
    gy = 130 if not apex else 127
    s += f'<circle cx="256" cy="{gy}" r="9" fill="url(#gem)" stroke="#0a0810" stroke-width="3"/>'
    s += f'<circle cx="214" cy="{gy}" r="6" fill="{hi}"/><circle cx="298" cy="{gy}" r="6" fill="{hi}"/>'
    if apex:
        for (gx, gy2) in [(256, 26), (340, 42), (172, 42)]:
            s += f'<circle cx="{gx}" cy="{gy2}" r="8" fill="{hi}" stroke="#0a0810" stroke-width="3"/>'
    return s


def emblem(lg, tier=None):
    d, b, l, hi, gl, gd = PAL[lg]
    lv = LEVEL[lg]
    gm = lg == "grandmaster"
    masters = lg == "masters"
    body = [defs(lg)]
    # aura for top tiers
    if lv >= 5:
        r = {5: 236, 6: 246, 7: 256}[lv]
        body.append(f'<circle cx="256" cy="262" r="{r}" fill="url(#aura)"/>')
    # wings
    if lv in (4, 5):
        body.append(wings(lg, "blades"))
    elif lv >= 6:
        body.append(wings(lg, "wings"))
    # crown
    if masters:
        body.append(crown(lg))
    if gm:
        body.append(crown(lg, apex=True))

    top = 118 if lv >= 6 else 70
    bot = 470 if lv < 6 else 470
    hw = 150 if lv < 4 else (126 if lv < 6 else 118)
    outer = shield_half(top, bot, hw + 8, 46)
    # drop shadow plate
    body.append(sym([(x, y + 8) for x, y in outer], "#000000", ' opacity=".45"'))
    # outer dark keyline
    body.append(sym(outer, "#0a0810"))
    # metallic rim
    rim = shield_half(top + 5, bot - 5, hw + 2, 43)
    body.append(sym(rim, "url(#rim)"))
    # bevel: bright top edge of rim
    body.append(sym([(CX, top + 5), (CX - hw - 2, top + 48), (CX - hw + 4, top + 52), (CX, top + 14)], hi, ' opacity=".75"'))
    # inner dark groove
    groove = shield_half(top + 17, bot - 18, hw - 12, 36)
    body.append(sym(groove, "#0a0810"))
    # thin inner metallic line for mid+ tiers
    if lv >= 3:
        line = shield_half(top + 21, bot - 22, hw - 16, 34)
        body.append(sym(line, l, ' opacity=".85"'))
        fld = shield_half(top + 25, bot - 27, hw - 20, 32)
    else:
        fld = shield_half(top + 23, bot - 24, hw - 18, 33)
    body.append(sym(fld, "url(#field)"))
    if lv >= 1:
        body.append(sym(fld, "url(#fieldtint)"))
    # gloss on upper field
    gloss = [fld[0], fld[1], (fld[2][0], fld[1][1] + (fld[2][1] - fld[1][1]) * .9), (CX, fld[1][1] + (fld[2][1] - fld[1][1]) * .55)]
    body.append(sym(gloss, "url(#gloss)"))

    # inner sigil: shards show the division (tier 3 -> 1 shard, tier 2 -> 2, tier 1 -> 3), GM -> 5
    cy_top = top + 70
    cy_bot = bot - 92
    if lg == "unranked":
        body.append(shard(CX, cy_top + 20, cy_bot - 20, 34, "#5a5268", "#3a3446", "#6c637b"))
        body.append(f'<path d="{ "M" + f(CX - hw + 30) + " " + f(top + 40) }" />')
    elif gm:
        body.append(shard(CX, top + 66, bot - 120, 30, gl, l, hi))
        body.append(shard(CX - 50, top + 104, bot - 140, 22, gl, b, hi))
        body.append(shard(CX + 50, top + 104, bot - 140, 22, gl, b, hi))
        body.append(shard(CX - 92, top + 142, bot - 168, 15, l, b, None))
        body.append(shard(CX + 92, top + 142, bot - 168, 15, l, b, None))
    else:
        n = {3: 1, 2: 2, 1: 3}.get(tier or 3, 1)
        edge = hi if lv >= 2 else None
        if n == 1:
            body.append(shard(CX, cy_top, cy_bot, 50, gl, b, edge))
        elif n == 2:
            body.append(shard(CX - 40, cy_top + 14, cy_bot - 8, 36, gl, b, edge))
            body.append(shard(CX + 40, cy_top + 14, cy_bot - 8, 36, gl, b, edge))
        else:
            body.append(shard(CX, cy_top - 8, cy_bot, 40, gl, b, edge))
            body.append(shard(CX - 66, cy_top + 34, cy_bot - 22, 28, gl, b, edge))
            body.append(shard(CX + 66, cy_top + 34, cy_bot - 22, 28, gl, b, edge))

    # core gem at the bottom point (mid+ tiers), crystal for top
    if lv >= 4:
        gy = bot - 50
        rr = 20 if lv < 6 else 24
        body.append(f'<polygon points="{pts([(CX, gy - rr * 1.25), (CX + rr, gy), (CX, gy + rr * 1.25), (CX - rr, gy)])}" fill="#0a0810"/>')
        body.append(f'<polygon points="{pts([(CX, gy - rr), (CX + rr * .8, gy), (CX, gy + rr), (CX - rr * .8, gy)])}" fill="url(#gem)"/>')
        body.append(poly([(CX, gy - rr), (CX - rr * .8, gy), (CX, gy)], "#ffffff", ' opacity=".45"'))
    elif lv >= 1:
        # rivets on the rim shoulders for lower tiers: forged look
        for (rx, ry) in [(CX - hw + 2, top + 50), (CX + hw - 2, top + 50)]:
            body.append(f'<circle cx="{f(rx)}" cy="{f(ry)}" r="7" fill="{d}" stroke="{hi}" stroke-width="2.5"/>')

    # GM: small star/fin above? crown already. Add side spikes on rim
    if gm:
        sp = [(CX - hw - 2, top + 40), (CX - hw - 40, top - 6), (CX - hw + 8, top + 16)]
        body.append(pair(sp, "url(#wing)", ' stroke="#0a0810" stroke-width="5" stroke-linejoin="round"'))

    return ('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'
            + "".join(body) + "</svg>")


def names():
    out = [("unranked", None)]
    for lg in ORDER:
        for t in (3, 2, 1):
            out.append((lg, t))
    out.append(("grandmaster", None))
    return out


def fname(lg, t):
    return lg if t is None else f"{lg}_{t}"


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for lg, t in names():
        with open(os.path.join(OUT, fname(lg, t) + ".svg"), "w") as fh:
            fh.write(emblem(lg, t))
    print("wrote", len(names()))
