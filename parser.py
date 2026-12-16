"""Parsing dei messaggi per il bot Stella (NovaGlobal).

Capisce importo e destinatario da testo libero in italiano, inglese e
spagnolo, e calcola i NVG al prezzo fisso di 0,001 USDC per NVG
(1 USDC = 1.000 NVG, 1 USD ~ 1 USDC).

Il bot non esegue mai trasferimenti e non muove soldi: questo modulo
fa solo parsing e calcolo, e restituisce dati strutturati.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

NVG_PER_USDC = 1000          # prezzo fisso: 1 USDC = 1.000 NVG
EUR_TO_USD_APPROX = 1.08     # cambio approssimato, solo per la stima in euro

LANGS = ("it", "en", "es")

# Parole chiave per rilevare la lingua del messaggio.
_LANG_KEYWORDS = {
    "it": ("manda", "invia", "trasferisci", "dollari", "mamma", "soldi",
           "mandami", "inviare", "papà", "mamma", "fratello", "sorella"),
    "en": ("send", "dollars", "bucks", "mom", "mum", "money", "transfer",
           "dad", "brother", "sister"),
    "es": ("envía", "envia", "envíale", "dólares", "dolares", "mamá",
           "dinero", "transferir", "papá", "hermano", "hermana"),
}

_VERBS = ("manda", "mandami", "invia", "trasferisci", "send", "transfer",
          "envía", "envia", "envíale", "enviale")

# Numero con eventuale valuta: "$50", "50 dollari", "20 euro", "10.50 USD"
_AMOUNT_RES = [
    # $50 / $ 50
    re.compile(r"\$\s*(?P<num>\d+(?:[.,]\d+)?)", re.IGNORECASE),
    # 50 € / 50€
    re.compile(r"(?P<num>\d+(?:[.,]\d+)?)\s*€", re.IGNORECASE),
    # 50 dollari / 50 dollars / 50 dólares / 50 USD / 50 USDC / 50 euro
    re.compile(
        r"(?P<num>\d+(?:[.,]\d+)?)\s*"
        r"(?P<cur>dollari|dollars|d[oó]lares|usd|usdc|euro|euros|eur)\b",
        re.IGNORECASE,
    ),
    # numero da solo (solo se è l'unico numero e non è un telefono)
    re.compile(r"(?P<num>\d+(?:[.,]\d+)?)\s*$", re.IGNORECASE),
]

_ADDRESS_RE = re.compile(r"0x[a-fA-F0-9]{40}\b")
_PHONE_RE = re.compile(r"(?:\+|00)\d[\d\s\-.]{5,19}\d")
_HANDLE_RE = re.compile(r"@[A-Za-z0-9_]{5,32}\b")

# Numeri in lettere (Whisper trascrive spesso "cinquanta" invece di "50").
_NUMBER_WORDS = {
    "it": {"un": 1, "uno": 1, "una": 1, "due": 2, "tre": 3, "quattro": 4,
           "cinque": 5, "sei": 6, "sette": 7, "otto": 8, "nove": 9,
           "dieci": 10, "undici": 11, "dodici": 12, "tredici": 13,
           "quattordici": 14, "quindici": 15, "sedici": 16,
           "diciassette": 17, "diciotto": 18, "diciannove": 19,
           "venti": 20, "trenta": 30, "quaranta": 40, "cinquanta": 50,
           "sessanta": 60, "settanta": 70, "ottanta": 80, "novanta": 90,
           "cento": 100, "mille": 1000, "mila": 1000},
    "en": {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
           "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
           "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
           "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
           "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
           "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
           "hundred": 100, "thousand": 1000},
    "es": {"un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4,
           "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9,
           "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14,
           "quince": 15, "dieciséis": 16, "diecisiete": 17, "dieciocho": 18,
           "diecinueve": 19, "veinte": 20, "treinta": 30, "cuarenta": 40,
           "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80,
           "noventa": 90, "cien": 100, "ciento": 100, "mil": 1000},
}
_ALL_NUMBER_WORDS = {}
for _d in _NUMBER_WORDS.values():
    _ALL_NUMBER_WORDS.update(_d)

_TENS_IT = ("venti", "trenta", "quaranta", "cinquanta", "sessanta",
            "settanta", "ottanta", "novanta")
_UNITS_IT = ("uno", "due", "tre", "quattro", "cinque", "sei", "sette",
             "otto", "nove")
_CONNECTORS = ("e", "y", "and")
_CURRENCY_WORDS = {
    "dollari": "USD", "dollars": "USD", "dólares": "USD", "dolares": "USD",
    "usd": "USD", "usdc": "USD", "euro": "EUR", "euros": "EUR", "eur": "EUR",
}


def _split_glued_it(word: str) -> list[str]:
    """Divide i composti italiani incollati: ventuno -> venti + uno,
    cinquantotto -> cinquanta + otto, duecento -> due + cento,
    duemila -> due + mila."""
    for tens in _TENS_IT:
        if word.startswith(tens) and len(word) > len(tens):
            rest = word[len(tens):]
            if rest in _UNITS_IT:
                return [tens, rest]
        stem = tens[:-1]  # "vent" + "uno" = ventuno, "cinquant" + "otto"
        if word.startswith(stem) and len(word) > len(stem):
            rest = word[len(stem):]
            if rest in _UNITS_IT:
                return [tens, rest]
    if word.endswith("cento") and len(word) > 5 and word[:-5] in _UNITS_IT:
        return [word[:-5], "cento"]
    if word.endswith("mila") and len(word) > 4 and word[:-4] in _UNITS_IT:
        return [word[:-4], "mila"]
    return [word]


def _eval_number_words(words: list[str]) -> float:
    """Valuta una sequenza di numeri in lettere (it/en/es)."""
    total = 0.0
    current = 0.0
    for w in words:
        v = _ALL_NUMBER_WORDS.get(w)
        if v is None:
            continue
        if v == 100:
            current = max(current, 1) * 100
        elif v == 1000:
            total += max(current, 1) * 1000
            current = 0
        else:
            current += v
    return total + current


def _find_amount_words(text: str) -> tuple[float, str, tuple[int, int]] | None:
    """Trova un importo scritto in lettere: "cinquanta dollari",
    "fifty dollars", "cien dólares"."""
    tokens = [(m.group(0).lower(), m.span())
              for m in re.finditer(r"[A-Za-zÀ-ÿ']+", text)]
    if not tokens:
        return None

    def words_around(idx: int) -> tuple[list[str], int, int]:
        """Parole numeriche prima dell'indice idx (con connettori)."""
        words: list[str] = []
        start = tokens[idx][1][0]
        j = idx - 1
        while j >= 0:
            w, span = tokens[j]
            parts = _split_glued_it(w)
            if all(p in _ALL_NUMBER_WORDS or p in _CONNECTORS for p in parts):
                words = [p for p in parts if p not in _CONNECTORS] + words
                start = span[0]
                j -= 1
            else:
                break
        return words, start, tokens[idx][1][1]

    for i, (w, span) in enumerate(tokens):
        if w in _CURRENCY_WORDS:
            words, start, end = words_around(i)
            if words:
                return _eval_number_words(words), _CURRENCY_WORDS[w], (start, end)

    # "$ cinquanta" / "€ cinquanta": simbolo prima delle parole.
    for m in re.finditer(r"[$€]", text):
        j = 0
        words: list[str] = []
        start = end = None
        for k, (w, span) in enumerate(tokens):
            if span[0] < m.end():
                continue
            parts = _split_glued_it(w)
            if all(p in _ALL_NUMBER_WORDS or p in _CONNECTORS for p in parts):
                words += [p for p in parts if p not in _CONNECTORS]
                if start is None:
                    start = span[0]
                end = span[1]
            else:
                break
        if words:
            currency = "USD" if m.group(0) == "$" else "EUR"
            return _eval_number_words(words), currency, (m.start(), end)
    return None


