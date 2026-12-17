from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

from guarded_ticket_agent import process_ticket
from rate_limiter import check_rate_limit
from request_logger import log_request

import asyncio
import time


app = FastAPI(
    title="TicketPilot API",
    description="RAG-enabled AI customer support ticket triage system",
    version="4.0.0"
)

AGENT_TIMEOUT = 120
active_task = None


# Input validation
class TicketRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    ticket_id: str = Field(
        ..., min_length=1, max_length=50
    )

    subject: str = Field(
        ..., min_length=1, max_length=200
    )

    body: str = Field(
        ..., min_length=1, max_length=5000
    )

    customer_email: Optional[str] = Field(
        default=None, max_length=254
    )

    order_id: Optional[str] = Field(
        default=None, max_length=50
    )


# Validation error handler
@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):

    errors = [
        {
            "field": ".".join(
                str(item) for item in error["loc"]
            ),
            "message": error["msg"]
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={
            "status": "error",
            "error_type": "validation_error",
            "message": "Invalid ticket information.",
            "errors": errors
        }
    )


# Home endpoint
@app.get("/")
def home():

    return {
        "message": "Welcome to TicketPilot API",
        "status": "running",
        "version": "4.0.0",
        "documentation": "/docs"
    }


# Main triage endpoint
@app.post("/triage")
async def triage_ticket(
    ticket: TicketRequest,
    request: Request
):

    global active_task

    start_time = time.perf_counter()

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    rate_limit = check_rate_limit(client_ip)

    # Rate limiting
    if not rate_limit["allowed"]:

        log_request(
            ticket_id=ticket.ticket_id,
            status="rejected",
            processing_time=time.perf_counter() - start_time,
            error_type="rate_limit_exceeded"
        )

        raise HTTPException(
            status_code=429,
            headers={
                "Retry-After": str(
                    rate_limit["retry_after"]
                )
            },
            detail={
                "status": "error",
                "error_type": "rate_limit_exceeded",
                "message": "Too many requests. Please try again later."
            }
        )

    # Prevent overlapping agent executions
    if active_task is not None and not active_task.done():

        log_request(
            ticket_id=ticket.ticket_id,
            status="rejected",
            processing_time=time.perf_counter() - start_time,
            error_type="agent_busy"
        )

        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "error_type": "agent_busy",
                "message": "The agent is processing another ticket. Please try again later."
            }
        )

    result = {}

    try:

        ticket_data = ticket.model_dump()

        ticket_data["customer_email"] = (
            ticket.customer_email or "Not provided"
        )

        active_task = asyncio.create_task(
            asyncio.to_thread(
                process_ticket,
                ticket_data
            )
        )

        def consume_exception(completed_task):

            if not completed_task.cancelled():
                completed_task.exception()

        active_task.add_done_callback(
            consume_exception
        )

        result = await asyncio.wait_for(
            asyncio.shield(active_task),
            timeout=AGENT_TIMEOUT
        )

        # Agent failure checks
        if result.get("error"):
            raise RuntimeError(
                "Agent execution failed."
            )

        if result.get("tool_errors"):
            raise RuntimeError(
                "Agent tool execution failed."
            )

        if result.get("safety_cap_hit"):
            raise RuntimeError(
                "Agent safety limit reached."
            )

        if not result.get("reply"):
            raise RuntimeError(
                "Agent returned an empty reply."
            )

        latency = round(
            time.perf_counter() - start_time,
            2
        )

        # Record successful request
        log_request(
            ticket_id=ticket.ticket_id,
            category=result.get("category"),
            tools_used=result.get("tools_called", []),
            status="success",
            processing_time=latency
        )

        return {
            "status": "success",
            "ticket_id": result["ticket_id"],
            "category": result["category"],
            "reply": result["reply"],
            "tools_used": result.get(
                "tools_called", []
            ),
            "tool_rounds": result.get(
                "tool_rounds", 0
            ),
            "retrieval_called": result.get(
                "retrieval_called", False
            ),
            "policy_sources": result.get(
                "policy_sources", []
            ),
            "citation_status": result.get(
                "citation_status"
            ),
            "review_required": result.get(
                "review_required", False
            ),
            "safety_cap_hit": result.get(
                "safety_cap_hit", False
            ),
            "confidence_level": result.get(
                "confidence_level"
            ),
            "guardrail_triggered": result.get(
                "guardrail_triggered", False
            ),
            "guardrail_reasons": result.get(
                "guardrail_reasons", []
            ),
            "escalated_to_human": result.get(
                "escalated_to_human", False
            ),
            "processing_time_seconds": latency
        }

    # Timeout handling
    except asyncio.TimeoutError:

        log_request(
            ticket_id=ticket.ticket_id,
            status="failed",
            processing_time=time.perf_counter() - start_time,
            error_type="agent_timeout"
        )

        raise HTTPException(
            status_code=504,
            detail={
                "status": "error",
                "error_type": "agent_timeout",
                "ticket_id": ticket.ticket_id,
                "message": "Ticket processing exceeded the allowed waiting time."
            }
        )

    # General error handling
    except Exception as error:

        log_request(
            ticket_id=ticket.ticket_id,
            category=result.get("category"),
            tools_used=result.get("tools_called", []),
            status="failed",
            processing_time=time.perf_counter() - start_time,
            error_type="agent_failure"
        )

        print(
            "Ticket processing error:",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "error_type": "agent_failure",
                "ticket_id": ticket.ticket_id,
                "message": "Unable to process the ticket safely. Please try again later or contact human support."
            }
        )