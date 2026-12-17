import json
import logging
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "triage_requests.log"

logger = logging.getLogger("ticketpilot_requests")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    file_handler.setFormatter(
        logging.Formatter("%(message)s")
    )

    logger.addHandler(file_handler)


def log_request(
    ticket_id,
    category=None,
    tools_used=None,
    status="success",
    processing_time=0,
    error_type=None
):
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ticket_id": ticket_id,
        "category": category,
        "tools_used": tools_used or [],
        "status": status,
        "processing_time_seconds": round(processing_time, 2),
        "error_type": error_type
    }

    logger.info(json.dumps(log_entry))