@dataclass
class Parsed:
    lang: str
    amount: float | None = None          # importo come scritto dall'utente
    currency: str | None = None          # "USD" o "EUR"
    nvg: float | None = None             # NVG calcolati (None se manca importo)
    nvg_approx: bool = False             # True se la stima è approssimata (euro)
    recipient_type: str | None = None    # "address" | "phone" | "handle" | "name"
    recipient: str | None = None         # indirizzo / telefono / @handle / nome


def detect_lang(text: str, tg_lang: str | None = None) -> str:
    """Rileva it/en/es dalle parole chiave; altrimenti usa la lingua di
    Telegram dell'utente, altrimenti italiano (lingua dell'utente)."""
    low = text.lower()
    scores = {lang: sum(1 for kw in kws if kw in low)
              for lang, kws in _LANG_KEYWORDS.items()}
    best = max(scores, key=scores.get)
    if scores[best] > 0:
        return best
    if tg_lang in LANGS:
        return tg_lang
    return "it"


def _to_float(raw: str) -> float:
    """Converte un numero scritto con virgola/punto italiano o inglese."""
    raw = raw.strip()
    if "," in raw and "." in raw:
        # 1.000,50 -> migliaia con punto, decimali con virgola
        raw = raw.replace(".", "").replace(",", ".")
    elif "," in raw:
        raw = raw.replace(",", ".")
    else:
        # punto: 1.000 = mille (3 cifre), 50.5 = cinquanta e mezzo
        parts = raw.split(".")
        if len(parts) == 2 and len(parts[1]) == 3:
            raw = parts[0] + parts[1]
    return float(raw)


