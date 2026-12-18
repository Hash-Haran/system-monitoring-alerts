import os
import re
import socket
import sys
import time
from pathlib import Path

import httpx
import psutil
from dotenv import load_dotenv


CHECK_INTERVAL = 30
THRESHOLDS = {"CPU": 80, "Memory": 80, "Disk": 80}
DISK_PATH = Path(Path.cwd().anchor)


class SystemMonitor:
    """Sample local resource usage and report new threshold breaches."""

    def __init__(self, webhook_url: str) -> None:
        self.webhook_url = webhook_url

    def build_discord_card(self, high_usage: dict[str, float]) -> dict:
        """Build a Discord embed with one field per resource that triggered an alert."""
        fields = []
        for resource, percent in high_usage.items():
            fields.append({
                "name": resource,
                "value": f"{percent:.1f}% used (threshold {THRESHOLDS[resource]}%)",
            })
        return {
            "title": "System resource alert",
            "description": f"Machine: {socket.gethostname()}",
            "color": 0xE74C3C,
            "fields": fields,
        }

    def send_webhook(self, card: dict) -> bool:
        """Post the card to Discord and return whether the request succeeded."""
        try:
            response = httpx.post(
                self.webhook_url,
                params={"wait": "true"},
                json={"embeds": [card], "allowed_mentions": {"parse": []}},
                timeout=10,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as error:
            print(f"Discord returned HTTP {error.response.status_code}.", file=sys.stderr)
            return False
        except httpx.RequestError as error:
            print(f"Could not reach Discord ({type(error).__name__}).", file=sys.stderr)
            return False
        return True

    def monitor(self) -> None:
        """Keep checking resource usage and alert once per threshold breach."""
        alerted = set()

        while True:
            try:
                usage = {
                    "CPU": psutil.cpu_percent(interval=1),
                    "Memory": psutil.virtual_memory().percent,
                    "Disk": psutil.disk_usage(DISK_PATH).percent,
                }
            except (OSError, psutil.Error) as error:
                print(f"Could not read system usage ({type(error).__name__}).", file=sys.stderr)
                time.sleep(CHECK_INTERVAL)
                continue

            print(f"CPU: {usage['CPU']:.1f}% | Memory: {usage['Memory']:.1f}% | Disk: {usage['Disk']:.1f}%", flush=True)

            high_usage = {}
            for resource, percent in usage.items():
                if percent < THRESHOLDS[resource]:
                    alerted.discard(resource)
                elif resource not in alerted:
                    high_usage[resource] = percent

            if high_usage:
                card = self.build_discord_card(high_usage)
                if self.send_webhook(card):
                    alerted.update(high_usage)
                    print("Alert sent to Discord.", flush=True)

            time.sleep(CHECK_INTERVAL)


def main() -> int:
    """Load the webhook URL and start the monitor."""
    load_dotenv(Path(__file__).with_name(".env"), override=True)
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()

    try:
        SystemMonitor(webhook_url).monitor()
    except KeyboardInterrupt:
        print("Monitor stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
