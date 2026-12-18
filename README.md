# System Monitoring and Discord Alerts

This Python script checks how much CPU, memory, and disk space your computer is using. If a reading reaches its limit, the script sends a card to your Discord channel. The card shows which machine needs attention and how high the usage is.

## 1. Install the libraries

Use Python 3.10 or newer. Open a terminal in this project folder and run these commands on Linux or macOS.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If you already created `.venv`, start with the `source` command.

## 2. Connect your Discord channel

1. In Discord, go to **Server Settings → Integrations → Webhooks**. Create a webhook for your text channel and click **Copy Webhook URL**. [Discord setup guide](https://support.discord.com/hc/en-us/articles/228383668-Intro-to-Webhooks)
2. Create a file named `.env` in the same folder as `monitor.py`. You can use `.env.example` as a template.
3. Add the line below and replace the placeholder with the URL you copied. Keep `.env` private. Git ignores it because the URL lets anyone who has it post through the webhook.

```dotenv
DISCORD_WEBHOOK_URL=paste_your_discord_webhook_url_here
```

## 3. Run the monitor

```bash
python monitor.py
```

The terminal shows CPU, memory, and disk usage after each check. The script waits 30 seconds between checks. Keep the terminal open and press `Ctrl+C` to stop.

The default limits are **85% CPU**, **85% memory**, and **90% disk**. You can edit `THRESHOLDS` and `CHECK_INTERVAL` at the top of `monitor.py`. To try an alert right away, temporarily set the CPU limit to `0`, run the script, and restore the limit after the card appears.

## How the code works

1. When the script starts, `python-dotenv` loads the webhook URL from `.env`.
2. `monitor()` reads the computer's usage with `psutil` and compares each reading with its limit.
3. `build_discord_card()` turns the high readings into a Discord card.
4. `send_webhook()` uses `httpx` to send the card to your channel.

For example, if CPU reaches 90%, the script sends one alert. It waits for CPU usage to fall below 85% before it can send another CPU alert. If a send fails, it tries again during the next check while CPU is still at or above 85%.

## Resume bullet

Built a Python script that monitors CPU, memory, and disk usage with `psutil` and sends threshold alerts to Discord using `httpx`.
