import sys
import subprocess
from pathlib import Path

class DeploymentRegistry:
    def __init__(self):
        self.processes = {}

    def status(self, route):
        process = self.processes.get(route)

        if process is None:
            return "never_run"

        exit_code = process.poll()

        if exit_code is None:
            return "running"

        if exit_code == 0:
            return "succeeded"

        return "failed"

    def launch(self, route, deploy_script):
        process = self.processes.get(route)

        if process is not None and process.poll() is None:
            return False

        self.processes[route] = subprocess.Popen(
            [sys.executable, str(deploy_script)],
            cwd=deploy_script.parent,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        return True

DEPLOYMENTS = DeploymentRegistry()
