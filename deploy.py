from pathlib import Path
import subprocess

REPOSITORY = Path(__file__).resolve().parent

def run_git(*arguments: str, capture_output: bool = False) -> str | None:
    result = subprocess.run(
        ["git", *arguments],
        cwd=REPOSITORY,
        check=True,
        capture_output=capture_output,
        text=True,
    )
    if not capture_output:
        return None
    return result.stdout.strip()

def main() -> None:
    branch = run_git("branch", "--show-current", capture_output=True)
    if branch != "main":
        raise SystemExit(f"Refusing to deploy from branch: {branch or '<detached HEAD>'}")

    if run_git("status", "--porcelain", capture_output=True):
        raise SystemExit("Refusing to deploy with uncommitted or untracked changes.")

    run_git("pull", "--ff-only", "origin", "main")
    subprocess.run(
        ["sudo", "systemctl", "restart", "webhook-deployment-listener.service"],
        check=True,
    )

if __name__ == "__main__":
    main()
