import logging
from pathlib import Path
from datetime import date, datetime, timedelta

LOGGER_NAME = "webhook-listener"
PROJECT_DIRECTORY = Path(__file__).resolve().parent.parent
LOG_DIRECTORY = PROJECT_DIRECTORY / "logs"
LOG_RETENTION_DAYS = 30
LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

class DailyFileHandler(logging.Handler):
    def __init__(self, directory, retention_days):
        super().__init__()

        if retention_days < 1:
            raise ValueError("retention_days must be at least 1")

        self.directory = Path(directory)
        self.retention_days = retention_days
        self.current_date = None
        self.stream = None
        self.terminator = "\n"

        self.directory.mkdir(parents=True, exist_ok=True)
        self._switch_file(datetime.now().date())

    def _switch_file(self, current_date):
        log_path = self.directory / f"{current_date.isoformat()}.log"
        new_stream = log_path.open("a", encoding="utf-8")
        old_stream = self.stream

        self.stream = new_stream
        self.current_date = current_date

        if old_stream is not None:
            old_stream.close()

        self._remove_expired_files(current_date)

    def _remove_expired_files(self, current_date):
        first_retained_date = current_date - timedelta(
            days=self.retention_days - 1
        )

        for log_path in self.directory.glob("*.log"):
            try:
                file_date = date.fromisoformat(log_path.stem)
            except ValueError:
                continue

            if file_date < first_retained_date:
                try:
                    log_path.unlink()
                except OSError:
                    continue

    def emit(self, record):
        try:
            current_date = datetime.now().date()

            if current_date != self.current_date:
                self._switch_file(current_date)

            message = self.format(record)
            self.stream.write(message + self.terminator)
            self.flush()
        except Exception:
            self.handleError(record)

    def flush(self):
        if self.stream is not None:
            self.stream.flush()

    def close(self):
        if self.stream is not None:
            self.stream.close()
            self.stream = None

        super().close()

def configure_logging():
    logger = logging.getLogger(LOGGER_NAME)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
    )

    file_handler = DailyFileHandler(LOG_DIRECTORY, LOG_RETENTION_DAYS)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
