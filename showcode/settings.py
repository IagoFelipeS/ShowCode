"""Preferências guardadas entre execuções (pasta e volume)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

CONFIG_DIR = Path.home() / ".showcode"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULTS: dict[str, Any] = {
    "folder": "",
    "volume": 70,
    "recursive": True,
}


def load_settings(config_file: Path | None = None) -> dict[str, Any]:
    """Lê as preferências. Qualquer problema no arquivo cai nos padrões."""
    path = Path(config_file) if config_file else CONFIG_FILE
    data = dict(DEFAULTS)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return data
    if not isinstance(raw, dict):
        return data

    folder = raw.get("folder")
    if isinstance(folder, str):
        data["folder"] = folder

    volume = raw.get("volume")
    if isinstance(volume, (int, float)) and not isinstance(volume, bool):
        data["volume"] = max(0, min(100, int(volume)))

    recursive = raw.get("recursive")
    if isinstance(recursive, bool):
        data["recursive"] = recursive

    return data


def save_settings(settings: dict[str, Any], config_file: Path | None = None) -> None:
    """Grava as preferências. Falha de escrita é ignorada de propósito."""
    path = Path(config_file) if config_file else CONFIG_FILE
    payload = {key: settings.get(key, default) for key, default in DEFAULTS.items()}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except OSError:
        pass
