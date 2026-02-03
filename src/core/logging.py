import logging
import sys
from datetime import datetime
from pathlib import Path
from src.core.config import settings


def setup_logging():
    """Configure application logging"""
    handlers = [logging.StreamHandler(sys.stdout)]

    if settings.DEBUG is False:
        try:
            project_root = Path(__file__).parent.parent.parent
            log_dir = project_root / "src" / "logs"
            log_file = log_dir / "sfera_phone_service.log"

            log_dir.mkdir(parents=True, exist_ok=True)

            test_file = log_dir / ".write_test"
            try:
                test_file.touch()
                test_file.unlink()

                file_handler = logging.FileHandler(log_file)
                handlers.append(file_handler)

            except (PermissionError, OSError) as e:
                print(f"Warning: Cannot write to log directory {log_dir}: {e}")
                print("Falling back to console only")

        except Exception as e:
            print(f"Warning: Could not setup file logging: {e}")
            print("Falling back to console only")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=handlers,
    )

    # Don't return logger — just configure logging
    log = logging.getLogger("startup")
    text = "file 'src/logs/sfera_phone_service.log' + terminal" if settings.DEBUG == False else "terminal only" 
    log.info(f"Logging configured (DEBUG={settings.DEBUG}): {text}")



logger = logging.getLogger("sfera")
