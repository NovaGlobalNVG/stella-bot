"""Bot Telegram "Stella" per NovaGlobal.

L'utente scrive o manda un vocale ("manda 50 dollari a mamma"): il bot
capisce importo e destinatario, calcola i NVG al prezzo fisso di
0,001 USDC e risponde con riepilogo + link allo strumento di
trasferimento del sito + nota vocale di Stella.

Il bot NON detiene fondi, NON converte valuta e NON esegue mai il
trasferimento: l'invio avviene sempre dal wallet dell'utente sul sito.
Non chiede mai chiavi private, seed phrase o password.

Avvio:
    export TELEGRAM_BOT_TOKEN="..."   # o file .env (vedi .env.example)
    ./start.sh
"""

from __future__ import annotations

import logging
import os
import shutil
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from parser import NVG_PER_USDC, EUR_TO_USD_APPROX, fmt_amount, fmt_num, parse_message
from texts import APPROX_WORD, SITE_URL, t
from voice import synthesize, transcribe

load_dotenv()

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO
)
logger = logging.getLogger("stella")

# Dati in corso per utente (in memoria): {"amount","currency","name","lang"}.
PENDING_KEY = "pending_send"


def _user_lang(update: Update) -> str:
    code = (update.effective_user.language_code or "")[:2]
    return code if code in ("it", "en", "es") else "it"


async def _send_voice_note(update: Update, text: str, lang: str) -> None:
    """Manda la nota vocale di Stella; se la sintesi fallisce, solo testo."""
    ogg = synthesize(text, lang)
    if ogg is None:
        return
    try:
        with open(ogg, "rb") as f:
            await update.message.reply_voice(voice=f)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Invio vocale fallito: %s", exc)
    finally:
        shutil.rmtree(ogg.parent, ignore_errors=True)


async def _reply_summary(update: Update, user_data: dict, parsed) -> None:
    """Risponde con il riepilogo pronto o con la richiesta dell'indirizzo."""
    lang = parsed.lang
    nvg_str = fmt_num(parsed.nvg, lang)
    amt_str = fmt_amount(parsed.amount, lang)
    approx = APPROX_WORD[lang] if parsed.nvg_approx else ""

    if parsed.recipient_type == "name":
        # Manca l'indirizzo: lo chiediamo, tenendo importo e nome in memoria.
        user_data[PENDING_KEY] = {
            "amount": parsed.amount,
            "currency": parsed.currency,
            "name": parsed.recipient,
            "lang": lang,
        }
        await update.message.reply_text(
            t(lang, "summary_need_address", nvg=nvg_str, approx=approx,
              amount=amt_str, currency=parsed.currency, name=parsed.recipient)
        )
        await _send_voice_note(
            update,
            t(lang, "voice_need_address", nvg=nvg_str, amount=amt_str,
              currency=parsed.currency, name=parsed.recipient),
            lang,
        )
        return

    # Destinatario concreto: indirizzo, telefono o @handle.
    user_data.pop(PENDING_KEY, None)
    if parsed.recipient_type == "address":
        copy_block = (
            f"Indirizzo: `{parsed.recipient}`\n"
            f"Importo: `{int(round(parsed.nvg))}` NVG"
            if lang == "it" else
            f"Address: `{parsed.recipient}`\n"
            f"Amount: `{int(round(parsed.nvg))}` NVG"
            if lang == "en" else
            f"Dirección: `{parsed.recipient}`\n"
            f"Monto: `{int(round(parsed.nvg))}` NVG"
        )
    else:
        copy_block = (
            f"Importo: `{int(round(parsed.nvg))}` NVG\n"
            + t(lang, "phone_note", recipient=parsed.recipient)
            if lang == "it" else
            f"Amount: `{int(round(parsed.nvg))}` NVG\n"
            + t(lang, "phone_note", recipient=parsed.recipient)
            if lang == "en" else
            f"Monto: `{int(round(parsed.nvg))}` NVG\n"
            + t(lang, "phone_note", recipient=parsed.recipient)
        )

    await update.message.reply_text(
        t(lang, "summary_ready", nvg=nvg_str, approx=approx, amount=amt_str,
          currency=parsed.currency, recipient=parsed.recipient,
          copy_block=copy_block, site=SITE_URL),
        parse_mode="Markdown",
    )
    await _send_voice_note(
        update,
        t(lang, "voice_ready", nvg=nvg_str, amount=amt_str,
          currency=parsed.currency, recipient=parsed.recipient),
        lang,
    )


async def _handle_parsed(update: Update, context: ContextTypes.DEFAULT_TYPE, parsed) -> None:
    """Unisce il messaggio con l'invio in corso e risponde."""
    pending = context.user_data.get(PENDING_KEY, {})

    # Completa i dati mancanti con quelli in memoria.
    if parsed.amount is None and pending.get("amount") is not None:
        parsed.amount = pending["amount"]
        parsed.currency = pending.get("currency", "USD")
        if parsed.currency == "EUR":
            parsed.nvg = parsed.amount * EUR_TO_USD_APPROX * NVG_PER_USDC
            parsed.nvg_approx = True
        else:
            parsed.nvg = parsed.amount * NVG_PER_USDC
            parsed.nvg_approx = False
    if parsed.recipient is None and pending.get("name"):
        parsed.recipient_type = "name"
        parsed.recipient = pending["name"]

    lang = parsed.lang
    if parsed.amount is not None and parsed.recipient is not None:
        await _reply_summary(update, context.user_data, parsed)
        return

    if parsed.amount is not None:
        context.user_data[PENDING_KEY] = {
            "amount": parsed.amount, "currency": parsed.currency, "lang": lang,
        }
        await update.message.reply_text(
            t(lang, "ask_recipient", nvg=fmt_num(parsed.nvg, lang),
              amount=fmt_amount(parsed.amount, lang), currency=parsed.currency)
        )
        return

    if parsed.recipient is not None:
        context.user_data[PENDING_KEY] = {
            "name": parsed.recipient,
            "recipient_type": parsed.recipient_type,
            "lang": lang,
        }
        await update.message.reply_text(t(lang, "ask_amount"))
        return

    await update.message.reply_text(t(lang, "ask_both"))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop(PENDING_KEY, None)
    await update.message.reply_text(t(_user_lang(update), "welcome"))


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(t(_user_lang(update), "help"))


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop(PENDING_KEY, None)
    await update.message.reply_text(t(_user_lang(update), "cancelled"))


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        parsed = parse_message(update.message.text, _user_lang(update))
        await _handle_parsed(update, context, parsed)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Errore on_text: %s", exc)
        await update.message.reply_text(t(_user_lang(update), "error_generic"))


async def on_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _user_lang(update)
    tmpdir = Path(tempfile.mkdtemp(prefix="stella-in-"))
    try:
        tg_file = await update.message.voice.get_file()
        ogg_path = tmpdir / "voice.ogg"
        await tg_file.download_to_drive(str(ogg_path))
        text = transcribe(ogg_path, lang)
        if not text:
            await update.message.reply_text(t(lang, "stt_failed"))
            return
        logger.info("Vocale trascritto (%s): %s", lang, text)
        parsed = parse_message(text, lang)
        await _handle_parsed(update, context, parsed)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Errore on_voice: %s", exc)
        await update.message.reply_text(t(lang, "error_generic"))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        print("Manca TELEGRAM_BOT_TOKEN. Copia .env.example in .env e inserisci il token.")
        raise SystemExit(1)

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler(["annulla", "cancel", "cancelar"], cancel))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_handler(MessageHandler(filters.VOICE, on_voice))

    logger.info("Stella avviata (long polling).")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
