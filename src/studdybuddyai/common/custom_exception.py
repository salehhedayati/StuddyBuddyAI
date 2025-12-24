from __future__ import annotations
import sys

class CustomException(Exception):
    """Base exception with automatic file/line context when raised."""

    def __init__(self, message: str = "An error occurred", original_exc: Exception | None = None):
        self.original_exc = original_exc
        self.file_name = "Unknown File"
        self.line_number = "Unknown Line"

        # Try to get context from current exception
        _, _, tb = sys.exc_info()
        if tb:
            self.file_name = tb.tb_frame.f_code.co_filename
            self.line_number = tb.tb_lineno

        detail = str(original_exc) if original_exc else "None"
        full_msg = f"{message} | Error: {detail} | File: {self.file_name} | Line: {self.line_number}"

        super().__init__(full_msg)

# try:
#     result = 1 / 0
# except Exception as e:
#     raise CustomException("Failed to process user prompt", original_exc=e) from e