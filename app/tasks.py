import os
import shutil
import logging
from celery import Celery
from app.core.runner import run_command
from app.core.parser import parse_logs
logger = logging.getLogger(__name__)

celery = Celery(
    'autodev',
    broker=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('REDIS_URL', 'redis://localhost:6379/0')
)

@celery.task(bind=True, max_retries=1)
def handle_pipeline_failure(self, repo_url: str, branch: str, commit_sha: str):
    task_id = self.request.id
    work_dir = f"/tmp/repos/{task_id}"

    logger.info(f"Starting AutoDev Agent for {repo_url} on {branch}")

    try:
        logger.info(f"Cloning into {work_dir}...")
        os.makedirs(work_dir, exist_ok=True)
        
        run_command(["git", "clone", "--branch", branch, repo_url, "."], cwd=work_dir)
        
        build_cmd = ["npm", "run", "build"] 
        build_result = run_command(build_cmd, cwd=work_dir)

        if build_result["success"]:
            logger.info("Build passed. No action needed.")
            return "Build Passed"

        logger.info("Build failed.")
        error_ctx = parse_logs(build_result["logs"])

        if not error_ctx:
            logger.warning("Build failed but no specific error pattern matched.")
            return "Unknown Failure"

        logger.info(f"Detected Error in {error_ctx.file}:{error_ctx.line}")

        logger.info(f"Send this context to OpenAI: {error_ctx.message}")
        
        return f"Agent identified error in {error_ctx.file}"

    except Exception as e:
        logger.exception("Agent Failure")
        raise self.retry(exc=e, countdown=60)
        
    finally:
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
            logger.info(f"Cleaned up {work_dir}")