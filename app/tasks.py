import os
import shutil
import logging
from celery import Celery
from app.core.runner import run_command
from app.core.parser import parse_logs
from app.core.llm import generate_fix

logger = logging.getLogger(__name__)

celery = Celery(
    'autodev',
    broker=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('REDIS_URL', 'redis://localhost:6379/0')
)

def _setup_git_identity(cwd: str):
    """Configures the git user identity for commits."""
    run_command(["git", "config", "user.name", "AutoDev Agent"], cwd=cwd)
    run_command(["git", "config", "user.email", "agent@autodev.bot"], cwd=cwd)

@celery.task(bind=True, max_retries=1)
def handle_pipeline_failure(self, repo_url: str, branch: str, commit_sha: str):
    task_id = self.request.id
    work_dir = f"/tmp/repos/{task_id}"

    logger.info(f"Starting AutoDev Agent for {repo_url} on {branch}")

    try:
        logger.info(f"Cloning repository into {work_dir}")
        os.makedirs(work_dir, exist_ok=True)
        
        run_command(["git", "clone", "--branch", branch, repo_url, "."], cwd=work_dir)
        
        build_cmd = ["npm", "run", "build"] 
        build_result = run_command(build_cmd, cwd=work_dir)

        if build_result["success"]:
            logger.info("Build passed successfully. No action required.")
            return "Build Passed"

        logger.info("Build failed. Analyzing logs.")
        error_ctx = parse_logs(build_result["logs"])

        if not error_ctx:
            logger.warning("Build failed but could not extract a specific error pattern.")
            return "Unknown Failure"

        logger.info(f"Detected error in {error_ctx.file}:{error_ctx.line}")
        logger.info("Engaging AI for code remediation.")
        
        fix_summary = generate_fix(error_ctx, work_dir)
        logger.info(f"AI Agent finished: {fix_summary}")

        logger.info("Verifying the fix with a rebuild.")
        verify_result = run_command(build_cmd, cwd=work_dir)

        if verify_result["success"]:
            logger.info("Fix verified. Preparing to push changes.")
            
            _setup_git_identity(work_dir)
            run_command(["git", "add", "."], cwd=work_dir)
            run_command(
                ["git", "commit", "-m", f"fix: AutoDev repaired {os.path.basename(error_ctx.file)}"], 
                cwd=work_dir
            )
            
            push_result = run_command(["git", "push"], cwd=work_dir)
            
            if push_result["success"]:
                logger.info("Code pushed successfully.")
                return "Fixed and Pushed"
            else:
                logger.error("Failed to push fix to remote.")
                return "Fixed but Push Failed"
        else:
            logger.warning("Proposed fix failed to resolve the build error.")
            return "Fix Failed Verification"

    except Exception as e:
        logger.exception("Critical Agent Failure")
        raise self.retry(exc=e, countdown=60)
        
    finally:
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
            logger.info(f"Cleaned up workspace {work_dir}")