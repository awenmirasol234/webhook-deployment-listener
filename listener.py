import logging
from src.config import HOST, PORT
from http.server import HTTPServer
from src.webhook import WebhookHandler
from src.logging_config import LOGGER_NAME, configure_logging

LOGGER = logging.getLogger(LOGGER_NAME)

def main():
    configure_logging()

    with HTTPServer((HOST, PORT), WebhookHandler) as server:
        LOGGER.info("Listener started on port %s", PORT)

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            LOGGER.info("Listener shutting down")

if __name__ == "__main__":
    main()
