from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from showcode.db import Music, Show, ShowItem


def create_show(
    session: Session,
    name: str,
    show_date: date | None = None,
    location: str = "",
    notes: str = "",
) -> Show:
    show = Show(name=name, show_date=show_date, location=location, notes=notes)
    session.add(show)
    session.commit()
    return show


def list_shows(session: Session) -> list[Show]:
    return list(session.scalars(select(Show).order_by(Show.show_date, Show.name)))


def update_show(session: Session, show: Show, **fields) -> Show:
    for key, value in fields.items():
        setattr(show, key, value)
    session.commit()
    return show


def delete_show(session: Session, show: Show) -> None:
    session.delete(show)
    session.commit()


def add_item(
    session: Session,
    show: Show,
    music: Music,
    performer: str = "",
    position: int | None = None,
) -> ShowItem:
    if position is None:
        position = len(show.items)
    item = ShowItem(music=music, performer=performer, position=position)
    show.items.insert(position, item)
    _renumber(show)
    session.commit()
    return item


def remove_item(session: Session, item: ShowItem) -> None:
    show = item.show
    show.items.remove(item)
    _renumber(show)
    session.commit()


def move_item(session: Session, item: ShowItem, new_position: int) -> None:
    show = item.show
    new_position = max(0, min(new_position, len(show.items) - 1))
    show.items.remove(item)
    show.items.insert(new_position, item)
    _renumber(show)
    session.commit()


def reorder_items(session: Session, show: Show, item_ids: list[int]) -> None:
    by_id = {item.id: item for item in show.items}
    if sorted(by_id) != sorted(item_ids):
        raise ValueError("A lista de IDs não corresponde aos números do show.")
    show.items[:] = [by_id[item_id] for item_id in item_ids]
    _renumber(show)
    session.commit()


def update_item(session: Session, item: ShowItem, **fields) -> ShowItem:
    for key, value in fields.items():
        setattr(item, key, value)
    session.commit()
    return item


def total_duration(show: Show) -> float:
    return sum(item.effective_duration for item in show.items)


def _renumber(show: Show) -> None:
    for index, item in enumerate(show.items):
        item.position = index
