"""The SC2 collection reads earned results. Equipping a cosmetic never edits a rating."""
from PySide6.QtWidgets import QGridLayout, QProgressBar
from ..shell import Page
from .. import widgets as W, rewards as R, sc2common as S
from . import page


@page("rewards")
class RewardsPage(Page):

    def load(self):
        self.busy()
        self.fetch("profile", {"id": 0, "page": 0}, ok=self.loaded)

    def loaded(self, profile):
        self.profile = profile or {}
        self.acts = R.collection(self.state, self.profile, self.win)
        self.draw(getattr(self, "key", None))

    def draw(self, key=None):
        self.clear()
        profile = self.profile
        g = profile.get("progress")
        self.add(W.hbox((W.h1("Ranked rewards"), 1), W.Button("My profile", lambda: self.go("profile/0"), "ghost")))
        if not g or not self.acts:
            self.add(W.empty("Connect to your shared SC2 ladder account to see ranked rewards."))
            return
        key = key if key in self.acts else next(iter(self.acts))
        self.key = key
        row = self.acts[key]
        no = row["no"]
        if no is None:
            self.add(W.empty("This Act has no recorded Episode number."))
            return
        theme = R.THEMES[(no // 3) % len(R.THEMES)]
        self.slots = R.equipped(self.win, profile, self.acts)
        hero = W.Panel(kind="red" if no // 3 % 4 == 0 else "violet", cut=True, pad=(20,16,20,16))
        picker = W.combo([(k, S.act_tag(v["no"]) + "   /   " + k) for k, v in self.acts.items()
                          if v["no"] is not None], key, self.draw, width=175)
        picker.setObjectName("reward_act")
        hero.add(W.hbox((W.label(f"{theme}   /   Episode {no // 3 + 1}   ·   Act {no % 3 + 1}",
                                 display=True, size=19), 1), picker))
        n = row["wins"]
        if n is not None:
            pending = next((v for v in (10, 25, 50) if v > n), None)
            status = (f"{pending - n} to the next reward" if pending else "All win rewards earned") if row["current"] else "Act complete"
            hero.add(W.hbox(W.label(f"{n} ranked wins", bold=True), None, W.label(status, muted=True)))
            bar = QProgressBar()
            bar.setRange(0, 50)
            bar.setValue(min(n, 50))
            bar.setTextVisible(False)
            bar.setFixedHeight(6)
            bar.setStyleSheet("QProgressBar{background:#362639;border:none} QProgressBar::chunk{background:#eb345d}")
            hero.add(bar)
        elif row["current"]:
            hero.add(W.label("Waiting for this Act’s win count. Refresh after the ladder syncs.", muted=True))
        else:
            hero.add(W.label("No archived win count for this Act.", muted=True))
        peak = row["peak"]
        info = "Ranked wins count across all four race queues."
        if row["rank"]:
            info = f"Final standing   #{row['rank']}   ·   {W.LNAME.get(row['league'], '')}"
        elif not row["current"]:
            info = "Final standing unavailable. Peak rank is shown separately."
        elif self.state.get("season", {}).get("days_left") is not None:
            info += "   ·   " + str(self.state["season"]["days_left"]) + " days left"
        hero.add(W.label(info, small=True, muted=True))
        if peak:
            title = S.title_text(self.state, {}, g, "act:" + key)
            if title:
                wearing = g.get("title") == "act:" + key
                hero.add(W.hbox(W.emblem(peak.get("league"), peak.get("tier"), 34),
                    (W.label("Act title   ·   " + title, bold=True), 1),
                    W.Button("Remove title" if wearing else "Wear title",
                             lambda: self.save("title", "" if wearing else "act:" + key), kind="ghost")))
        self.add(hero)
        if not g.get("rewards_enabled"):
            self.add(W.label("Cosmetics equipped here are visible on this device. Titles sync with the ladder.",
                             small=True, color="violet2"))
        if not hasattr(self, "section"):
            self.section = 0
        groups = (("Act rewards", ("badge","card","banner","border")),
                  ("Final standings", ("emblem","frame","gm","trophy","crown")),
                  ("Tournaments", ("champion","worldcup")))
        def select(i):
            self.section = i
            self.draw(key)
        self.add(W.hbox(*[W.Button(label, lambda j=i: select(j),
                                    "red" if i == self.section else "ghost")
                          for i, (label, _) in enumerate(groups)], None, spacing=6))
        if self.section == 1:
            self.add(W.label("Awards use your best finishing race when the Act closes. A temporary peak doesn’t qualify.",
                             muted=True, small=True))
        grid = QGridLayout()
        grid.setSpacing(12)
        for i, kind in enumerate(groups[self.section][1]):
            grid.addWidget(self.tile(kind, row), i // 2, i % 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        self.add(grid)
        self.lay.addStretch(1)

    def tile(self, kind, row):
        unlocked, condition = row["goals"][kind]
        if kind == "badge" and unlocked:
            condition = R.rank_name(row["best"]) + "   ·   Act peak"
        elif kind == "card" and unlocked:
            condition = "Profile background in your current rank colors"
        token = kind + ":" + self.key
        slot = R.SLOTS[kind]
        worn = self.slots.get(slot) == (kind, row)
        if slot == "title":
            worn = self.profile["progress"].get("title") == token
        box = W.Panel(kind="violet" if worn else "tile", pad=(13,12,13,13), spacing=7)
        box.setObjectName("prize_" + kind)
        box.add(R.art(kind, row, unlocked))
        box.add(W.label(R.caption(kind, row), bold=True, size=16))
        box.add(W.label(condition, muted=True, small=True))
        if unlocked:
            btn = W.Button("Unequip" if worn else "Equip",
                           lambda: self.save(slot, ("" if slot == "title" else "clear:" + slot) if worn else token),
                           kind="ghost" if worn else "")
            btn.setObjectName("equip_" + kind)
            box.add(W.hbox(W.badge("Equipped" if worn else "Earned", "violet2" if worn else "win"), None, btn))
        else:
            status = "At Act close" if self.section == 1 and row["current"] else "Locked"
            if not row["current"] and ((self.section == 1 and not row["rank"]) or
                                       (kind in ("card","border","banner") and row["wins"] is None)):
                status = "No record"
            box.add(W.hbox(W.badge(status), None))
        return box

    def save(self, slot, token):
        if not self.profile.get("is_player") or getattr(self, "saving", False):
            return
        if slot != "title" and not self.profile["progress"].get("rewards_enabled"):
            mine = self.win.prefs.setdefault("local_rank_rewards", {}).setdefault(self.profile["name"], {})
            if token.startswith("clear:"):
                mine.pop(slot, None)
            else:
                mine[slot] = token
            self.win.save_prefs()
            self.draw(self.key)
            return
        self.saving = True
        def saved(result):
            self.saving = False
            self.load()
        def failed(message):
            self.saving = False
            self.toast(message)
        if slot == "title":
            self.post("title", {"id": token}, ok=saved, fail=failed)
        else:
            self.post("rank_reward", {"what": token}, ok=saved, fail=failed)
