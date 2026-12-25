import logging
import sys
import subprocess
import threading
from pathlib import Path

from src.logging_config import LOGGER_NAME


LOGGER = logging.getLogger(LOGGER_NAME)


class DeploymentRegistry:
    def __init__(self):
        self.processes = {}

    def launch(self, route, deploy_script):
        process = self.processes.get(route)

        if process is not None and process.poll() is None:
            return False

        process = subprocess.Popen(
            [sys.executable, str(deploy_script)],
            cwd=deploy_script.parent,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        self.processes[route] = process

        monitor = threading.Thread(
            target=self._monitor,
            args=(route, process),
            daemon=True,
        )
        monitor.start()
        return True

    def _monitor(self, route, process):
        return_code = process.wait()

        if return_code == 0:
            LOGGER.info("Deployment completed for %r", route)
            return

        LOGGER.error(
            "Deployment failed for %r with exit code %s",
            route,
            return_code,
        )

DEPLOYMENTS = DeploymentRegistry()
