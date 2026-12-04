from pathlib import Path

from showcode.library import (
    Track,
    find_audio_files,
    format_time,
    read_track,
    scan_folder,
)

from helpers import write_wav


def test_format_time():
    assert format_time(0) == "--:--"
    assert format_time(-5) == "--:--"
    assert format_time(None) == "--:--"
    assert format_time(5) == "0:05"
    assert format_time(65) == "1:05"
    assert format_time(600) == "10:00"
    assert format_time(3725) == "1:02:05"


def test_find_audio_files_ignores_non_audio(music_folder: Path):
    names = [p.name for p in find_audio_files(music_folder, recursive=True)]
    assert "leia-me.txt" not in names
    assert "capa.jpg" not in names
    assert len(names) == 4


def test_find_audio_files_natural_order(music_folder: Path):
    names = [p.name for p in find_audio_files(music_folder, recursive=False)]
    assert names == ["1 - primeira.wav", "2 - segunda.wav", "10 - decima.wav"]


def test_find_audio_files_recursive_flag(music_folder: Path):
    assert len(find_audio_files(music_folder, recursive=False)) == 3
    assert len(find_audio_files(music_folder, recursive=True)) == 4


def test_find_audio_files_missing_folder(tmp_path: Path):
    assert find_audio_files(tmp_path / "nao-existe") == []


def test_read_track_reads_duration(tmp_path: Path):
    path = write_wav(tmp_path / "som.wav", seconds=2.0)
    track = read_track(path)
    assert track.title == "som"
    assert track.artist == ""
    assert 1.8 < track.duration < 2.2


def test_read_track_survives_broken_file(tmp_path: Path):
    path = tmp_path / "quebrado.mp3"
    path.write_bytes(b"isso nao e um mp3")
    track = read_track(path)
    assert track.title == "quebrado"
    assert track.duration == 0.0


def test_scan_folder(music_folder: Path):
    tracks = scan_folder(music_folder, recursive=False)
    assert [t.title for t in tracks] == ["1 - primeira", "2 - segunda", "10 - decima"]
    assert all(t.duration > 0 for t in tracks)


def test_track_label():
    assert Track(Path("a.mp3"), "Titulo", "Artista").label == "Artista — Titulo"
    assert Track(Path("a.mp3"), "Titulo", "").label == "Titulo"
