import sys
import types
import unittest
from unittest.mock import MagicMock, patch


config_module = types.ModuleType("src.config")
config_module.HOST = "127.0.0.1"
config_module.PORT = 18765
config_module.REQUEST_TIMEOUT = 10
config_module.WEBHOOKS = {}
sys.modules["src.config"] = config_module

import listener


class ListenerTests(unittest.TestCase):
    @patch("listener.LOGGER")
    @patch("listener.HTTPServer")
    @patch("listener.configure_logging")
    def test_main_serves_until_keyboard_interrupt(
        self,
        configure_logging,
        http_server_class,
        logger,
    ):
        server = MagicMock()
        server.__enter__.return_value = server
        server.serve_forever.side_effect = KeyboardInterrupt
        http_server_class.return_value = server

        listener.main()

        configure_logging.assert_called_once_with()
        http_server_class.assert_called_once_with(
            (listener.HOST, listener.PORT),
            listener.WebhookHandler,
        )
        server.serve_forever.assert_called_once_with()
        logger.info.assert_any_call("Listener started on port %s", listener.PORT)
        logger.info.assert_any_call("Listener shutting down")


if __name__ == "__main__":
    unittest.main()
