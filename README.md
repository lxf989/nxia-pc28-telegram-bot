# nxia-pc28-telegram-bot

Telegram bot starter for account registration, latest draw lookup, and recent draw-history image.

## Features
- `/start`: auto-registers the Telegram user
- `/me`: show own profile
- `/latest`: fetch latest draw from configured API
- `/history`: send a PNG image of saved draws from the last 3 days
- `/users`: admin-only registered-user list
- `/user <id>`: admin-only basic profile lookup
- `/sync`: admin-only manual draw sync

This starter excludes betting, wagering, odds settlement, deposits, withdrawals, cash/credit adjustments, and gambling win/loss accounting.

## Setup
1. Set `TELEGRAM_BOT_TOKEN`.
2. Set `ADMIN_IDS` to numeric Telegram user IDs.
3. Set `PC28_API_URL` to a provider endpoint you have permission to use.
4. Check the provider's documented JSON response and adjust `draw_source.py` mapping if needed.
5. Install requirements and run `python bot.py`.

FadeHost start command: `python bot.py`

SQLite database `bot.db` is created automatically.
