"""Private, local game launcher. No ladder account, HTTP API or SC2 database access."""
import json
import os
import re
import subprocess
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urlsplit


KINDS = {"windows": "Windows build", "godot": "Godot project", "unreal": "Unreal project", "web": "Web game"}
SESSION_ENV = "KURO_MOBA_SESSION"
_LIMIT = 16384


def _read(path):
    if path.is_symlink() or not path.is_file():
        return None
    with path.open("rb") as f:
        data = f.read(_LIMIT + 1)
    if len(data) > _LIMIT:
        raise ValueError("The game file is too large.")
    return json.loads(data.decode("utf-8-sig"))


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    if len(data) > _LIMIT:
        raise ValueError("The connection details are too long.")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
        except OSError:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _title(text):
    if not isinstance(text, str) or not text.isprintable() or not 1 <= len(text.strip()) <= 40:
        raise ValueError("Use a game name between 1 and 40 characters.")
    return text.strip()


def web_url(address):
    if not isinstance(address, str) or len(address) > 2048 or any(
            c.isspace() or not c.isprintable() or c in "\\?#" for c in address):
        raise ValueError("Use a game address without spaces, query strings or fragments.")
    parts = urlsplit(address)
    local = parts.hostname in ("127.0.0.1", "localhost", "::1")
    if (not parts.hostname or parts.username is not None or parts.password is not None
            or "%" in parts.netloc or parts.port == 0
            or not (parts.scheme == "https" or (local and parts.scheme == "http"))):
        raise ValueError("Use an HTTPS address or a local development server, without login details.")
    return address


def _file(name, extension):
    if not name or not name.isprintable() or name.startswith(("//", "\\\\")):
        raise ValueError("Choose a file on this computer.")
    path = Path(name)
    if not path.is_absolute() or ":" in str(path)[2:] or path.suffix.lower() != extension:
        raise ValueError(f"Select a local {extension} file.")
    path = path.resolve()
    if str(path).startswith(("//", "\\\\")) or path.suffix.lower() != extension or not path.is_file():
        raise ValueError("That file is unavailable. Choose the current build.")
    if extension == ".exe":
        with path.open("rb") as f:
            if f.read(2) != b"MZ":
                raise ValueError("Choose a Windows executable.")
    return path


@dataclass(frozen=True)
class Connection:
    key: str
    name: str
    kind: str
    target: str
    editor: str = ""

    def __post_init__(self):
        if (not all(isinstance(v, str) for v in (self.key, self.name, self.kind, self.target, self.editor))
                or not re.fullmatch("[0-9a-f]{32}", self.key) or self.kind not in KINDS
                or not self.target or _title(self.name) != self.name):
            raise ValueError("Choose a game and its launch format.")
        if self.kind == "web":
            web_url(self.target)

    def command(self):
        """Build an argument list from a known adapter. Never interpret a command line."""
        if self.kind == "web":
            raise ValueError("Open this game in your browser.")
        target = _file(self.target, {"windows": ".exe", "godot": ".godot", "unreal": ".uproject"}[self.kind])
        if self.kind == "windows":
            return [str(target)]
        editor = _file(self.editor, ".exe")
        if self.kind == "godot":
            if target.name.lower() != "project.godot":
                raise ValueError("Select the project's project.godot file.")
            return [str(editor), "--path", str(target.parent)]
        return [str(editor), str(target), "-game"]


class Library:
    def __init__(self, data_dir):
        self.root = Path(data_dir) / "custom_moba"
        self.config = self.root / "connection.json"
        self.invalid = False
        self.link = None
        self.process = None
        self.starting = False
        try:
            saved = _read(self.config)
            if saved is not None:
                self.link = Connection(**saved)
        except (TypeError, ValueError, OSError, RecursionError):
            self.invalid = True

    @property
    def running(self):
        return self.starting or (self.process is not None and self.process.poll() is None)

    def prepare(self, name, kind, target, editor=""):
        key = self.link.key if self.link else uuid.uuid4().hex
        def clean(text):
            value = text.strip()
            return value[1:-1] if len(value) >= 2 and value[0] == value[-1] == '"' else value

        link = Connection(key, _title(name), kind, clean(target), clean(editor) if kind in ("godot", "unreal") else "")
        if kind != "web":
            link.command()
        return link

    def save(self, link):
        if self.running:
            raise ValueError("Close the game before changing the connection.")
        _write(self.config, asdict(link) if link else None)
        self.link, self.invalid = link, False

    def start(self, link):
        argv = link.command()
        sid = uuid.uuid4().hex
        home = self.root / link.key
        session = home / "sessions" / f"{int(time.time()):012d}-{sid}"
        local = home / "data"
        local.mkdir(parents=True, exist_ok=True)
        request = session / "session.json"
        _write(request, dict(version=1, session_id=sid, data_dir=str(local),
                             result_file=str(session / "result.json")))
        # The game receives only OS variables and a per-launch file, never the ladder's environment.
        keep = {"SYSTEMROOT", "WINDIR", "PATH", "PATHEXT", "TEMP", "TMP", "USERPROFILE", "APPDATA",
                "LOCALAPPDATA", "PROGRAMDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMW6432",
                "HOMEDRIVE", "HOMEPATH", "USERNAME", "COMPUTERNAME", "NUMBER_OF_PROCESSORS",
                "PROCESSOR_ARCHITECTURE", "PUBLIC", "SYSTEMDRIVE", "COMSPEC"}
        env = {k: v for k, v in os.environ.items() if k.upper() in keep}
        env[SESSION_ENV] = str(request)
        return subprocess.Popen(argv, cwd=str(Path(link.target).parent), env=env, shell=False,
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def recent(self, limit=5):
        """At most one unranked summary per launch. Read only files inside this game's session folders."""
        link = self.link
        if not link or limit <= 0:
            return []
        root = self.root / link.key / "sessions"
        if not root.is_dir():
            return []
        rows = []
        sessions = sorted(root.iterdir(), reverse=True)
        for folder in sessions:
            if not re.fullmatch(r"\d{12}-[a-f0-9]{32}", folder.name) or folder.is_symlink():
                continue
            try:
                if int(folder.name[:12]) > 253402214399 or not folder.resolve().is_relative_to(root.resolve()):
                    continue
                result = _read(folder / "result.json")
                if (not isinstance(result, dict) or type(result.get("version")) is not int or result["version"] != 1
                        or result.get("session_id") != folder.name[13:]
                        or result.get("outcome") not in ("win", "loss", "draw")):
                    continue
                hero = _title(result["hero"]) if "hero" in result else ""
                stats = [result.get(k) for k in ("kills", "deaths", "assists")]
                score = " / ".join(map(str, stats)) if all(type(v) is int and 0 <= v <= 9999 for v in stats) else ""
                rows.append((int(folder.name[:12]), result["outcome"], hero, score))
                if len(rows) >= limit:
                    break
            except (OSError, ValueError, RecursionError):
                continue
        return rows
