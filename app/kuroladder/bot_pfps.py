"""Custom profile picture (PFP) for the Lucifer Morningstar AI bot in KuroAIRanked.

Only the Lucifer Morningstar bot (id == 6666 or exact name "Lucifer Morningstar") gets a custom
PFP: Will's exact attached artwork, stored unmodified as qt/assets/bot_pfps/lucifer_morningstar.png
(and web/bot_pfps/lucifer_morningstar.png). Every other bot and every human returns None and keeps
KuroAIRanked's normal default avatar.
"""
import os

LUCIFER_ID = 6666
LUCIFER_NAME = "lucifer morningstar"
LUCIFER_SLUG = "lucifer_morningstar"

QT_BOT_PFP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qt", "assets", "bot_pfps")


def bot_pfp_slug(bot_id=None, name=None, human=False, is_player=False):
    """Return "lucifer_morningstar" for the Lucifer Morningstar bot only, else None."""
    if human or is_player:
        return None
    norm = str(name or "").strip().lower()
    bid = None
    if bot_id not in (None, ""):
        try:
            bid = int(bot_id)
        except (TypeError, ValueError):
            bid = None
    if bid is not None and bid <= 0:
        return None
    if bid is None and not norm:
        return None
    if bid == LUCIFER_ID or norm == LUCIFER_NAME:
        return LUCIFER_SLUG
    return None


def bot_avatar_url(bot_id=None, name=None, human=False, is_player=False):
    slug = bot_pfp_slug(bot_id=bot_id, name=name, human=human, is_player=is_player)
    return f"/bot_pfps/{slug}.png" if slug else None


def bot_pfp_file(bot_id=None, name=None, human=False, is_player=False, avatar_url=None):
    """Local PNG path for the Lucifer Morningstar bot's PFP, or None (default avatar)."""
    slug = bot_pfp_slug(bot_id=bot_id, name=name, human=human, is_player=is_player)
    if slug is None and avatar_url and isinstance(avatar_url, str) and avatar_url.startswith("/bot_pfps/"):
        # Only trust a /bot_pfps URL when the row itself is not marked human.
        fn = os.path.basename(avatar_url.split("?", 1)[0])
        if fn == LUCIFER_SLUG + ".png":
            slug = LUCIFER_SLUG
    if not slug:
        return None
    p = os.path.join(QT_BOT_PFP_DIR, slug + ".png")
    return p if os.path.isfile(p) else None
