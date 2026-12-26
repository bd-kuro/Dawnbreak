"""Owner's custom MOBA. All actions stay in the native app."""
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QFileDialog, QMessageBox

from ...moba import KINDS, Library, web_url
from .. import widgets as W
from ..api import ApiError
from ..shell import Page
from . import page


def checked(action, *args):
    try:
        return action(*args)
    except ValueError as exc:
        raise ApiError(str(exc)) from exc
    except OSError as exc:
        raise ApiError("Check the selected files and their permissions, then try again.") from exc


def library(win):
    if not getattr(win, "data_dir", None) or not (win.state or {}).get("dev"):
        return None
    if not hasattr(win, "_custom_games"):
        win._custom_games = Library(win.data_dir)
    return win._custom_games


def settings_panel(win):
    games = library(win)
    if not games:
        return None
    panel = W.Panel("Custom MOBA")
    hint = f"{games.link.name} is linked on this PC." if games.link else "Connect a build, engine project or web game when it's ready."
    action = W.Button("Manage game" if games.link else "Attach game", lambda: win.go("moba"))
    action.setObjectName("mobaSettings")
    panel.add(W.hbox((W.label(hint, muted=True), 1), action))
    return panel


_FILTERS = {"windows": "Windows game (*.exe)", "godot": "Godot project (project.godot)",
            "unreal": "Unreal project (*.uproject)"}
_HINTS = {"windows": "Select your packaged game executable.",
          "godot": "Select project.godot and the Godot executable for this project.",
          "unreal": "Select the .uproject file and its UnrealEditor.exe.",
          "web": "Use an HTTPS page or a local development server. The game opens in your browser."}


