import os, sys, runpy, subprocess
from pathlib import Path

backend = Path(os.environ["APPDATA"], "EmuDeck", "backend") if sys.platform == "win32" else Path.home() / ".config" / "EmuDeck" / "backend"
backend_is_link = os.path.normcase(os.path.realpath(backend)) != os.path.normcase(os.path.abspath(backend))
if (backend / ".git").exists() and not backend_is_link:
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    git = lambda *args: subprocess.run(["git", "-C", str(backend), *args], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, creationflags=flags)
    try:
        branch = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        if git("fetch", "--depth=1", "origin", branch).returncode == 0:
            git("reset", "--hard", "FETCH_HEAD")
        else:
            git("reset", "--hard")
        git("clean", "-fd")
    except OSError:
        pass

runpy.run_path(str(Path(__file__).resolve().with_name("launcher_main.py")), run_name="__main__")
