import logging
from config import PORT
from http.server import HTTPServer
from logging_config import LOGGER_NAME, configure_logging
from webhook import WebhookHandler

LOGGER = logging.getLogger(LOGGER_NAME)

def main():
    configure_logging()

    with HTTPServer(("0.0.0.0", PORT), WebhookHandler) as server:
        LOGGER.info("Listener started on port %s", PORT)

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            LOGGER.info("Listener shutting down")

if __name__ == "__main__":
    main()