@page("moba")
class GamePage(Page):
    def load(self):
        self.closing()
        self.timers.clear()
        self.clear()
        self.games = library(self.win)
        if not self.games:
            self.add(W.label("Custom games are available in the owner's app."))
            self.finish()
        elif not self.games.link:
            self.edit()
        else:
            self.home()

    def edit(self):
        self.clear()
        current = self.games.link
        self.add(W.h1("Change build" if current else "Attach your MOBA"))
        self.add(W.label("Only on this PC. Attaching a game leaves StarCraft II and the shared ladder unchanged.", muted=True))
        box = self.add(W.Panel(kind="violet", cut=True, spacing=12))
        self.name = W.line_edit("Game name", current.name if current else "", max_len=40)
        self.format = W.combo(list(KINDS.items()), current.kind if current else "windows")
        box.add(W.hbox((W.field("Display name", self.name), 1), W.field("Launch format", self.format)))
        self.hint = box.add(W.label("", muted=True))
        self.path = W.line_edit("", current.target if current else "")
        self.browse = W.Button("Browse", lambda: self.choose(False))
        box.add(W.hbox((self.path, 1), self.browse))
        self.editor = W.line_edit("Engine executable", current.editor if current else "")
        self.pick_editor = W.Button("Browse", lambda: self.choose(True))
        box.add(W.hbox((self.editor, 1), self.pick_editor))
        for field, title in ((self.name, "Display name"), (self.format, "Launch format"),
                             (self.path, "Game path or web address"), (self.editor, "Engine executable")):
            field.setAccessibleName(title)
        self.format.currentIndexChanged.connect(lambda *_: self.change_format(True))
        self.change_format(False)
        self.error = box.add(W.label("", color="loss"))
        self.error.setVisible(self.games.invalid)
        if self.games.invalid:
            self.error.setText("The saved connection could not be read. Select your game again.")
        self.save_button = W.Button("Save changes" if current else "Attach game", self.save, kind="red")
        self.save_button.setObjectName("mobaSave")
        box.add(W.hbox(self.save_button, W.Button("Cancel", self.load if current else lambda: self.go("settings")), None))
        self.add(W.label("Choose a build you trust. The game starts only when you press Play.", small=True, muted=True))
        self.finish()

    def change_format(self, reset):
        kind = self.format.currentData()
        if reset:
            self.path.clear()
            self.editor.clear()
            self.error.hide()
        self.path.setPlaceholderText("https:// or http://localhost" if kind == "web" else "Game file")
        self.hint.setText(_HINTS[kind])
        self.browse.setVisible(kind != "web")
        self.editor.setVisible(kind in ("godot", "unreal"))
        self.pick_editor.setVisible(kind in ("godot", "unreal"))

    def choose(self, engine):
        field = self.editor if engine else self.path
        kind = self.format.currentData()
        path, _ = QFileDialog.getOpenFileName(self, "Choose engine" if engine else "Choose game",
                                             "", "Engine (*.exe)" if engine else _FILTERS[kind])
        if path:
            field.setText(path)
            if not engine and not self.name.text().strip():
                p = Path(path)
                self.name.setText(p.parent.name if kind == "godot" else p.stem)

    def save(self):
        if library(self.win) is not self.games or not self.save_button.isEnabled():
            return
        args = self.name.text(), self.format.currentData(), self.path.text(), self.editor.text()
        self.save_button.setEnabled(False)
        self.error.hide()

        def failed(message):
            self.save_button.setEnabled(True)
            self.error.setText(message)
            self.error.show()

        def ready(link):
            if self.win.page is not self or library(self.win) is not self.games:
                return
            if args != (self.name.text(), self.format.currentData(), self.path.text(), self.editor.text()):
                failed("Details changed. Save the new selection.")
                return
            try:
                self.games.save(link)
            except (ValueError, OSError) as exc:
                failed(str(exc))
                return
            self.win.rail.shut.discard("My games")
            self.win.rail.scroll.verticalScrollBar().setValue(0)
            self.win.rail.draw()
            self.load()
            self.toast("Game linked on this PC.")

        self.api._run(lambda: checked(self.games.prepare, *args), ready, failed, self.save_button)

    def home(self):
        link = self.games.link
        self.add(W.label("MY GAMES    /    PRIVATE", small=True, color="violet2", bold=True))
        title = W.h1(link.name)
        title.setToolTip(link.name)
        title.setMinimumWidth(0)
        self.add(title)
        block = self.add(W.Panel(KINDS[link.kind], kind="violet", cut=True))
        for path in (link.target, link.editor):
            if path:
                field = W.line_edit("", path)
                field.setReadOnly(True)
                field.setToolTip(path)
                field.setCursorPosition(0 if link.kind == "web" else len(path))
                block.add(field)
        running = self.games.running
        play = W.Button("Running" if running else "Open game" if link.kind == "web" else "Play", self.launch, kind="red")
        play.setObjectName("mobaPlay")
        buttons = (play, W.Button("Change build", self.edit), W.Button("Detach", self.detach, kind="ghost"))
        block.add(W.hbox(*buttons, None, margins=(0, 8, 0, 0)))
        for button in buttons:
            button.setEnabled(not running)
        if running:
            self.every(1200, lambda: None if self.games.running else self.load())
        elif self.games.process and self.games.process.returncode:
            block.add(W.label(f"The game closed with exit code {self.games.process.returncode}. Check the selected build.", color="loss"))
        if link.kind == "web":
            self.add(W.label("Your browser handles this game. The ladder sends no account or match information.", muted=True))
        else:
            panel = self.add(W.Panel("Local results"))
            panel.add(W.label("Optional match reports from your game. These results never change SC2 ratings.", muted=True))
            self.api._run(self.games.recent, lambda rows: self.history(panel, rows), self.toast, panel)
            self.add(W.hbox(W.Button("Refresh", self.load), W.link_button("How to report results", self.guide), None))
        self.finish()

    def history(self, panel, rows):
        if not rows:
            panel.add(W.label("No results reported yet.", small=True, muted=True))
        for ts, outcome, hero, kda in rows:
            panel.add(W.hbox(W.label(datetime.fromtimestamp(ts).strftime("%b %d, %H:%M"), muted=True),
                             W.label(outcome.title(), bold=True, color="mute" if outcome == "draw" else outcome),
                             (W.label(hero), 1), W.label("K / D / A   " + kda if kda else "", small=True)))

    def guide(self):
        QMessageBox.information(self, "Local results",
            "On launch, read the JSON file named by the KURO_MOBA_SESSION environment variable. "
            "When the match ends, write one JSON object to its result_file. Copy session_id from the session.\n\n"
            '{"version": 1, "session_id": "...", "outcome": "win", "hero": "Iris", "kills": 5, "deaths": 2, "assists": 8}\n\n'
            "Use win, loss or draw. Hero and K/D/A are optional.")

    def launch(self):
        games, win = self.games, self.win
        if library(win) is not games or games.running or not games.link:
            return
        if win.flow or (self.state.get("current") or {}).get("phase") not in (None, "review"):
            self.toast("Finish your current StarCraft II match first.")
            return
        link = games.link
        if link.kind == "web":
            if not QDesktopServices.openUrl(QUrl(web_url(link.target), QUrl.StrictMode)):
                self.toast("Could not open the game in your browser.")
            return

        def finished(process=None, message=None):
            games.starting, games.process = False, process
            if message:
                win.toast(message)
            if isinstance(win.page, GamePage):
                win.page.load()

        games.starting = True
        self.load()
        self.api._run(lambda: checked(games.start, link), finished, lambda msg: finished(message=msg), win)

    def detach(self):
        if library(self.win) is not self.games:
            return
        answer = QMessageBox.question(self, "Detach game?", "Remove the sidebar link? Your game, saves and results will stay on disk.",
                                      QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer == QMessageBox.Yes:
            try:
                self.games.save(None)
            except (ValueError, OSError) as exc:
                self.toast(str(exc))
                return
            self.win.rail.draw()
            self.go("settings")
