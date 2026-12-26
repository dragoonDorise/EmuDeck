import re
from pathlib import Path, PureWindowsPath
from core.settings_sh import _convert, _set_path

_LINE_RE = re.compile(r'^\s*\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"(.*)"\s*$')
_DRIVE_RE = re.compile(r'^\s*\$testdrive\s*=\s*New-PSDrive\s+-Name\s+"(\w+)"')
_DRIVE_PATH_RE = re.compile(r'^\s*\$(\w+)\s*=\s*\$testdrive\.ToString\(\)\s*\+\s*"(.*)"\s*$')
_LOCAL_RE = re.compile(r'^\s*\$(\w+)\s*=\s*\$myJson\.([\w.\[\]]+)\s*$', re.MULTILINE)
_SET_RE = re.compile(r'setSettinginFile\("`\$(\w+)=`"\$(\w+)`""\)')
_PATH_RE = re.compile(r'([^.\[\]]+)|\[(\d+)\]')


def _read_lines(path: Path) -> list:    
    raw = path.read_bytes()
    text = raw.decode("utf-16") if raw[:2] == b"\xff\xfe" else raw.decode("utf-8-sig", errors="replace")
    return text.replace("\x00", "").splitlines()


def parse_settings_ps1(path: Path) -> dict:    
    values = {}
    if not path.exists():
        return values
    drive = ""
    for line in _read_lines(path):
        match = _LINE_RE.match(line)
        if match:
            values[match.group(1)] = _convert(match.group(2))
            continue
        match = _DRIVE_RE.match(line)
        if match:
            drive = match.group(1)
            continue
        match = _DRIVE_PATH_RE.match(line)
        if match and drive:
            values[match.group(1)] = drive + match.group(2)
    return values


def load_mapping(json_to_ps1: Path) -> dict:    
    mapping = {}
    if not json_to_ps1.exists():
        return mapping
    text = json_to_ps1.read_text(encoding="utf-8-sig", errors="replace")
    local_paths = {}
    for local, jq_path in _LOCAL_RE.findall(text):
        local_paths[local] = [int(idx) if idx else name for name, idx in _PATH_RE.findall(jq_path)]
    for var, local in _SET_RE.findall(text):
        if local in local_paths:
            mapping.setdefault(var, local_paths[local])
    return mapping


def overlay_settings_ps1(data: dict, settings_ps1: Path, json_to_ps1: Path) -> dict:
    values = parse_settings_ps1(settings_ps1)
    if not values:
        return data

    written = set()
    for var, tokens in load_mapping(json_to_ps1).items():
        key = tuple(tokens)
        if var in values and key not in written:
            _set_path(data, tokens, values[var])
            written.add(key)

    emulation_path = PureWindowsPath(str(values.get("emulationPath", "")))
    if emulation_path.name == "Emulation":
        data["storagePath"] = str(emulation_path.parent)

    data["sh"] = values
    return data


def _format_value(value) -> str:
    if value is True:
        return "true"
    if value is False:
        return "false"
    if value is None:
        return ""
    return str(value)


def write_setting_ps1(settings_ps1: Path, json_to_ps1: Path, json_key: str, value) -> bool:
    tokens = [int(t) if t.isdigit() else t for t in json_key.split(".")]
    variables = [var for var, path in load_mapping(json_to_ps1).items() if path == tokens]
    if json_key.startswith("sh_ps1."):
        variables = [json_key.split(".", 1)[1]]
    if not variables or not settings_ps1.exists():
        return False

    lines = _read_lines(settings_ps1)
    for var in variables:
        new_line = f'${var}="{_format_value(value)}"'
        for i, line in enumerate(lines):
            if re.match(rf'^\s*\${var}\s*=', line):
                lines[i] = new_line
                break
        else:
            lines.append(new_line)
    settings_ps1.write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8-sig"))
    return True
