#!/bin/bash
# Avvia il bot Stella. Il token si legge da .env (vedi .env.example).
set -e
cd "$(dirname "$0")"
if [ ! -f .env ]; then
  echo "Manca il file .env: copia .env.example in .env e inserisci TELEGRAM_BOT_TOKEN."
  exit 1
fi
exec .venv/bin/python stella_bot.py
