"""Configuration loader for NetConfidant."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AppConfig:
    """Runtime settings for NETCONF target device and Webex Teams integration."""

    mode: str = "sim"
    netconf_host: str = "sandbox-iosxe-latest-1.cisco.com"
    netconf_port: int = 830
    netconf_user: str = "developer"
    netconf_pass: str = "C1sco12345"
    netconf_device_params: str = "csr"
    webex_access_token: str = ""
    webex_room_id: str = ""
    webex_room_name: str = "SE Operations - L1 & L2 Support"

    @classmethod
    def from_env(cls, mode_override: str | None = None) -> "AppConfig":
        """Load configuration from environment variables with safe defaults."""
        mode = (mode_override or os.getenv("NETCONFIDANT_MODE", "sim")).strip().lower()
        if mode not in {"sim", "live"}:
            mode = "sim"
        return cls(
            mode=mode,
            netconf_host=os.getenv("NETCONF_HOST", "sandbox-iosxe-latest-1.cisco.com"),
            netconf_port=int(os.getenv("NETCONF_PORT", "830")),
            netconf_user=os.getenv("NETCONF_USER", "developer"),
            netconf_pass=os.getenv("NETCONF_PASS", "C1sco12345"),
            netconf_device_params=os.getenv("NETCONF_DEVICE_PARAMS", "csr"),
            webex_access_token=os.getenv("WEBEX_ACCESS_TOKEN", ""),
            webex_room_id=os.getenv("WEBEX_ROOM_ID", ""),
            webex_room_name=os.getenv("WEBEX_ROOM_NAME", "SE Operations - L1 & L2 Support"),
        )
