"""Read only the reviewed, bundled practice packet. No player state or telemetry."""
import hashlib
import json
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices

from . import widgets as W

_PACKET = Path(__file__).with_name("Kuro-Coaching-v1.json")
_SHA256 = "b414a52b6ca10c5ff1f0b765a31734866457f36309e0e80d7498e8219a2d470f"
_RACES = {"terran": "sc2-terran-cycle", "protoss": "sc2-protoss-response", "zerg": "sc2-zerg-inject"}


def packet():
    try:
        with _PACKET.open("rb") as stream:
            # Allow Git's Windows checkout line endings, but no content edits.
            raw = stream.read(16384).replace(b"\r\n", b"\n")
    except OSError:
        return None
    if hashlib.sha256(raw).hexdigest() != _SHA256:
        return None
    return json.loads(raw)


def practice(*, race=None, role=None):
    data = packet()
    if data is None:
        return W.label("Practice drills unavailable. You can still use the lessons below.", muted=True)
    cards = {d["id"]: d for d in data["drills"]}
    ids = [_RACES[race], "sc2-scout"] if race in _RACES else ["sc2-scout"]
    if race == "terran":
        ids.append("sc2-terran-overlap")
    panel = W.Panel("Replay practice", kind="violet")
    panel.add(W.label("Choose one goal. Review three replays, then run three reps. Track results manually in your own notes."))
    for key in ids:
        card = cards[key]
        tile = W.Panel(card["role"], kind="tile")
        tile.setObjectName(key)
        for label, field in (("Look for", "trigger"), ("One rep", "rep"), ("Measure", "metric"), ("Guardrail", "guardrail")):
            tile.add(W.label(label + "  ·  " + card[field], selectable=True))
        tile.add(W.label(card["source"], muted=True))
        tile.add(W.Button("Watch on YouTube", lambda url=card["url"]: QDesktopServices.openUrl(QUrl(url)),
                          kind="ghost", tip=card["url"]))
        panel.add(tile)
    notes = W.Panel(kind="tile")
    for i, line in enumerate(data["workflow"], 1):
        notes.add(W.label(f"{i}. {line}", selectable=True))
    notes.add(W.label(data["measurement"], muted=True))
    notes.add(W.label(data["scope"], muted=True))
    notes.hide()
    toggle = W.Button("How to score three reps", kind="ghost")
    toggle.setCheckable(True)
    toggle.toggled.connect(notes.setVisible)
    panel.add(toggle)
    panel.add(notes)
    panel.add(W.label("Source checks  ·  " + data["sources_checked"], small=True, muted=True))
    return panel
