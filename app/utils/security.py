import hmac
import hashlib
import logging
from typing import Optional

logger = logging.getLogger(__name__)

def verify_github_signature(payload: bytes, secret: str, signature_header: Optional[str]) -> bool:
    if not signature_header:
        logger.warning("Request missing signature header.")
        return False

    if not secret:
        logger.error("GITHUB_WEBHOOK_SECRET is not set in environment.")
        return False

    if not signature_header.startswith("sha256="):
        return False

    try:
        msg_digest = hmac.new(
            key=secret.encode(), 
            msg=payload, 
            digestmod=hashlib.sha256
        ).hexdigest()

        expected_signature = f"sha256={msg_digest}"

        return hmac.compare_digest(expected_signature, signature_header)

    except Exception:
        logger.exception("Signature verification crashed")
        return False