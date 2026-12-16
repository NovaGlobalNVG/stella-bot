"""Voce di Stella: sintesi vocale (TTS) e riconoscimento vocale (STT).

TTS: gTTS (gratuito, senza chiave) per it/en/es. Se è configurata una
cartella di voci Piper (PIPER_VOICES_DIR) con il modello della lingua,
usa Piper offline al posto di gTTS.
STT: faster-whisper, modello "base" in locale (gratuito, senza chiave,
nessun audio inviato a servizi esterni). Il modello si scarica da solo
al primo uso (~150 MB, una sola volta). Modello modificabile con la
variabile d'ambiente WHISPER_MODEL (tiny, base, small).

L'audio in uscita è OGG Opus, pronto per Telegram send_voice.
"""

from __future__ import annotations

import logging
import os
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

# Modelli Piper (se presenti nella cartella PIPER_VOICES_DIR).
PIPER_MODELS = {
    "it": "it_IT-riccardo-x_low.onnx",
    "en": "en_US-lessac-medium.onnx",
    "es": "es_ES-sharvard-medium.onnx",
}
PIPER_BIN = os.environ.get("PIPER_BIN", str(Path.home() / "workspace" / ".venv-piper" / "bin" / "piper"))
PIPER_VOICES_DIR = os.environ.get(
    "PIPER_VOICES_DIR",
    str(Path.home() / "workspace" / "your_files" / "novaglobal-ricalibro" / "piper-voices"),
)

_whisper_model = None


def _ffmpeg_to_ogg(src: Path, dst: Path) -> bool:
    """Converte un audio in OGG Opus per Telegram."""
    try:
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(src),
             "-c:a", "libopus", "-b:a", "32k", str(dst)],
            capture_output=True, timeout=60,
        )
        return r.returncode == 0 and dst.exists() and dst.stat().st_size > 0
    except Exception as exc:  # noqa: BLE001
        logger.warning("ffmpeg fallito: %s", exc)
        return False


def _piper_say(text: str, lang: str, tmpdir: Path) -> Path | None:
    """Sintesi con Piper offline. Restituisce il file OGG o None."""
    model = Path(PIPER_VOICES_DIR) / PIPER_MODELS.get(lang, "")
    if not model.exists() or not Path(PIPER_BIN).exists():
        return None
    wav = tmpdir / "stella.wav"
    ogg = tmpdir / "stella.ogg"
    try:
        r = subprocess.run(
            [PIPER_BIN, "--model", str(model), "--output_file", str(wav)],
            input=text.encode(), capture_output=True, timeout=120,
        )
        if r.returncode != 0 or not wav.exists():
            return None
        return ogg if _ffmpeg_to_ogg(wav, ogg) else None
    except Exception as exc:  # noqa: BLE001
        logger.warning("Piper fallito: %s", exc)
        return None


def _gtts_say(text: str, lang: str, tmpdir: Path) -> Path | None:
    """Sintesi con gTTS (gratuito). Restituisce il file OGG o None."""
    try:
        from gtts import gTTS

        mp3 = tmpdir / "stella.mp3"
        ogg = tmpdir / "stella.ogg"
        gTTS(text=text, lang=lang).save(str(mp3))
        return ogg if _ffmpeg_to_ogg(mp3, ogg) else None
    except Exception as exc:  # noqa: BLE001
        logger.warning("gTTS fallito: %s", exc)
        return None


def synthesize(text: str, lang: str) -> Path | None:
    """Crea la nota vocale di Stella. Restituisce il file OGG o None.

    Il file è in una cartella temporanea: chi chiama deve cancellarlo
    dopo l'invio. Se la sintesi fallisce, il bot manda solo il testo.
    """
    tmpdir = Path(tempfile.mkdtemp(prefix="stella-voice-"))
    out = _piper_say(text, lang, tmpdir) or _gtts_say(text, lang, tmpdir)
    if out is None:
        logger.warning("Sintesi vocale non riuscita per '%s...'", text[:40])
    return out


def _decode_to_array(ogg_path: Path):
    """Decodifica un OGG Opus in un array numpy float32 mono 16 kHz.

    Passa per ffmpeg + modulo wave (stdlib): evita il decodificatore
    interno di faster-whisper, incompatibile con le versioni recenti
    di PyAV (parametro `metadata_errors` rimosso).
    """
    import wave

    import numpy as np

    tmpdir = Path(tempfile.mkdtemp(prefix="stella-decode-"))
    wav = tmpdir / "voice.wav"
    try:
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(ogg_path),
             "-ar", "16000", "-ac", "1", "-f", "wav", str(wav)],
            capture_output=True, timeout=60,
        )
        if r.returncode != 0:
            return None
        with wave.open(str(wav), "rb") as w:
            frames = w.readframes(w.getnframes())
        return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    except Exception as exc:  # noqa: BLE001
        logger.warning("Decodifica audio fallita: %s", exc)
        return None
    finally:
        import shutil

        shutil.rmtree(tmpdir, ignore_errors=True)


def transcribe(ogg_path: Path, lang_hint: str | None = None) -> str | None:
    """Trascrive un vocale Telegram (OGG Opus) in testo.

    Modello faster-whisper "base" in locale. Restituisce il testo o None
    se non si capisce niente.
    """
    global _whisper_model
    try:
        from faster_whisper import WhisperModel

        if _whisper_model is None:
            model_name = os.environ.get("WHISPER_MODEL", "base")
            logger.info("Carico modello Whisper %s (prima volta: download)...", model_name)
            _whisper_model = WhisperModel(model_name, device="cpu", compute_type="int8")
        audio = _decode_to_array(ogg_path)
        if audio is None or len(audio) == 0:
            return None
        segments, _info = _whisper_model.transcribe(
            audio,
            language=lang_hint if lang_hint in ("it", "en", "es") else None,
            beam_size=1,
        )
        text = " ".join(s.text for s in segments).strip()
        return text or None
    except Exception as exc:  # noqa: BLE001
        logger.warning("Trascrizione fallita: %s", exc)
        return None
