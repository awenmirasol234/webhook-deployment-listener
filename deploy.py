from datetime import datetime
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo


PHILIPPINES_TIMEZONE = ZoneInfo("Asia/Manila")
COMPOSE_DIRECTORY = Path(__file__).resolve().parent

def main():
    timestamp = datetime.now(PHILIPPINES_TIMEZONE)
    formatted_timestamp = (
        f"{timestamp.strftime('%B')} {timestamp.day}, {timestamp.year} - "
        f"{timestamp.strftime('%I:%M:%S %p').lstrip('0')}"
    )
    print(f"Deployment started at {formatted_timestamp}", flush=True)

    subprocess.run(
        ["docker", "compose", "pull"],
        cwd=COMPOSE_DIRECTORY,
        check=True,
    )
    subprocess.run(
        ["docker", "compose", "up", "-d"],
        cwd=COMPOSE_DIRECTORY,
        check=True,
    )

    print("Deployment completed successfully", flush=True)

if __name__ == "__main__":
    main()
