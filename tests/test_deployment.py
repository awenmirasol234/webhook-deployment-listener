import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src import deployment


class DeploymentRegistryTests(unittest.TestCase):
    @patch("src.deployment.threading.Thread")
    @patch("src.deployment.subprocess.Popen")
    def test_rejects_duplicate_running_deployment(self, popen, thread_class):
        process = Mock()
        process.poll.return_value = None
        popen.return_value = process
        registry = deployment.DeploymentRegistry()
        deploy_script = Path("/deploy.py")

        self.assertTrue(registry.launch("/rms", deploy_script))
        self.assertFalse(registry.launch("/rms", deploy_script))

        thread_class.return_value.start.assert_called_once_with()
        popen.assert_called_once_with(
            [sys.executable, str(deploy_script)],
            cwd=deploy_script.parent,
            stdout=deployment.subprocess.DEVNULL,
            stderr=deployment.subprocess.DEVNULL,
            start_new_session=True,
        )

    @patch("src.deployment.threading.Thread")
    @patch("src.deployment.subprocess.Popen")
    def test_allows_deployment_after_previous_process_finishes(
        self,
        popen,
        thread_class,
    ):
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
        self.assertEqual(thread_class.return_value.start.call_count, 2)

    @patch("src.deployment.threading.Thread")
    @patch("src.deployment.subprocess.Popen")
    def test_allows_deployments_for_different_routes(self, popen, thread_class):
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
        self.assertEqual(thread_class.return_value.start.call_count, 2)

    @patch("src.deployment.LOGGER")
    def test_logs_deployment_failure(self, logger):
        process = Mock()
        process.wait.return_value = 1
        registry = deployment.DeploymentRegistry()

        registry._monitor("/rms", process)

        logger.error.assert_called_once_with(
            "Deployment failed for %r with exit code %s",
            "/rms",
            1,
        )

    @patch("src.deployment.LOGGER")
    def test_logs_deployment_completion(self, logger):
        process = Mock()
        process.wait.return_value = 0
        registry = deployment.DeploymentRegistry()

        registry._monitor("/rms", process)

        logger.info.assert_called_once_with(
            "Deployment completed for %r",
            "/rms",
        )


if __name__ == "__main__":
    unittest.main()
