import subprocess
import logging
from typing import List, Dict, Union

logger = logging.getLogger(__name__)
#Shell command that captures output
def run_command(cmd: List[str], cwd: str = ".") -> Dict[str, Union[bool, str]]:
    logger.info(f"Running command: {' '.join(cmd)} in {cwd}")

    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        full_log = f"{result.stdout}\n{result.stderr}".strip()

        if result.returncode == 0:
            return {"success": True, "logs": full_log}
        
        logger.warning(f"Command failed with code {result.returncode}")
        return {"success": False, "logs": full_log}

    except subprocess.TimeoutExpired:
        logger.error("Command timed out")
        return {"success": False, "logs": "Error: Process timed out after 5 minutes."}
        
    except Exception as e:
        logger.exception("Unexpected error running command")
        return {"success": False, "logs": str(e)}