"""Leitura da pasta de músicas."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

#: Extensões de áudio que o player tenta abrir.
AUDIO_EXTENSIONS = frozenset(
    {
        ".mp3",
        ".wav",
        ".flac",
        ".ogg",
        ".oga",
        ".opus",
        ".m4a",
        ".mp4",
        ".aac",
        ".wma",
        ".aiff",
        ".aif",
    }
)


@dataclass(frozen=True)
class Track:
    """Uma música encontrada na pasta."""

    path: Path
    title: str
    artist: str
    duration: float = 0.0
    """Duração em segundos. 0.0 quando não foi possível descobrir."""

    @property
    def label(self) -> str:
        """Nome da música para mostrar no player."""
        if self.artist:
            return f"{self.artist} — {self.title}"
        return self.title


def format_time(seconds: float) -> str:
    """Formata segundos como ``m:ss`` (ou ``h:mm:ss`` quando passa de uma hora)."""
    if seconds is None or seconds <= 0:
        return "--:--"
    total = int(round(seconds))
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def _first_tag(tags, key: str) -> str:
    """Primeiro valor de uma tag do mutagen, ou string vazia."""
    if not tags:
        return ""
    try:
        values = tags.get(key)
    except Exception:
        return ""
    if not values:
        return ""
    if isinstance(values, (list, tuple)):
        values = values[0] if values else ""
    return str(values).strip()


def read_track(path: Path) -> Track:
    """Lê título, artista e duração de um arquivo.

    Se o arquivo estiver corrompido ou o formato não for reconhecido, usa o
    nome do arquivo como título — a música continua na lista e o player ainda
    tenta tocá-la.
    """
    title = ""
    artist = ""
    duration = 0.0

    try:
        from mutagen import File as MutagenFile

        audio = MutagenFile(str(path), easy=True)
    except Exception:
        audio = None

    if audio is not None:
        title = _first_tag(getattr(audio, "tags", None), "title")
        artist = _first_tag(getattr(audio, "tags", None), "artist")
        info = getattr(audio, "info", None)
        length = getattr(info, "length", 0.0) or 0.0
        try:
            duration = float(length)
        except (TypeError, ValueError):
            duration = 0.0

    return Track(
        path=path,
        title=title or path.stem,
        artist=artist,
        duration=max(duration, 0.0),
    )


def _natural_key(path: Path) -> tuple:
    """Ordena "2 - musica" antes de "10 - musica"."""
    name = path.name.lower()
    chunks = [
        int(part) if part.isdigit() else part
        for part in re.split(r"(\d+)", name)
        if part != ""
    ]
    # (0, int) antes de (1, str) para números e texto não se compararem entre si.
    return (str(path.parent).lower(), tuple((0, c) if isinstance(c, int) else (1, c) for c in chunks))


def find_audio_files(folder: Path, recursive: bool = True) -> list[Path]:
    """Lista os arquivos de áudio da pasta, em ordem natural de nome."""
    folder = Path(folder)
    if not folder.is_dir():
        return []

    paths: list[Path] = []
    walker = folder.rglob("*") if recursive else folder.glob("*")
    for candidate in walker:
        try:
            if not candidate.is_file():
                continue
        except OSError:
            continue
        if candidate.suffix.lower() in AUDIO_EXTENSIONS:
            paths.append(candidate)

    paths.sort(key=_natural_key)
    return paths


def scan_folder(folder: Path, recursive: bool = True) -> list[Track]:
    """Lê a pasta inteira e devolve as músicas encontradas."""
    return [read_track(path) for path in find_audio_files(folder, recursive)]