def _find_amount(text: str) -> tuple[float, str, tuple[int, int]] | None:
    """Trova l'importo. Restituisce (importo, valuta, span del match)."""
    for rx in _AMOUNT_RES:
        m = rx.search(text)
        if not m:
            continue
        raw = m.group("num")
        try:
            value = _to_float(raw)
        except ValueError:
            continue
        matched = m.group(0)
        if "$" in matched:
            currency = "USD"
        elif "€" in matched:
            currency = "EUR"
        else:
            cur = (m.groupdict().get("cur") or "").lower()
            if cur in ("euro", "euros", "eur"):
                currency = "EUR"
            else:
                currency = "USD"
        return value, currency, m.span()
    # Numeri in lettere (tipico dei vocali trascritti).
    return _find_amount_words(text)


def _find_recipient(text: str, amount_span: tuple[int, int] | None) -> tuple[str, str] | None:
    """Trova il destinatario: indirizzo Polygon, telefono, @handle o nome."""
    m = _ADDRESS_RE.search(text)
    if m:
        return "address", m.group(0)
    m = _PHONE_RE.search(text)
    if m:
        phone = re.sub(r"[\s\-.()]", "", m.group(0))
        if not phone.startswith("+"):
            phone = "+" + phone.lstrip("0")
        return "phone", phone
    m = _HANDLE_RE.search(text)
    if m:
        return "handle", m.group(0)

    # Nome: togli importo e verbo, resta "a mamma" / "to mom" / "a Maria".
    # Serve un verbo (manda/invia/send...) o una preposizione (a/to): un
    # semplice "ciao" non è un nome.
    rest = text
    if amount_span:
        rest = rest[: amount_span[0]] + " " + rest[amount_span[1]:]
    low = rest.lower()
    has_verb_or_prep = False
    for verb in _VERBS:
        if low.strip().startswith(verb):
            rest = rest.strip()[len(verb):]
            low = rest.lower()
            has_verb_or_prep = True
            break
    rest = rest.strip()
    low = rest.lower()
    for prep in ("a ", "to ", "per ", "para "):
        if low.startswith(prep):
            rest = rest[len(prep):].strip()
            has_verb_or_prep = True
            break
    if not has_verb_or_prep:
        return None
    rest = re.sub(r"[?!.,;]+$", "", rest).strip()
    # Il nome deve essere solo lettere/spazi, almeno 2 caratteri, e non
    # deve contenere altre parole del messaggio (es. "dollari").
    if len(rest) >= 2 and re.fullmatch(r"[A-Za-zÀ-ÿ' ]+", rest):
        bad = ("dollari", "dollars", "dólares", "dolares", "euro", "euros",
               "usd", "usdc", "soldi", "money", "dinero")
        words = rest.lower().split()
        if not any(w in bad for w in words) and len(words) <= 3:
            return "name", rest
    return None


def parse_message(text: str, tg_lang: str | None = None) -> Parsed:
    """Parsa un messaggio e calcola i NVG. Non solleva eccezioni."""
    text = (text or "").strip()
    lang = detect_lang(text, tg_lang)
    found = _find_amount(text)
    amount = currency = None
    span = None
    if found:
        amount, currency, span = found
    recipient = _find_recipient(text, span)

    nvg = None
    approx = False
    if amount is not None:
        if currency == "EUR":
            nvg = amount * EUR_TO_USD_APPROX * NVG_PER_USDC
            approx = True
        else:
            nvg = amount * NVG_PER_USDC

    return Parsed(
        lang=lang,
        amount=amount,
        currency=currency,
        nvg=nvg,
        nvg_approx=approx,
        recipient_type=recipient[0] if recipient else None,
        recipient=recipient[1] if recipient else None,
    )


def fmt_num(n: float, lang: str) -> str:
    """Formatta un numero con i separatori della lingua (it/es: 50.000)."""
    n_int = int(round(n))
    s = f"{n_int:,}"
    if lang in ("it", "es"):
        return s.replace(",", ".")
    return s


def fmt_amount(amount: float, lang: str) -> str:
    """Formatta l'importo (con decimali solo se servono)."""
    if amount == int(amount):
        return fmt_num(amount, lang)
    s = f"{amount:,.2f}"
    if lang in ("it", "es"):
        return s.replace(",", "X").replace(".", ",").replace("X", ".")
    return s
