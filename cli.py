"""NetConfidant CLI — 5-Step L1 Support NETCONF + YANG + Webex Automation Runner."""

import argparse
import sys
from netconfidant.config import AppConfig
from netconfidant.workflow import run_automation_workflow
from netconfidant.yang_builder import ChangeRequest


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="netconfidant",
        description="NetConfidant: L1 Support NETCONF + YANG + Webex Teams Automation",
    )
    parser.add_argument("--mode", choices=["sim", "live"], default=None, help="Execution mode (sim or live)")
    parser.add_argument("--ticket", default="TKT-2026-1042", help="Customer support ticket ID")
    parser.add_argument("--engineer", default="L1-SE Golpe", help="L1 Support Engineer name")
    parser.add_argument("--iface", default="GigabitEthernet1", help="Primary interface to update description")
    parser.add_argument(
        "--description",
        default="L1-AUTO [TKT-2026-1042] Customer Uplink - ACME Corp",
        help="New interface description (Change #1)",
    )
    parser.add_argument("--loopback", default="Loopback100", help="Loopback interface name")
    parser.add_argument("--loopback-ip", default="10.100.100.1", help="Loopback IPv4 address (Change #2)")
    parser.add_argument("--loopback-mask", default="255.255.255.255", help="Loopback IPv4 netmask")
    parser.add_argument(
        "--disable-loopback",
        action="store_true",
        help="Set loopback enabled=false instead of true (Change #3)",
    )
    args = parser.parse_args()

    cfg = AppConfig.from_env(mode_override=args.mode)
    req = ChangeRequest(
        ticket_id=args.ticket,
        engineer_name=args.engineer,
        primary_interface=args.iface,
        new_description=args.description,
        loopback_interface=args.loopback,
        loopback_ip=args.loopback_ip,
        loopback_netmask=args.loopback_mask,
        loopback_enabled=not args.disable_loopback,
    )

    try:
        result = run_automation_workflow(req, cfg)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    _print_report(result)
    return 0 if result.all_verified else 2


def _print_report(result) -> None:
    sep = "=" * 72
    print(sep)
    print(f"NetConfidant Automation Report | Mode: {result.mode.upper()} | Device: {result.device_host}")
    print(sep)

    print("\n--- STEP 1: RUNNING-CONFIG BEFORE CHANGES (ietf-interfaces) ---")
    print(result.before_xml)

    print("\n--- STEP 2: 3 YANG-MODELED NETCONF <edit-config> PAYLOADS ---")
    for idx, p in enumerate(result.edit_payloads, start=1):
        print(f"\n[{idx}] {p['title']} ({p['yang_path']})")
        print(p["xml"].strip())
        print(f"RPC Reply: {result.rpc_replies[idx - 1]}")

    print("\n--- STEP 3: CHANGE VERIFICATION ---")
    for v in result.verifications:
        badge = "PASS" if v.passed else "FAIL"
        print(f"[{badge}] {v.name}: expected='{v.expected}' | actual='{v.actual}'")

    print("\n--- STEP 4: RUNNING-CONFIG AFTER CHANGES ---")
    print(result.after_xml)

    print("\n--- UNIFIED DIFF (BEFORE vs AFTER) ---")
    print(result.unified_diff or "(no diff)")

    print("\n--- STEP 5: WEBEX SE TEAMS NOTIFICATION ---")
    print(f"Room: {result.webex_result.room_name} | Status: HTTP {result.webex_result.status_code} | ID: {result.webex_result.message_id}")
    print(result.webex_result.markdown_message)
    print(sep)


if __name__ == "__main__":
    raise SystemExit(main())
