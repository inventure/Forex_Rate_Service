import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_file(file_path: str) -> str:
    """Load file"""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found at {file_path}")
    with path.open("r") as file:
        return file.read()
