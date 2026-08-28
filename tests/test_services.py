from datetime import date

import pytest

from showcode.db import create_session, format_duration, parse_duration
from showcode.services import library, shows
from showcode.services.export import export_show_pdf, export_show_xlsx


@pytest.fixture
def session():
    s = create_session(":memory:")
    yield s
    s.close()


@pytest.fixture
def sample_show(session):
    m1 = library.add_music(session, "Carmen", artist="Bizet", duration_seconds=180)
    m2 = library.add_music(session, "Swan Lake", artist="Tchaikovsky", duration_seconds=240)
    m3 = library.add_music(session, "Bolero", artist="Ravel", duration_seconds=200)
    show = shows.create_show(session, "Show de Inverno", show_date=date(2026, 7, 15), location="Ginásio Central")
    shows.add_item(session, show, m1, performer="Ana")
    shows.add_item(session, show, m2, performer="Bruno")
    shows.add_item(session, show, m3, performer="Equipe Junior")
    return show


def test_format_and_parse_duration():
    assert format_duration(185) == "3:05"
    assert format_duration(0) == "0:00"
    assert parse_duration("3:05") == 185
    assert parse_duration("90") == 90
    assert parse_duration("") == 0.0
    with pytest.raises(ValueError):
        parse_duration("abc")


def test_add_and_search_music(session):
    library.add_music(session, "Carmen", artist="Bizet", category="Clássica")
    library.add_music(session, "Thriller", artist="Michael Jackson", category="Pop")

    assert len(library.list_musics(session)) == 2
    assert [m.title for m in library.list_musics(session, search="bizet")] == ["Carmen"]
    assert [m.title for m in library.list_musics(session, category="Pop")] == ["Thriller"]
    assert library.list_categories(session) == ["Clássica", "Pop"]


def test_update_and_delete_music(session):
    music = library.add_music(session, "Carmen")
    library.update_music(session, music, title="Carmen Suite", artist="Bizet")
    assert music.title == "Carmen Suite"

    library.delete_music(session, music)
    assert library.list_musics(session) == []


def test_delete_music_in_use_raises(session, sample_show):
    music = library.list_musics(session, search="Carmen")[0]
    with pytest.raises(ValueError):
        library.delete_music(session, music)


def test_show_items_ordering(session, sample_show):
    performers = [item.performer for item in sample_show.items]
    assert performers == ["Ana", "Bruno", "Equipe Junior"]
    assert [item.position for item in sample_show.items] == [0, 1, 2]


def test_move_item(session, sample_show):
    last = sample_show.items[2]
    shows.move_item(session, last, 0)
    assert [item.performer for item in sample_show.items] == ["Equipe Junior", "Ana", "Bruno"]
    assert [item.position for item in sample_show.items] == [0, 1, 2]


def test_reorder_items(session, sample_show):
    ids = [item.id for item in sample_show.items]
    shows.reorder_items(session, sample_show, [ids[1], ids[2], ids[0]])
    assert [item.performer for item in sample_show.items] == ["Bruno", "Equipe Junior", "Ana"]

    with pytest.raises(ValueError):
        shows.reorder_items(session, sample_show, [ids[0]])


def test_remove_item_renumbers(session, sample_show):
    shows.remove_item(session, sample_show.items[0])
    assert [item.performer for item in sample_show.items] == ["Bruno", "Equipe Junior"]
    assert [item.position for item in sample_show.items] == [0, 1]


def test_effective_duration_with_cues(session, sample_show):
    item = sample_show.items[0]
    assert item.effective_duration == 180
    shows.update_item(session, item, cue_start=30, cue_end=150)
    assert item.effective_duration == 120
    assert shows.total_duration(sample_show) == 120 + 240 + 200


def test_delete_show_removes_items(session, sample_show):
    shows.delete_show(session, sample_show)
    assert shows.list_shows(session) == []
    assert len(library.list_musics(session)) == 3


def test_export_pdf_and_xlsx(session, sample_show, tmp_path):
    pdf = export_show_pdf(sample_show, tmp_path / "show.pdf")
    xlsx = export_show_xlsx(sample_show, tmp_path / "show.xlsx")
    assert pdf.exists() and pdf.stat().st_size > 0
    assert xlsx.exists() and xlsx.stat().st_size > 0

    from openpyxl import load_workbook

    ws = load_workbook(xlsx).active
    assert ws["A1"].value == "Show de Inverno"
    rows = list(ws.iter_rows(min_row=5, values_only=True))
    assert len(rows) == 3
    assert rows[0][1] == "Ana"
    assert rows[0][2] == "Carmen"


def test_import_music_deduplicates(session, tmp_path):
    fake = tmp_path / "song.mp3"
    fake.write_bytes(b"not really audio")
    first = library.import_music(session, fake)
    second = library.import_music(session, fake)
    assert first.id == second.id
    assert first.title == "song"
