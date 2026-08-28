from __future__ import annotations

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from showcode.db import Music


def read_audio_metadata(file_path: str | Path) -> dict:
    path = Path(file_path)
    info = {"title": path.stem, "artist": "", "duration_seconds": 0.0}
    try:
        import mutagen

        audio = mutagen.File(path, easy=True)
        if audio is not None:
            if audio.info is not None:
                info["duration_seconds"] = float(getattr(audio.info, "length", 0.0) or 0.0)
            tags = audio.tags or {}
            if tags.get("title"):
                info["title"] = str(tags["title"][0])
            if tags.get("artist"):
                info["artist"] = str(tags["artist"][0])
    except Exception:
        pass
    return info


def import_music(session: Session, file_path: str | Path, category: str = "") -> Music:
    path = Path(file_path)
    existing = session.scalar(select(Music).where(Music.file_path == str(path)))
    if existing is not None:
        return existing
    meta = read_audio_metadata(path)
    music = Music(
        title=meta["title"],
        artist=meta["artist"],
        duration_seconds=meta["duration_seconds"],
        file_path=str(path),
        category=category,
    )
    session.add(music)
    session.commit()
    return music


def add_music(
    session: Session,
    title: str,
    artist: str = "",
    category: str = "",
    duration_seconds: float = 0.0,
    file_path: str = "",
    notes: str = "",
) -> Music:
    music = Music(
        title=title,
        artist=artist,
        category=category,
        duration_seconds=duration_seconds,
        file_path=file_path,
        notes=notes,
    )
    session.add(music)
    session.commit()
    return music


def list_musics(session: Session, search: str = "", category: str = "") -> list[Music]:
    stmt = select(Music).order_by(Music.title)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(Music.title.ilike(like) | Music.artist.ilike(like))
    if category:
        stmt = stmt.where(Music.category == category)
    return list(session.scalars(stmt))


def list_categories(session: Session) -> list[str]:
    rows = session.scalars(select(Music.category).distinct().order_by(Music.category))
    return [c for c in rows if c]


def update_music(session: Session, music: Music, **fields) -> Music:
    for key, value in fields.items():
        setattr(music, key, value)
    session.commit()
    return music


def delete_music(session: Session, music: Music) -> None:
    if music.show_items:
        raise ValueError(
            f"A música '{music.title}' está sendo usada em {len(music.show_items)} número(s) de show."
        )
    session.delete(music)
    session.commit()
