"""Act rewards. A peak is never a finishing rank. Legacy profiles cannot prove historical wins."""
import re
from PySide6.QtCore import QTimer, QRectF
from PySide6.QtGui import QPainter
from . import widgets as W
from . import sc2common as S
from .playercard import best_of_act, ActTriangle, CardPreview, rank_name, strength
from .reward_art import RewardArt, paint_frame

THEMES = ("Genesis", "Eclipse", "Overdrive", "Ascension")
SLOTS = dict(badge="pin", card="card", banner="banner", border="frame", emblem="pin",
             frame="frame", gm="frame", trophy="pin", champion="pin", worldcup="pin", crown="title")
NAMES = dict(badge="Act rank triangle", card="Player card", banner="Profile banner", border="Animated border",
             emblem="Diamond emblem", frame="Masters frame", gm="Grandmaster frame", trophy="Top 10 trophy",
             crown="Episode title", champion="Champion crest", worldcup="World Cup collection")
KEY = re.compile(r"[0-9]{4}-(?:0[1-9]|1[0-2])")
def record(state, profile, key):
    g = profile.get("progress") or {}
    season = state.get("season") or {}
    current = season.get("key") == key
    row = (g.get("ranked_rewards") or {}).get(key) or {}
    act = (g.get("acts") or {}).get(key) or {}
    champ = (g.get("champ") or {}).get(key) or {}
    no = S.act_no_of(state, key, row or act or champ)
    races = profile.get("races") or []
    wins = row.get("wins")
    synced = current and profile.get("reward_period") == key and profile.get("is_player")
    if not g.get("rewards_enabled") and synced and races:
        wins = sum(int(r.get("s_wins") or 0) for r in races)
    placed = bool(row.get("placed")) if g.get("rewards_enabled") else bool(
        act.get("league") or (synced and any(r.get("ranked") for r in races)))
    final = (row.get("final") or {}) if S.completed_act(state, key) else {}
    league, rank = final.get("league"), final.get("rank")
    won = champ.get("won") or {}
    wins_known = wins is not None
    goals = {
        "badge": (placed, "Finish placements on any race"),
        **{k: ((wins or 0) >= goal, f"{goal} ranked wins" if wins_known else "Act wins unavailable")
           for k, goal in (("card", 10), ("banner", 25), ("border", 50))},
        "emblem": (league in ("diamond", "masters", "grandmaster"), "Finish Diamond or higher"),
        "frame": (league in ("masters", "grandmaster"), "Finish Masters or higher"),
        "gm": (league == "grandmaster", "Finish in Grandmaster"),
        "trophy": (bool(rank and 1 <= rank <= 10), "Finish in the top 10"),
        "crown": (rank == 1, "Finish first on the ladder"),
        "champion": (any(v > 0 for v in won.values()), "Win a tournament"),
        "worldcup": (won.get("kwc", 0) > 0, "Win the Kuro World Cup"),
    }
    return dict(key=key, no=no, current=current, goals=goals, wins=wins, league=league, rank=rank,
                peak=act, won=won, placed=placed, best=best_of_act(profile, key, current, act, final),
                active_league=profile.get("league") if profile.get("ranked") else "unranked")

def collection(state, p, win=None):
    g = p.get("progress") or {}
    dates = {(state.get("season") or {}).get("key")}
    for name in ("ranked_rewards", "acts", "champ"):
        dates.update(g.get(name) or {})
    rows = {k: record(state, p, k) for k in sorted((k for k in dates if k and KEY.fullmatch(k)), reverse=True)}
    # An authenticated best-race GM observation may disappear on the next refresh.
    # Cache the displayed peak only. It must never grant a finish, title or reward.
    if win is not None and p.get("is_player") and p.get("name"):
        saved = win.prefs.get("sc2_observed_peak", {}).get(p["name"], {})
        for key, row in rows.items():
            if not row["goals"]["badge"][0]:
                continue
            best = row["best"]
            seen = saved.get(key) or {}
            if seen.get("league") == "grandmaster" and strength(seen) > strength(best):
                row["best"] = seen
            elif (row["current"] and p.get("reward_period")==key and best.get("act_verified")
                  and best.get("league")=="grandmaster" and strength(best) > strength(seen)):
                saved = win.prefs.setdefault("sc2_observed_peak", {}).setdefault(p["name"], {})
                saved[key] = {k:best.get(k) for k in ("league", "tier", "race", "mmr")}
                win.save_prefs()
    return rows

def equipped(win, p, acts):
    g = p.get("progress") or {}
    slots = g.get("reward_slots") or {}
    if not g.get("rewards_enabled") and p.get("is_player"):
        slots = (win.prefs.get("local_rank_rewards") or {}).get(p.get("name"), {})
    result = {}
    for slot, token in slots.items():
        kind, _, key = str(token).partition(":")
        row = acts.get(key)
        if row and row["no"] is not None and SLOTS.get(kind) == slot and row["goals"].get(kind, (False,))[0]:
            result[slot] = (kind, row)
    return result

def caption(kind, row):
    if kind == "trophy" and row["rank"] and row["rank"] <= 10:
        return f"Rank #{row['rank']} trophy"
    if kind == "crown":
        return f"Episode {row['no'] // 3 + 1} Sovereign"
    if kind == "champion" and row["won"]:
        return " · ".join(W.TROPHY_KIND.get(k, W.cap(k)) for k, v in row["won"].items() if v > 0) + " champion"
    return row.get("names", {}).get(kind, NAMES[kind])

def art(kind, row, active=True):
    if kind == "badge":
        return ActTriangle(row, preview=True)
    if kind == "card":
        return CardPreview(row)
    return RewardArt(kind, row["no"], league=row["league"] or row["peak"].get("league"),
                     rank=row["rank"], animated=active)

class ProfileFace(W.Face):
    def __init__(self, person, size, equipped_frame):
        self.frame = equipped_frame
        self.phase = 0.
        super().__init__(person, size)
        self.pulse = QTimer(self)
        self.pulse.timeout.connect(self.tick)
    def tick(self):
        self.phase = (self.phase + 0.018) % 1
        self.update()
    def showEvent(self, event):
        super().showEvent(event)
        if self.frame and self.frame[0] in ("gm", "border"):
            self.pulse.start(50)
    def hideEvent(self, event):
        self.pulse.stop()
        super().hideEvent(event)
    def paintEvent(self, event):
        super().paintEvent(event)
        if self.frame:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            kind, row = self.frame
            paint_frame(painter, QRectF(self.rect()), kind, row["no"], self.phase)
            painter.end()

def show_profile(page, p, slots):
    if slots.get("banner"):
        page.add(art(*slots["banner"]))
    if slots.get("pin") and slots["pin"][0] != "badge":
        kind, row = slots["pin"]
        card = W.Panel(kind="tile")
        card.add(art(kind, row))
        card.add(W.label(f"{S.act_tag(row['no'])}   ·   {caption(kind, row)}", bold=True))
        page.add(card)
