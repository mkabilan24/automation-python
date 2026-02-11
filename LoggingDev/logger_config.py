import csv
import functools
import logging
import os
import sys
from datetime import datetime, timedelta

from openpyxl import Workbook


class AppLogger:
    """
    Centralized application logger with export utilities.
    """

    def __init__(
        self,
        log_path="",
        log_file_name="app",
        application_name="My Application",
        level=logging.DEBUG,
    ):
        self.log_path = log_path
        self.log_file_name = log_file_name
        self.application_name = application_name
        self.level = level
        self.log_file_path = os.path.join(log_path, log_file_name + ".log")

        self.logger = self._setup_logger()

    def _setup_logger(self):
        """Configure and return the logger instance."""
        logger = logging.getLogger(self.application_name)
        logger.setLevel(self.level)

        # Prevent duplicate handlers
        if not logger.handlers:
            # File handler
            file_handler = logging.FileHandler(self.log_file_path)
            file_handler.setLevel(logging.DEBUG)

            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)

            # Formatter
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )

            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)

            logger.addHandler(file_handler)
            logger.addHandler(console_handler)

        return logger

    # ----------------------------
    # Export utilities
    # ----------------------------

    def log_to_csv(self):
        """
        Convert the log file to a CSV file.
        """
        csv_log_file_path = os.path.join(self.log_path, self.log_file_name + ".csv")
        with open(self.log_file_path, "r", encoding="utf-8") as infile, open(
            csv_log_file_path, "w", newline="", encoding="utf-8"
        ) as outfile:
            writer = csv.writer(outfile)
            writer.writerow(["timestamp", "logger_name", "level", "message"])

            for line in infile:
                parts = line.strip().split(" - ", 3)
                if len(parts) == 4:
                    writer.writerow(parts)

    def log_to_xlsx(self):
        """
        Convert the log file to an XLSX file.
        """
        wb = Workbook()
        ws = wb.active
        ws.append(["timestamp", "logger_name", "level", "message"])
        xlsx_log_file_path = os.path.join(self.log_path, self.log_file_name + ".xlsx")
        with open(self.log_file_path, "r", encoding="utf-8") as infile:
            for line in infile:
                parts = line.strip().split(" - ", 3)
                if len(parts) == 4:
                    ws.append(parts)

        wb.save(xlsx_log_file_path)

    # ----------------------------
    # Decorator
    # ----------------------------

    def log_function_call(self, func):
        """
        Decorator to log function calls and exceptions.
        """

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            self.logger.info(f"Calling function '{func.__name__}'")
            try:
                result = func(*args, **kwargs)
                self.logger.info(f"Function '{func.__name__}' executed.")
                return result
            except Exception as e:
                self.logger.exception(f"Exception raised in '{func.__name__}': {e}")
                raise

        return wrapper

    def clear_logs_older_than(self, days: int, update_exports_if_exist: bool = True):
        """
        Remove log entries older than the specified number of days.

        Args:
            days: Keep logs newer than this many days.
            update_exports_if_exist: Regenerate CSV/XLSX if they already exist.
        """
        if not os.path.exists(self.log_file_path):
            return

        cutoff_date = datetime.now() - timedelta(days=days)
        kept_lines = []

        with open(self.log_file_path, "r", encoding="utf-8") as infile:
            for line in infile:
                parts = line.strip().split(" - ", 3)
                if len(parts) != 4:
                    continue

                timestamp_str = parts[0]

                try:
                    log_time = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S,%f")
                    if log_time >= cutoff_date:
                        kept_lines.append(line)
                except ValueError:
                    # Skip malformed lines
                    continue

        # Rewrite log file with filtered entries
        with open(self.log_file_path, "w", encoding="utf-8") as outfile:
            outfile.writelines(kept_lines)

        # Update exports if requested
        if update_exports_if_exist:
            csv_path = os.path.join(self.log_path, self.log_file_name + ".csv")
            xlsx_path = os.path.join(self.log_path, self.log_file_name + ".xlsx")

            if os.path.exists(csv_path):
                self.log_to_csv()

            if os.path.exists(xlsx_path):
                self.log_to_xlsx()

    def clear_all_logs(self, reset_exports: bool = True):
        """
        Completely clears the .log file.

        Args:
            reset_exports:
                True  -> Also reset CSV and XLSX files
                False -> Leave export files untouched
        """

        # Clear the log file
        if os.path.exists(self.log_file_path):
            with open(self.log_file_path, "w", encoding="utf-8") as f:
                f.write("")

        # Reset export files if requested
        if reset_exports:
            csv_path = os.path.join(self.log_path, self.log_file_name + ".csv")
            xlsx_path = os.path.join(self.log_path, self.log_file_name + ".xlsx")

            # Reset CSV
            if os.path.exists(csv_path):
                with open(csv_path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)

            # Reset XLSX
            if os.path.exists(xlsx_path):
                wb = Workbook()
                ws = wb.active
                wb.save(xlsx_path)


if __name__ == "__main__":
    app_logger = AppLogger(
        application_name="My Application",
        log_path=r"C:\Users\iamka\Developer\automation-python\LoggingDev\Logs",
        log_file_name="My logs",
    )

    logger = app_logger.logger

    logger.info("Hello World!")
    logger.debug("This is a debug message.")
    logger.error("This is an error.")
    logger.critical("This is critical!")

    @app_logger.log_function_call
    def divide(a, b):
        return a / b

    try:
        divide(5, 0)
    except ZeroDivisionError:
        pass

    app_logger.log_to_csv()
    app_logger.log_to_xlsx()

    # app_logger.clear_logs_older_than(days=5)
    # app_logger.clear_all_logs()
