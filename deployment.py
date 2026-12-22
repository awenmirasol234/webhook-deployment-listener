import sys
import subprocess
from pathlib import Path

def execute_deployment(deploy_script):
    subprocess.Popen(
        [sys.executable, str(deploy_script)],
        cwd=deploy_script.parent,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True
    )