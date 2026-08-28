from __future__ import annotations

from datetime import date
from pathlib import Path

from sqlalchemy import Date, Float, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

DEFAULT_DB_PATH = Path.home() / ".showcode" / "showcode.db"


class Base(DeclarativeBase):
    pass


class Music(Base):
    __tablename__ = "musics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    artist: Mapped[str] = mapped_column(String(200), default="")
    category: Mapped[str] = mapped_column(String(100), default="")
    file_path: Mapped[str] = mapped_column(Text, default="")
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[str] = mapped_column(Text, default="")

    show_items: Mapped[list[ShowItem]] = relationship(back_populates="music")

    @property
    def duration_display(self) -> str:
        return format_duration(self.duration_seconds)


class Show(Base):
    __tablename__ = "shows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    show_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    location: Mapped[str] = mapped_column(String(200), default="")
    notes: Mapped[str] = mapped_column(Text, default="")

    items: Mapped[list[ShowItem]] = relationship(
        back_populates="show",
        order_by="ShowItem.position",
        cascade="all, delete-orphan",
    )


class ShowItem(Base):
    __tablename__ = "show_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    show_id: Mapped[int] = mapped_column(ForeignKey("shows.id"))
    music_id: Mapped[int] = mapped_column(ForeignKey("musics.id"))
    position: Mapped[int] = mapped_column(Integer)
    performer: Mapped[str] = mapped_column(String(200), default="")
    cue_start: Mapped[float] = mapped_column(Float, default=0.0)
    cue_end: Mapped[float] = mapped_column(Float, default=0.0)
    fade_in: Mapped[float] = mapped_column(Float, default=0.0)
    fade_out: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[str] = mapped_column(Text, default="")

    show: Mapped[Show] = relationship(back_populates="items")
    music: Mapped[Music] = relationship(back_populates="show_items")

    @property
    def effective_duration(self) -> float:
        end = self.cue_end if self.cue_end > 0 else self.music.duration_seconds
        return max(0.0, end - self.cue_start)


def format_duration(seconds: float) -> str:
    total = int(round(seconds))
    return f"{total // 60}:{total % 60:02d}"


def parse_duration(text: str) -> float:
    text = text.strip()
    if not text:
        return 0.0
    if ":" in text:
        minutes, _, secs = text.partition(":")
        return int(minutes or 0) * 60 + float(secs or 0)
    return float(text)


def create_session(db_path: Path | str = DEFAULT_DB_PATH) -> Session:
    if isinstance(db_path, str) and db_path != ":memory:":
        db_path = Path(db_path)
    if isinstance(db_path, Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        url = f"sqlite:///{db_path}"
    else:
        url = "sqlite://"
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    return Session(engine)
