import os
import logging
from fastapi import FastAPI, Request, HTTPException, status
from app.tasks import handle_pipeline_failure
from app.utils.security import verify_github_signature

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("autodev.api")

app = FastAPI(title="AutoDev CI Agent")

@app.get("/")
def health_check():
    return {"status": "active", "service": "AutoDev Agent"}

@app.post("/webhook")
async def receive_github_event(request: Request):
    secret = os.getenv("GITHUB_WEBHOOK_SECRET")
    signature = request.headers.get("X-Hub-Signature-256")
    body_bytes = await request.body()

    if not verify_github_signature(body_bytes, secret, signature):
        logger.warning("Unauthorized webhook attempt blocked.")
        raise HTTPException(status_code=403, detail="Invalid signature")

    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    if "zen" in payload:
        logger.info("Ping received from GitHub.")
        return {"message": "Pong"}

    if "workflow_job" in payload:
        job = payload["workflow_job"]
        
        if job["status"] == "completed" and job["conclusion"] == "failure":
            repo_url = payload["repository"]["clone_url"]
            branch = job.get("head_branch") or payload["repository"]["default_branch"]
            commit_sha = job["head_sha"]

            logger.info(f"Detected build failure in {payload['repository']['full_name']}")

            task = handle_pipeline_failure.delay(repo_url, branch, commit_sha)

            return {"status": "dispatched", "task_id": str(task.id)}

    return {"status": "ignored", "reason": "Not a failure event"}