import logging
import requests

_logger = logging.getLogger(__name__)


class TrackingService:
    """Carrier abstraction.

    The requirements document mentions both USPS and UPS. This service keeps a
    neutral interface so either carrier can be plugged in later.
    """

    def __init__(self, carrier="usps", api_key=None, base_url=None, timeout=20):
        self.carrier = carrier
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout

    def fetch_status(self, tracking_number):
        if not tracking_number:
            return {"status": "pending", "raw_payload": "", "message": "No tracking number"}

        # Placeholder implementation. Replace with real USPS/UPS auth flow.
        if not self.base_url or not self.api_key:
            return {
                "status": "pending",
                "raw_payload": "",
                "message": "Tracking API credentials are not configured",
            }

        headers = {"Authorization": f"Bearer {self.api_key}"}
        url = f"{self.base_url.rstrip('/')}/track/{tracking_number}"
        try:
            resp = requests.get(url, headers=headers, timeout=self.timeout)
            resp.raise_for_status()
            payload = resp.json()
            return {
                "status": payload.get("status", "pending").lower(),
                "raw_payload": payload,
                "message": payload.get("message", ""),
            }
        except Exception as exc:
            _logger.exception("Tracking lookup failed for %s", tracking_number)
            return {
                "status": "exception",
                "raw_payload": str(exc),
                "message": "Tracking lookup failed",
            }
