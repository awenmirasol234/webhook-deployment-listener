import logging
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import date, timedelta

from src.logging_config import (
    DailyFileHandler,
    LOGGER_NAME,
    configure_logging,
)


class DailyFileHandlerTests(unittest.TestCase):
    def test_rejects_non_positive_retention(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "at least 1"):
                DailyFileHandler(directory, 0)

    def test_writes_log_record_to_current_date_file(self):
        with tempfile.TemporaryDirectory() as directory:
            handler = DailyFileHandler(directory, 30)
            logger = logging.getLogger("daily-file-test")
            logger.handlers = []
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)

            try:
                logger.info("deployment accepted")

                log_files = list(Path(directory).glob("*.log"))
                self.assertEqual(len(log_files), 1)
                self.assertIn("deployment accepted", log_files[0].read_text())
            finally:
                logger.removeHandler(handler)
                handler.close()

    def test_removes_logs_older_than_retention_window(self):
        with tempfile.TemporaryDirectory() as directory:
            handler = DailyFileHandler(directory, 3)
            try:
                current_date = date(2026, 1, 10)
                expired_file = Path(directory) / "2026-01-06.log"
                retained_file = Path(directory) / "2026-01-08.log"
                invalid_file = Path(directory) / "not-a-date.log"
                expired_file.touch()
                retained_file.touch()
                invalid_file.touch()

                handler._remove_expired_files(current_date)

                self.assertFalse(expired_file.exists())
                self.assertTrue(retained_file.exists())
                self.assertTrue(invalid_file.exists())
            finally:
                handler.close()

    def test_switch_file_closes_previous_stream(self):
        with tempfile.TemporaryDirectory() as directory:
            handler = DailyFileHandler(directory, 30)
            try:
                previous_stream = handler.stream
                next_date = handler.current_date + timedelta(days=1)
                handler._switch_file(next_date)

                self.assertTrue(previous_stream.closed)
                self.assertEqual(handler.current_date, next_date)
                self.assertEqual(
                    handler.stream.name,
                    str(Path(directory) / f"{next_date.isoformat()}.log"),
                )
            finally:
                handler.close()

    def test_emit_rotates_when_date_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            handler = DailyFileHandler(directory, 30)
            next_date = handler.current_date + timedelta(days=1)
            record = logging.makeLogRecord({"msg": "next day", "args": ()})

            try:
                with patch("src.logging_config.datetime") as datetime_class:
                    datetime_class.now.return_value.date.return_value = next_date
                    handler.emit(record)

                self.assertEqual(handler.current_date, next_date)
                next_log = Path(directory) / f"{next_date.isoformat()}.log"
                self.assertIn("next day", next_log.read_text())
            finally:
                handler.close()


class LoggingConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.logger = logging.getLogger(LOGGER_NAME)
        self.original_handlers = self.logger.handlers[:]
        for handler in self.logger.handlers:
            self.logger.removeHandler(handler)
            handler.close()

    def tearDown(self):
        for handler in self.logger.handlers:
            self.logger.removeHandler(handler)
            handler.close()

        for handler in self.original_handlers:
            self.logger.addHandler(handler)

    def test_configure_logging_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory, patch(
            "src.logging_config.LOG_DIRECTORY",
            Path(directory),
        ):
            try:
                first_logger = configure_logging()
                first_handlers = first_logger.handlers[:]
                second_logger = configure_logging()

                self.assertIs(first_logger, second_logger)
                self.assertEqual(second_logger.handlers, first_handlers)
                self.assertEqual(len(second_logger.handlers), 2)
            finally:
                for handler in self.logger.handlers[:]:
                    self.logger.removeHandler(handler)
                    handler.close()


if __name__ == "__main__":
    unittest.main()
