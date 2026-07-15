import time
import uuid

from fastapi import Request
from logger import logger

async def logging_middleware(request: Request, call_next):

    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    start_time = time.time()

    logger.info(f"Request ID: {request_id} | Incoming Request")
    logger.info(f"Request ID: {request_id} | Authentication Started")
    logger.info(f"Request ID: {request_id} | Authentication Skipped")
    logger.info(f"Request ID: {request_id} | Passing request to Business Logic")

    response = await call_next(request)

    process_time = round(time.time() - start_time, 4)

    logger.info(
        f"Request ID: {request_id} | "
        f"Method: {request.method} | "
        f"URL: {request.url.path} | "
        f"Client IP: {request.client.host} | "
        f"Status: {response.status_code} | "
        f"Response Time: {process_time}s"
    )

    logger.info(f"Request ID: {request_id} | Response Sent")
    logger.info(f"Request ID: {request_id} | Log Completed")

    return response