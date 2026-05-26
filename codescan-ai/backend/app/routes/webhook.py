import hashlib
import hmac
import os
import logging
from typing import Optional
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()
logger = logging.getLogger(__name__)

GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET", "")


def _verify_signature(payload: bytes, signature_header: Optional[str]) -> None:
    if not signature_header:
        raise HTTPException(status_code=401, detail="Missing X-Hub-Signature-256 header")

    if not signature_header.startswith("sha256="):
        raise HTTPException(status_code=401, detail="Invalid signature format")

    expected = hmac.new(
        GITHUB_WEBHOOK_SECRET.encode(), payload, hashlib.sha256
    ).hexdigest()
    received = signature_header.removeprefix("sha256=")

    if not hmac.compare_digest(expected, received):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")


@router.post("/webhook")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    payload_bytes = await request.body()
    signature = request.headers.get("X-Hub-Signature-256")
    _verify_signature(payload_bytes, signature)

    event = request.headers.get("X-GitHub-Event", "")
    payload = await request.json()

    if event == "pull_request":
        action = payload.get("action", "")
        if action in ("opened", "synchronize"):
            pr = payload["pull_request"]
            repo = payload["repository"]
            installation = payload.get("installation", {})

            pull_number = pr["number"]
            pr_title = pr.get("title", "")
            repo_full_name = repo["full_name"]
            installation_id = installation.get("id")

            if not installation_id:
                logger.warning("No installation ID in payload; skipping review")
                return {"status": "skipped", "reason": "no installation_id"}

            from ..review import run_review_pipeline

            background_tasks.add_task(
                run_review_pipeline,
                repo_full_name,
                pull_number,
                installation_id,
                pr_title,
            )
            logger.info("Review queued for %s#%d", repo_full_name, pull_number)
            return {"status": "review_queued"}

    return {"status": "ignored"}
