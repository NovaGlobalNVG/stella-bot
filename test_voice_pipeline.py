"""Test end-to-end della pipeline vocale (senza Telegram).

1. gTTS genera un vocale "manda 50 dollari a mamma" (come lo manderebbe
   l'utente) -> 2. faster-whisper lo trascrive -> 3. il parser estrae
   importo e destinatario -> 4. synthesize() crea la nota vocale di Stella.

Esegui:  .venv/bin/python test_voice_pipeline.py
Al primo uso scarica il modello Whisper tiny (~75 MB, una sola volta).
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from parser import parse_message  # noqa: E402
from voice import synthesize, transcribe  # noqa: E402


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="stella-test-"))
    failures = 0

    # 1. Vocale simulato dell'utente con gTTS (italiano).
    from gtts import gTTS

    user_ogg = tmp / "user.ogg"
    user_mp3 = tmp / "user.mp3"
    gTTS(text="manda 50 dollari a mamma", lang="it").save(str(user_mp3))
    import subprocess

    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(user_mp3),
         "-c:a", "libopus", "-b:a", "32k", str(user_ogg)],
        capture_output=True, timeout=60,
    )
    assert r.returncode == 0, "conversione vocale utente fallita"
    print(f"1. vocale utente generato ({user_ogg.stat().st_size} byte)")

    # 2. Trascrizione con Whisper locale (modello "base").
    text = transcribe(user_ogg, "it")
    print(f"2. trascritto: {text!r}")
    if not text or "mamma" not in text.lower():
        print("   FAIL: trascrizione sbagliata o vuota")
        failures += 1

    # 3. Parsing della trascrizione.
    p = parse_message(text or "")
    print(f"3. parsing: {p.amount} {p.currency} = {p.nvg} NVG -> "
          f"{p.recipient_type}:{p.recipient} (lang {p.lang})")
    if p.amount != 50 or p.nvg != 50_000 or p.recipient != "mamma":
        print("   FAIL: parsing della trascrizione sbagliato")
        failures += 1

    # 4. Nota vocale di Stella (TTS -> OGG).
    ogg = synthesize("Pronto! 50.000 NVG, circa 50 dollari, a mamma.", "it")
    if ogg is None or not ogg.exists() or ogg.stat().st_size == 0:
        print("4. FAIL: sintesi vocale di Stella fallita")
        failures += 1
    else:
        print(f"4. nota vocale di Stella creata ({ogg.stat().st_size} byte, {ogg})")

    # 5. Ramo Piper (modello russo esistente): verifica solo che il codice
    #    funzioni, la lingua ru non è una lingua v1 del bot.
    import os

    os.environ["PIPER_VOICES_DIR"] = str(
        Path.home() / "workspace" / "your_files" / "novaglobal-ricalibro" / "piper-voices")
    from voice import _piper_say

    piper_ogg = _piper_say("Privet, ya Stella.", "ru", tmp)
    # Il modello russo è ru_RU-irina-medium.onnx ma PIPER_MODELS non ha "ru":
    # atteso None; il test vero è che non sollevi eccezioni.
    print(f"5. ramo Piper (ru non in mappa): {piper_ogg} (atteso None, nessun errore)")

    print()
    if failures:
        print(f"{failures} test vocali FALLITI")
        return 1
    print("Pipeline vocale OK: vocale -> testo -> parsing -> nota vocale.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
