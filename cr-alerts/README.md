# cr-alerts

Telegram notifier that watches a private channel for trading-signal keywords and forwards short alerts to a personal Telegram bot.

## How it works

1. A **user session** (Telethon) polls the source channel every ~15s.
2. Messages matching key phrases (`Открываем позицию`, `Фиксируем прибыль`, `Закрылись по стопу`) are treated as signals.
3. A **bot** sends a short preview to `CHAT_ID`.
4. Quiet hours: no notifications 00:00–07:00 (`Asia/Ho_Chi_Minh`).

## Stack

- Python + [Telethon](https://github.com/LonamiWebs/Telethon)
- Hosted on [Fly.io](https://fly.io) (`sin`), app name `cr-alerts`

## Required secrets (Fly)

| Secret | Purpose |
|--------|---------|
| `API_ID` / `API_HASH` | Telegram API credentials |
| `PHONE` | User account phone |
| `USER_SESSION` | Telethon StringSession for the user account |
| `BOT_TOKEN` | Bot token for outbound alerts |
| `CHANNEL_ID` | Source channel id |
| `TOPIC_ID` | Forum topic id (reserved) |
| `CHAT_ID` | Destination chat for bot alerts |

## Deploy

```bash
fly deploy -a cr-alerts
```

Use a local Docker build if the remote builder fails (e.g. SSL issues on the network):

```bash
fly deploy --local-only -a cr-alerts
```

## Session rules

- Keep **one** live use of `USER_SESSION` (Fly only). Running the same session locally and on the server will invalidate it (`used under two different IP addresses`).
- If the session dies, create a new StringSession and update the `USER_SESSION` secret, then restart/redeploy.

## Ops

```bash
fly status -a cr-alerts
fly logs -a cr-alerts
fly machine start -a cr-alerts   # if stopped
```

Machine should stay `started`. If it is `stopped`, notifications will not arrive.
