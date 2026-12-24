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
                call("branch", "--show-current", capture_output=True),
                call("status", "--porcelain", capture_output=True),
                call("pull", "--ff-only", "origin", "main"),
            ],
        )
        subprocess_run.assert_called_once_with(
            ["sudo", "systemctl", "restart", "webhook-deployment-listener.service"],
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
            capture_output=True,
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
    def test_run_git_returns_empty_string_without_captured_output(
        self,
        subprocess_run,
    ):
        self.assertEqual(deploy.run_git("status"), "")

        subprocess_run.assert_called_once_with(
            ["git", "status"],
            cwd=deploy.REPOSITORY,
            check=True,
            capture_output=False,
            text=True,
        )

    @patch("deploy.subprocess.run")
    def test_run_git_strips_captured_stdout(self, subprocess_run):
        subprocess_run.return_value.stdout = "main\n"

        self.assertEqual(
            deploy.run_git("branch", "--show-current", capture_output=True),
            "main",
        )

        subprocess_run.assert_called_once_with(
            ["git", "branch", "--show-current"],
            cwd=deploy.REPOSITORY,
            check=True,
            capture_output=True,
            text=True,
        )


if __name__ == "__main__":
    unittest.main()
