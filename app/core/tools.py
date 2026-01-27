import os
import logging

logger = logging.getLogger(__name__)

def _is_safe_path(base_dir: str, target_path: str) -> bool:
    abs_base = os.path.abspath(base_dir)
    abs_target = os.path.abspath(os.path.join(base_dir, target_path))
    return abs_target.startswith(abs_base)

def read_file(repo_path: str, file_path: str) -> str:
    if not _is_safe_path(repo_path, file_path):
        return "Error: Path outside sandbox."
    
    try:
        with open(os.path.join(repo_path, file_path), "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"

def write_file(repo_path: str, file_path: str, content: str) -> str:
    if not _is_safe_path(repo_path, file_path):
        return "Error: Path outside sandbox."
    
    try:
        full_path = os.path.join(repo_path, file_path)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to {file_path}"
    except Exception as e:
        return f"Error writing file: {e}"