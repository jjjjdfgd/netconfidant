"""End-to-end tests for the 5-step NetConfidant workflow and Flask web UI."""

from app import app
from netconfidant.config import AppConfig
from netconfidant.workflow import run_automation_workflow
from netconfidant.yang_builder import ChangeRequest


def test_end_to_end_5_step_workflow_sim():
    cfg = AppConfig(mode="sim")
    req = ChangeRequest(
        ticket_id="TKT-2026-888",
        engineer_name="Lim, Phoenix",
        new_description="L1-AUTO [TKT-2026-888] Fiber Uplink",
        loopback_ip="10.100.100.5",
        loopback_netmask="255.255.255.255",
        loopback_enabled=True,
    )
    result = run_automation_workflow(req, cfg)

    assert result.all_verified is True
    assert len(result.verifications) == 3
    assert all(v.passed for v in result.verifications)
    assert "L1-AUTO [TKT-2026-888] Fiber Uplink" in result.unified_diff
    assert "10.100.100.5" in result.unified_diff
    assert result.webex_result.sent is True


def test_flask_dashboard_get_and_post():
    client = app.test_client()
    get_resp = client.get("/")
    assert get_resp.status_code == 200
    assert b"NetConfidant" in get_resp.data

    post_resp = client.post(
        "/",
        data={
            "mode": "sim",
            "ticket_id": "TKT-2026-900",
            "engineer_name": "Golpe",
            "primary_interface": "GigabitEthernet1",
            "new_description": "L1-AUTO [TKT-2026-900] Web Test",
            "loopback_interface": "Loopback100",
            "loopback_ip": "10.100.100.9",
            "loopback_netmask": "255.255.255.255",
            "loopback_enabled": "true",
        },
    )
    assert post_resp.status_code == 200
    assert b"TKT-2026-900" in post_resp.data
    assert b"PASS" in post_resp.data
