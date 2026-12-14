"""Webex Teams notification client for L1 & L2 Support Engineers."""

from dataclasses import dataclass
from datetime import datetime, timezone
import requests
from netconfidant.config import AppConfig
from netconfidant.yang_builder import ChangeRequest

WEBEX_MESSAGES_URL = "https://webexapis.com/v1/messages"


@dataclass
class WebexResult:
    """Outcome of sending the SE notification message."""

    mode: str
    sent: bool
    room_name: str
    markdown_message: str
    status_code: int
    message_id: str


def format_webex_markdown(
    req: ChangeRequest, device_host: str, verified: bool
) -> str:
    """Build a crisp Markdown notification for the Webex SE Teams group (L1 & L2 SEs)."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    status_badge = "✅ VERIFIED" if verified else "⚠️ VERIFICATION INCOMPLETE"
    state_label = "enabled (no shutdown)" if req.loopback_enabled else "disabled (shutdown)"

    return (
        f"### 🤖 NetConfidant Automated Change Notice — {status_badge}\n"
        f"**Ticket:** `{req.ticket_id}` | **L1 Engineer:** {req.engineer_name} | "
        f"**Device:** `{device_host}`\n"
        f"**Timestamp:** {timestamp}\n\n"
        f"**3 YANG/NETCONF `running-config` Updates Applied:**\n"
        f"1. **Interface Description (`{req.primary_interface}`):** `{req.new_description}`\n"
        f"2. **Loopback IPv4 (`{req.loopback_interface}`):** `{req.loopback_ip} / {req.loopback_netmask}`\n"
        f"3. **Admin State (`{req.loopback_interface}`):** `{state_label}`\n\n"
        f"_No L2 escalation required — verified via NETCONF `<get-config source=\"running\"/>`._"
    )


def send_webex_notification(
    cfg: AppConfig, req: ChangeRequest, verified: bool
) -> WebexResult:
    """Send notification to Webex Teams room in live mode, or simulate in sim mode."""
    markdown_msg = format_webex_markdown(req, cfg.netconf_host, verified)

    if cfg.mode != "live":
        return WebexResult(
            mode="sim",
            sent=True,
            room_name=cfg.webex_room_name,
            markdown_message=markdown_msg,
            status_code=200,
            message_id="sim-msg-2026-netconfidant-001",
        )

    if not cfg.webex_access_token or not cfg.webex_room_id:
        raise ValueError(
            "WEBEX_ACCESS_TOKEN and WEBEX_ROOM_ID must be set in .env for live Webex mode."
        )

    headers = {
        "Authorization": f"Bearer {cfg.webex_access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "roomId": cfg.webex_room_id,
        "markdown": markdown_msg,
    }
    resp = requests.post(WEBEX_MESSAGES_URL, json=payload, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    return WebexResult(
        mode="live",
        sent=True,
        room_name=cfg.webex_room_name,
        markdown_message=markdown_msg,
        status_code=resp.status_code,
        message_id=data.get("id", "unknown"),
    )
