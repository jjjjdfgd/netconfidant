"""5-Step NETCONF + YANG + Webex Automation Workflow for L1 Support Engineers."""

from dataclasses import dataclass, field
import difflib
from netconfidant.config import AppConfig
from netconfidant.netconf_client import NetconfDriver, create_netconf_client
from netconfidant.webex_notifier import WebexResult, send_webex_notification
from netconfidant.yang_builder import (
    ChangeRequest,
    build_description_edit_xml,
    build_interface_enabled_edit_xml,
    build_loopback_ip_edit_xml,
    parse_interfaces_from_xml,
)


@dataclass
class ChangeVerification:
    """Verification result for one of the 3 running-config changes."""

    name: str
    yang_path: str
    expected: str
    actual: str
    passed: bool


@dataclass
class WorkflowResult:
    """Complete output of all 5 operational steps for UI, CLI, and Rubric evidence."""

    mode: str
    device_host: str
    before_xml: str
    before_interfaces: list[dict]
    edit_payloads: list[dict]
    rpc_replies: list[str]
    verifications: list[ChangeVerification]
    all_verified: bool
    after_xml: str
    after_interfaces: list[dict]
    unified_diff: str
    webex_result: WebexResult
    step_logs: list[str] = field(default_factory=list)


def run_automation_workflow(
    req: ChangeRequest,
    cfg: AppConfig,
    client: NetconfDriver | None = None,
) -> WorkflowResult:
    """Execute all 5 Project Activity 5 operational objectives end-to-end."""
    req.validate()
    driver = client or create_netconf_client(cfg)
    logs: list[str] = []

    # Step 1: Verify the current running-config
    logs.append("[Step 1/5] Fetching current running-config via NETCONF <get-config>...")
    before_xml = driver.get_running_interfaces_xml()
    before_interfaces = parse_interfaces_from_xml(before_xml)
    logs.append(f"[Step 1/5] Retrieved {len(before_interfaces)} interfaces from running-config.")

    # Step 2: Make three changes to the configuration
    logs.append("[Step 2/5] Applying 3 YANG-modeled <edit-config> changes to running-config...")
    payloads = [
        {
            "title": f"Change 1: Update {req.primary_interface} Description",
            "yang_path": f"/if:interfaces/if:interface[name='{req.primary_interface}']/if:description",
            "xml": build_description_edit_xml(req.primary_interface, req.new_description),
        },
        {
            "title": f"Change 2: Configure {req.loopback_interface} IPv4 Address",
            "yang_path": f"/if:interfaces/if:interface[name='{req.loopback_interface}']/ip:ipv4/ip:address",
            "xml": build_loopback_ip_edit_xml(
                req.loopback_interface, req.loopback_ip, req.loopback_netmask
            ),
        },
        {
            "title": f"Change 3: Set {req.loopback_interface} Admin State (enabled)",
            "yang_path": f"/if:interfaces/if:interface[name='{req.loopback_interface}']/if:enabled",
            "xml": build_interface_enabled_edit_xml(
                req.loopback_interface, req.loopback_enabled
            ),
        },
    ]

    rpc_replies: list[str] = []
    for item in payloads:
        reply = driver.edit_running_config(item["xml"])
        rpc_replies.append(reply)
        if "<ok" not in reply:
            raise RuntimeError(f"NETCONF <edit-config> failed for {item['title']}: {reply}")
        logs.append(f"[Step 2/5] Applied {item['title']} -> <ok/>")

    # Step 4 (needed for Step 3 & 4): Re-fetch running-config after changes
    logs.append("[Step 3/5] Verifying each of the 3 configuration changes...")
    after_xml = driver.get_running_interfaces_xml()
    after_interfaces = parse_interfaces_from_xml(after_xml)

    verifications = _verify_changes(req, after_interfaces)
    all_verified = all(v.passed for v in verifications)
    for v in verifications:
        status = "PASS" if v.passed else "FAIL"
        logs.append(f"[Step 3/5] {v.name}: {status} (expected={v.expected!r}, actual={v.actual!r})")

    # Step 4: Verify the new running-config (Before vs After Diff)
    logs.append("[Step 4/5] Computing Before vs. After running-config diff...")
    diff_lines = difflib.unified_diff(
        before_xml.splitlines(),
        after_xml.splitlines(),
        fromfile="running-config (BEFORE)",
        tofile="running-config (AFTER)",
        lineterm="",
    )
    unified_diff = "\n".join(diff_lines)
    logs.append("[Step 4/5] New running-config verified and diff generated.")

    # Step 5: Send notification message to WebEx SE Teams group (L1 and L2 SEs)
    logs.append(f"[Step 5/5] Sending Webex Teams notification to '{cfg.webex_room_name}'...")
    webex_result = send_webex_notification(cfg, req, all_verified)
    logs.append(
        f"[Step 5/5] Webex notification delivered (HTTP {webex_result.status_code}, id={webex_result.message_id})."
    )

    return WorkflowResult(
        mode=cfg.mode,
        device_host=cfg.netconf_host,
        before_xml=before_xml,
        before_interfaces=before_interfaces,
        edit_payloads=payloads,
        rpc_replies=rpc_replies,
        verifications=verifications,
        all_verified=all_verified,
        after_xml=after_xml,
        after_interfaces=after_interfaces,
        unified_diff=unified_diff,
        webex_result=webex_result,
        step_logs=logs,
    )


def _verify_changes(
    req: ChangeRequest, after_interfaces: list[dict]
) -> list[ChangeVerification]:
    by_name = {iface["name"]: iface for iface in after_interfaces}
    primary = by_name.get(req.primary_interface, {})
    loopback = by_name.get(req.loopback_interface, {})

    actual_desc = primary.get("description", "")
    v1 = ChangeVerification(
        name=f"{req.primary_interface} Description",
        yang_path=f"/interfaces/interface[name='{req.primary_interface}']/description",
        expected=req.new_description.strip(),
        actual=actual_desc,
        passed=(actual_desc == req.new_description.strip()),
    )

    expected_ip = f"{req.loopback_ip.strip()}/{req.loopback_netmask.strip()}"
    ip_list = loopback.get("ipv4", [])
    actual_ip = f"{ip_list[0]['ip']}/{ip_list[0]['netmask']}" if ip_list else "<none>"
    v2 = ChangeVerification(
        name=f"{req.loopback_interface} IPv4 Address",
        yang_path=f"/interfaces/interface[name='{req.loopback_interface}']/ipv4/address",
        expected=expected_ip,
        actual=actual_ip,
        passed=(actual_ip == expected_ip),
    )

    actual_enabled = loopback.get("enabled")
    v3 = ChangeVerification(
        name=f"{req.loopback_interface} Admin State",
        yang_path=f"/interfaces/interface[name='{req.loopback_interface}']/enabled",
        expected=str(req.loopback_enabled).lower(),
        actual=str(actual_enabled).lower() if actual_enabled is not None else "<unset>",
        passed=(actual_enabled is req.loopback_enabled),
    )

    return [v1, v2, v3]
