"""Utilidades dos testes."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path


def write_wav(path: Path, seconds: float = 1.0, freq: float = 440.0) -> Path:
    """Gera um WAV de verdade, para os testes exercitarem leitura real de áudio."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rate = 8000
    frames = int(rate * seconds)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        samples = (
            struct.pack("<h", int(16000 * math.sin(2 * math.pi * freq * i / rate)))
            for i in range(frames)
        )
        handle.writeframes(b"".join(samples))
    return path
