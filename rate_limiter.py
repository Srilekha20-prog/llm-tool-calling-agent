
import time
import math

from collections import defaultdict, deque
from threading import Lock


# Rate limit configuration
MAX_REQUESTS = 3
WINDOW_SECONDS = 60


# Store request timestamps for each client
request_history = defaultdict(deque)

rate_limit_lock = Lock()


def check_rate_limit(client_ip: str):

    current_time = time.monotonic()

    with rate_limit_lock:

        history = request_history[client_ip]

        # Remove expired request timestamps
        while history and (
            current_time - history[0]
            >= WINDOW_SECONDS
        ):

            history.popleft()

        # Reject requests exceeding the limit
        if len(history) >= MAX_REQUESTS:

            retry_after = math.ceil(
                WINDOW_SECONDS -
                (current_time - history[0])
            )

            return {
                "allowed": False,
                "remaining_requests": 0,
                "retry_after": max(1, retry_after)
            }

        # Record the accepted request
        history.append(current_time)

        return {
            "allowed": True,
            "remaining_requests": (
                MAX_REQUESTS - len(history)
            ),
            "retry_after": 0
        }
