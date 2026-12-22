import os
from pathlib import Path
from dotenv import load_dotenv

ENV_FILE = Path(__file__).resolve().with_name(".env")
load_dotenv(ENV_FILE)

PORT = 18765
WEBHOOKS = {
    "/rms": {
        "secret": os.environ["RMS_WEBHOOK_SECRET"],
        "script": os.environ["RMS_DEPLOY_PATH"],
    },
    "/queueing-system": {
        "secret": os.environ["QUEUEING_WEBHOOK_SECRET"],
        "script": os.environ["QUEUEING_DEPLOY_PATH"],
    },
    "/ctu_pm": {
        "secret": os.environ["PM_WEBHOOK_SECRET"],
        "script": os.environ["PM_DEPLOY_PATH"],
    },
    "/ctu_clearance": {
        "secret": os.environ["CLEARANCE_WEBHOOK_SECRET"],
        "script": os.environ["CLEARANCE_DEPLOY_PATH"],
    },
}
