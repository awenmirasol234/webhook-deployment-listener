from datetime import datetime
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

PHILIPPINES_TIMEZONE = ZoneInfo("Asia/Manila")
COMPOSE_FILE = Path(__file__).resolve().with_name("compose.yml")

def main():
    timestamp = datetime.now(PHILIPPINES_TIMEZONE)
    formatted_timestamp = (
        f"{timestamp.strftime('%B')} {timestamp.day}, {timestamp.year} - "
        f"{timestamp.strftime('%I:%M:%S %p').lstrip('0')}"
    )
    print(f"Deployment started at {formatted_timestamp}", flush=True)

    if not COMPOSE_FILE.is_file():
        raise FileNotFoundError(f"Compose file not found: {COMPOSE_FILE}")

    compose_command = ["docker", "compose", "-f", COMPOSE_FILE.name]

    subprocess.run(
        [*compose_command, "pull"],
        cwd=COMPOSE_FILE.parent,
        check=True,
    )
    subprocess.run(
        [*compose_command, "up", "-d"],
        cwd=COMPOSE_FILE.parent,
        check=True,
    )

    print("Deployment completed successfully", flush=True)

if __name__ == "__main__":
    main()
