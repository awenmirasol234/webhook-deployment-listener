import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src import deployment


class DeploymentRegistryTests(unittest.TestCase):
    @patch("src.deployment.subprocess.Popen")
    def test_rejects_duplicate_running_deployment(self, popen):
        process = Mock()
        process.poll.return_value = None
        popen.return_value = process
        registry = deployment.DeploymentRegistry()
        deploy_script = Path("/deploy.py")

        self.assertTrue(registry.launch("/rms", deploy_script))
        self.assertFalse(registry.launch("/rms", deploy_script))

        popen.assert_called_once_with(
            [sys.executable, str(deploy_script)],
            cwd=deploy_script.parent,
            stdout=deployment.subprocess.DEVNULL,
            stderr=deployment.subprocess.DEVNULL,
            start_new_session=True,
        )

    @patch("src.deployment.subprocess.Popen")
    def test_allows_deployment_after_previous_process_finishes(self, popen):
        first_process = Mock()
        first_process.poll.return_value = 0
        second_process = Mock()
        second_process.poll.return_value = None
        popen.side_effect = [first_process, second_process]
        registry = deployment.DeploymentRegistry()
        deploy_script = Path("/deploy.py")

        self.assertTrue(registry.launch("/rms", deploy_script))
        self.assertTrue(registry.launch("/rms", deploy_script))

        self.assertEqual(popen.call_count, 2)

    @patch("src.deployment.subprocess.Popen")
    def test_allows_deployments_for_different_routes(self, popen):
        first_process = Mock()
        first_process.poll.return_value = None
        second_process = Mock()
        second_process.poll.return_value = None
        popen.side_effect = [first_process, second_process]
        registry = deployment.DeploymentRegistry()
        deploy_script = Path("/deploy.py")

        self.assertTrue(registry.launch("/first", deploy_script))
        self.assertTrue(registry.launch("/second", deploy_script))

        self.assertEqual(popen.call_count, 2)


if __name__ == "__main__":
    unittest.main()
