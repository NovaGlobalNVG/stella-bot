"""Test della logica di parsing e calcolo (senza token Telegram).

Esegui:  .venv/bin/python test_parser.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from parser import fmt_num, parse_message  # noqa: E402

CASES = [
    # (messaggio, lingua attesa, importo, valuta, NVG, tipo dest., destinatario)
    ("manda 50 dollari a mamma", "it", 50, "USD", 50_000, "name", "mamma"),
    ("send 10 dollars to +393473183441", "en", 10, "USD", 10_000, "phone", "+393473183441"),
    ("manda 100 dollari a Maria", "it", 100, "USD", 100_000, "name", "Maria"),
    ("manda 10 dollari a 0x8E97B5Bd5a3Fe64a834cA230A2B6f56d886A3315", "it", 10, "USD", 10_000, "address", "0x8E97B5Bd5a3Fe64a834cA230A2B6f56d886A3315"),
    ("send $5 to mom", "en", 5, "USD", 5_000, "name", "mom"),
    ("manda 20 euro a Mario", "it", 20, "EUR", 21_600, "name", "Mario"),
    ("manda 50 dollari a @mariorossi", "it", 50, "USD", 50_000, "handle", "@mariorossi"),
    ("envía 25 dólares a mamá", "es", 25, "USD", 25_000, "name", "mamá"),
    ("manda 1.000 dollari a mamma", "it", 1000, "USD", 1_000_000, "name", "mamma"),
    ("manda 50,5 dollari a mamma", "it", 50.5, "USD", 50_500, "name", "mamma"),
    ("manda 10 dollari", "it", 10, "USD", 10_000, None, None),
    ("manda 10 dollari a", "it", 10, "USD", 10_000, None, None),
    ("ciao", "it", None, None, None, None, None),
    ("", "it", None, None, None, None, None),
    # Numeri in lettere (tipico dei vocali trascritti da Whisper)
    ("manda cinquanta dollari a mamma", "it", 50, "USD", 50_000, "name", "mamma"),
    ("send fifty dollars to mom", "en", 50, "USD", 50_000, "name", "mom"),
    ("manda cien dólares a mamá", "es", 100, "USD", 100_000, "name", "mamá"),
    ("manda mille dollari a mamma", "it", 1000, "USD", 1_000_000, "name", "mamma"),
    ("send one hundred dollars to mom", "en", 100, "USD", 100_000, "name", "mom"),
    ("manda ventuno dollari a mamma", "it", 21, "USD", 21_000, "name", "mamma"),
    ("manda duecento dollari a mamma", "it", 200, "USD", 200_000, "name", "mamma"),
    ("manda cincuenta y cinco dólares a mamá", "es", 55, "USD", 55_000, "name", "mamá"),
]

failures = 0
for msg, lang, amount, cur, nvg, rtype, recip in CASES:
    p = parse_message(msg)
    problems = []
    if p.lang != lang:
        problems.append(f"lang {p.lang} != {lang}")
    if p.amount != amount:
        problems.append(f"amount {p.amount} != {amount}")
    if p.currency != cur:
        problems.append(f"currency {p.currency} != {cur}")
    if p.nvg != nvg:
        problems.append(f"nvg {p.nvg} != {nvg}")
    if p.recipient_type != rtype:
        problems.append(f"rtype {p.recipient_type} != {rtype}")
    if p.recipient != recip:
        problems.append(f"recipient {p.recipient!r} != {recip!r}")
    status = "OK  " if not problems else "FAIL"
    if problems:
        failures += 1
    print(f"{status} {msg!r:70} -> {'; '.join(problems) if problems else f'{p.amount} {p.currency} = {p.nvg} NVG -> {p.recipient_type}:{p.recipient}'}")

# Formattazione numeri
assert fmt_num(50_000, "it") == "50.000", fmt_num(50_000, "it")
assert fmt_num(50_000, "en") == "50,000", fmt_num(50_000, "en")
assert fmt_num(50_000, "es") == "50.000", fmt_num(50_000, "es")
print("OK   formattazione numeri it/en/es")

print()
if failures:
    print(f"{failures} test FALLITI")
    sys.exit(1)
print(f"Tutti i {len(CASES)} test di parsing superati.")
