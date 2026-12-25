import subprocess
import deploy
import unittest
from unittest.mock import call, patch


class DeployTests(unittest.TestCase):
    @patch("deploy.subprocess.run")
    @patch("deploy.run_git", side_effect=["main", "", ""])
    def test_main_pulls_main_and_restarts_service(self, run_git, subprocess_run):
        deploy.main()

        self.assertEqual(
            run_git.call_args_list,
            [
                call("branch", "--show-current"),
                call("status", "--porcelain"),
                call("pull", "--ff-only", "origin", "main"),
            ],
        )
        subprocess_run.assert_called_once_with(
            ["sudo", "-n", deploy.RESTART_HELPER],
            check=True,
        )

    @patch("deploy.subprocess.run")
    @patch("deploy.run_git", return_value="develop")
    def test_main_rejects_non_main_branch(self, run_git, subprocess_run):
        with self.assertRaisesRegex(SystemExit, "Refusing to deploy from branch: develop"):
            deploy.main()

        run_git.assert_called_once_with(
            "branch",
            "--show-current",
        )
        subprocess_run.assert_not_called()

    @patch("deploy.subprocess.run")
    @patch("deploy.run_git", side_effect=["main", " M deploy.py"])
    def test_main_rejects_dirty_worktree(self, run_git, subprocess_run):
        with self.assertRaisesRegex(
            SystemExit,
            "Refusing to deploy with uncommitted or untracked changes",
        ):
            deploy.main()

        subprocess_run.assert_not_called()

    @patch("deploy.subprocess.run")
    @patch("deploy.run_git", return_value="")
    def test_main_rejects_detached_head(self, run_git, subprocess_run):
        with self.assertRaisesRegex(
            SystemExit,
            "Refusing to deploy from branch: <detached HEAD>",
        ):
            deploy.main()

        subprocess_run.assert_not_called()

    @patch("deploy.subprocess.run")
    def test_run_git_strips_stdout(self, subprocess_run):
        subprocess_run.return_value.stdout = "main\n"

        self.assertEqual(deploy.run_git("branch", "--show-current"), "main")

        subprocess_run.assert_called_once_with(
            ["git", "branch", "--show-current"],
            cwd=deploy.REPOSITORY,
            check=True,
            capture_output=True,
            text=True,
            env=unittest.mock.ANY,
            timeout=deploy.GIT_TIMEOUT_SECONDS,
        )
        self.assertEqual(
            subprocess_run.call_args.kwargs["env"]["GIT_TERMINAL_PROMPT"],
            "0",
        )

    @patch("deploy.configure_logging")
    @patch("deploy.LOGGER")
    @patch("deploy.subprocess.run")
    def test_run_git_logs_git_failure(
        self,
        subprocess_run,
        logger,
        configure_logging,
    ):
        subprocess_run.side_effect = subprocess.CalledProcessError(
            1,
            ["git", "pull"],
            stderr="fatal: remote unavailable",
        )

        with self.assertRaises(subprocess.CalledProcessError):
            deploy.run_git("pull")

        configure_logging.assert_called_once_with()
        logger.error.assert_any_call(
            "Git command failed with exit code %s: %s",
            1,
            ["git", "pull"],
        )
        logger.error.assert_any_call(
            "Git error: %s",
            "fatal: remote unavailable",
        )

    @patch("deploy.configure_logging")
    @patch("deploy.LOGGER")
    @patch("deploy.subprocess.run")
    def test_run_git_logs_timeout(
        self,
        subprocess_run,
        logger,
        configure_logging,
    ):
        subprocess_run.side_effect = subprocess.TimeoutExpired(
            ["git", "pull"],
            deploy.GIT_TIMEOUT_SECONDS,
        )

        with self.assertRaises(subprocess.TimeoutExpired):
            deploy.run_git("pull")

        configure_logging.assert_called_once_with()
        logger.error.assert_called_once_with(
            "Git command timed out after %s seconds: %s",
            deploy.GIT_TIMEOUT_SECONDS,
            ("pull",),
        )


if __name__ == "__main__":
    unittest.main()
