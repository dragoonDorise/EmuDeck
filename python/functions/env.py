import os, sys, subprocess, venv, importlib.util, platform, site
from pathlib import Path
from core.vars import *

REQUIRED_PACKAGES = [
    ("vdf", "vdf"),
    ("requests", "requests"),
    ("screeninfo", "screeninfo"),
]

GUI_REQUIRED_PACKAGES = [
    ("PySide6", "PySide6"),
    ("pygame-ce", "pygame"),
]

WIN_REQUIRED_PACKAGES = [
    ("pywin32", "win32api"),
    ("wmi", "wmi"),
    ("py7zr", "py7zr"),
]

def install_pip(name):
    venv_dir = Path(emudeck_folder) / "python_virtual_env"
    pip_exe = venv_dir / "bin" / "pip"
    if system.startswith("win"):
        pip_exe = venv_dir / "Scripts" / "pip.exe"
    env = {**os.environ, "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
    subprocess.run(
        [str(pip_exe), "install", "--upgrade", name],
        check=True,
        env=env,
        stdout=sys.stderr,
        stderr=sys.stderr,
    )


def run_pywin32_postinstall():
    venv_dir = Path(emudeck_folder) / "python_virtual_env"
    python_exe = venv_dir / "Scripts" / "python.exe"
    postinstall = venv_dir / "Scripts" / "pywin32_postinstall.py"
    if not postinstall.exists():
        return
    env = {**os.environ, "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
    subprocess.run(
        [str(python_exe), str(postinstall), "-install", "-silent"],
        check=False,
        env=env,
        stdout=sys.stderr,
        stderr=sys.stderr,
    )

def ensure_packages():
    venv_dir = Path(emudeck_folder) / "python_virtual_env"
    if system in ("linux", "darwin"):
        site_packages = venv_dir / "lib"
        candidates = list(site_packages.glob("python3.*/site-packages")) if site_packages.exists() else []
    else:
        candidates = [venv_dir / "Lib" / "site-packages"]

    venv_site = str(candidates[0]) if candidates else None

    packages = list(REQUIRED_PACKAGES)
    if os.environ.get("EMUDECK_HYBRID") != "1" or system == "darwin":
        packages += GUI_REQUIRED_PACKAGES
    if system.startswith("win"):
        packages += WIN_REQUIRED_PACKAGES

    for pip_name, import_name in packages:
        try:
            spec = importlib.util.find_spec(import_name)
            installed = spec is not None
        except (ModuleNotFoundError, ValueError):
            installed = False

        if not installed:
            print(f"[EmuDeck] Módulo '{pip_name}' no encontrado en venv, instalando...", file=sys.stderr)
            install_pip(pip_name)
            if pip_name == "pywin32":
                run_pywin32_postinstall()
                site.addsitedir(venv_site)


def generate_python_env():
    venv_dir = Path(emudeck_folder) / "python_virtual_env"
    if system in ("linux", "darwin"):
        python_venv = venv_dir / "bin" / "python"
    if system.startswith("win"):
        python_venv = venv_dir / "Scripts" / "python.exe"

    if not venv_dir.exists():
        venv.EnvBuilder(with_pip=True).create(str(venv_dir))
        install_pip("pip")

    if Path(sys.prefix).resolve() != venv_dir.resolve():
        os.execv(str(python_venv), [str(python_venv)] + sys.argv)

    # Solo llegamos aquí si ya estamos dentro del venv
    ensure_packages()