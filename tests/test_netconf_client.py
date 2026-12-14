"""Unit tests for SimulatedNetconfClient and LiveNetconfClient factory."""

from netconfidant.config import AppConfig
from netconfidant.netconf_client import (
    LiveNetconfClient,
    SimulatedNetconfClient,
    create_netconf_client,
)
from netconfidant.yang_builder import (
    build_description_edit_xml,
    build_interface_enabled_edit_xml,
    build_loopback_ip_edit_xml,
    parse_interfaces_from_xml,
)


def test_simulator_applies_all_three_edits():
    client = SimulatedNetconfClient()
    reply1 = client.edit_running_config(
        build_description_edit_xml("GigabitEthernet1", "L1-UPDATED-DESC")
    )
    reply2 = client.edit_running_config(
        build_loopback_ip_edit_xml("Loopback100", "10.200.200.1", "255.255.255.255")
    )
    reply3 = client.edit_running_config(
        build_interface_enabled_edit_xml("Loopback100", True)
    )
    assert "<ok/>" in reply1 and "<ok/>" in reply2 and "<ok/>" in reply3

    ifaces = {i["name"]: i for i in parse_interfaces_from_xml(client.get_running_interfaces_xml())}
    assert ifaces["GigabitEthernet1"]["description"] == "L1-UPDATED-DESC"
    assert ifaces["Loopback100"]["ipv4"][0]["ip"] == "10.200.200.1"
    assert ifaces["Loopback100"]["enabled"] is True


def test_factory_returns_expected_driver():
    assert isinstance(create_netconf_client(AppConfig(mode="sim")), SimulatedNetconfClient)
    assert isinstance(create_netconf_client(AppConfig(mode="live")), LiveNetconfClient)
