from datetime import datetime
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

PHILIPPINES_TIMEZONE = ZoneInfo("Asia/Manila")
COMPOSE_FILE = Path(r"C:\Dev\retail-management-system\compose.yaml")

def main():
    timestamp = datetime.now(PHILIPPINES_TIMEZONE)
    formatted_timestamp = (
        f"{timestamp.strftime('%B')} {timestamp.day}, {timestamp.year} - "
        f"{timestamp.strftime('%I:%M:%S %p').lstrip('0')}"
    )
    print(f"Deployment started at {formatted_timestamp}", flush=True)

    if not COMPOSE_FILE.is_file():
        raise FileNotFoundError(f"Compose file not found: {COMPOSE_FILE}")

    subprocess.run(
        ["docker", "compose", "-f", str(COMPOSE_FILE), "pull"],
        check=True,
    )
    subprocess.run(
        ["docker", "compose", "-f", str(COMPOSE_FILE), "up", "-d"],
        check=True,
    )

    print("Deployment completed successfully", flush=True)

if __name__ == "__main__":
    main()
