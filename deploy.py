import logging
import os
from pathlib import Path
import subprocess

from src.logging_config import LOGGER_NAME, configure_logging


REPOSITORY = Path(__file__).resolve().parent
GIT_TIMEOUT_SECONDS = 300
RESTART_HELPER = "/usr/local/sbin/webhook-deployment-listener-restart"

LOGGER = logging.getLogger(LOGGER_NAME)

def run_git(*arguments: str) -> str:
    environment = os.environ.copy()
    environment["GIT_TERMINAL_PROMPT"] = "0"

    try:
        result = subprocess.run(
            ["git", *arguments],
            cwd=REPOSITORY,
            check=True,
            capture_output=True,
            text=True,
            env=environment,
            timeout=GIT_TIMEOUT_SECONDS,
        )
    except subprocess.CalledProcessError as error:
        configure_logging()
        LOGGER.error(
            "Git command failed with exit code %s: %s",
            error.returncode,
            error.cmd,
        )

        error_output = " ".join((error.stderr or "").split())
        if error_output:
            LOGGER.error("Git error: %s", error_output)

        raise
    except subprocess.TimeoutExpired:
        configure_logging()
        LOGGER.error(
            "Git command timed out after %s seconds: %s",
            GIT_TIMEOUT_SECONDS,
            arguments,
        )
        raise

    return result.stdout.strip()


def main() -> None:
    branch = run_git("branch", "--show-current")
    if branch != "main":
        raise SystemExit(f"Refusing to deploy from branch: {branch or '<detached HEAD>'}")

    if run_git("status", "--porcelain"):
        raise SystemExit("Refusing to deploy with uncommitted or untracked changes.")

    run_git("pull", "--ff-only", "origin", "main")
    subprocess.run(
        ["sudo", "-n", RESTART_HELPER],
        check=True,
    )

if __name__ == "__main__":
    main()
