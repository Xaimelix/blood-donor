import time
from typing import Any, Dict, Optional

from SMS import send_sms


class SMSMessageService:
    """
    Lightweight wrapper around the p1sms.ru transport to keep API handlers
    independent from the transport implementation.
    """

    def __init__(self, default_sender: str = "VIRTA"):
        self.default_sender = default_sender

    def send_message(
        self,
        phone_number: str,
        message: str,
        scheduled_at: Optional[int] = None,
    ) -> Dict[str, Any]:
        planned_at = scheduled_at or int(time.time())
        return send_sms(phone_number, message, planned_at)


