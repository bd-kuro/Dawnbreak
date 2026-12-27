"""Dawnbreak display names and Windows identifiers.

On 27 Dec 2026 Will renamed Kuro's AI Ranked System to Dawnbreak.
Keep the existing identifiers for installs, updates, the desktop mutex and taskbar pins.
core.data_dir() still migrates saves from OLD_SLUG to SLUG.
"""

NAME = "Dawnbreak"
SHORT = "Dawnbreak"
LOGO = ("DAWNBREAK",)
APP_ID = "Kuro.AIRanked"                # Windows taskbar identity (AppUserModelID)
SLUG = "KuroAIRanked"                   # folder and file names (no spaces or apostrophes)
OLD_SLUG = "KuroLadder"                 # what the save folder and installs were called before
