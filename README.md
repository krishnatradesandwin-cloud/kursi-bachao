# Telegram Channel Keyword Cleaner — Render Webhook

Deletes new channel posts whose text or caption contains
`@ReportProtectionBot` (case-insensitive).

## Security first

The bot token previously shared in a chat should be treated as compromised.
Revoke it with `@BotFather` using `/revoke`, then create/use a fresh token.
Never commit the token to GitHub.

## Telegram setup

1. Add your bot to the target channel.
2. Promote it to administrator.
3. Enable **Delete Messages** permission.

## Render setup

Create a **Web Service** from this repository.

- Language: Python 3
- Branch: main (or your repository's default branch)
- Build Command: `pip install -r requirements.txt`
- Start Command: `python main.py`
- Instance type: Free

Add these Environment Variables:

- `BOT_TOKEN`: fresh BotFather token
- `TARGET_KEYWORD`: `@ReportProtectionBot`
- `WEBHOOK_SECRET`: random secret string, at least 32 characters
- `LOG_LEVEL`: `INFO`

Render automatically provides `PORT` and `RENDER_EXTERNAL_HOSTNAME`.
Do not manually set those two variables.

After deployment, Render's public HTTPS hostname is used to register
the Telegram webhook.

## Limitations

- Checks only new channel posts, not old posts.
- Checks text and media captions.
- Case-insensitive literal substring match.
- Leaves messages without the keyword untouched.
- Requires the bot to have Delete Messages permission.
- Render Free web services can spin down after inactivity. A Telegram
  webhook request wakes the service, so deletion may be delayed while
  the service starts. Continuous instant 24/7 operation is not guaranteed.
