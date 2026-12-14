"""Unit tests for YANG XML payload generation and L1 input validation."""

import pytest
from netconfidant.yang_builder import (
    ChangeRequest,
    build_description_edit_xml,
    build_interface_enabled_edit_xml,
    build_loopback_ip_edit_xml,
    parse_interfaces_from_xml,
)


def test_valid_change_request_passes():
    req = ChangeRequest(ticket_id="TKT-101", engineer_name="Golpe")
    req.validate()


def test_invalid_ipv4_rejected():
    req = ChangeRequest(
        ticket_id="TKT-101",
        engineer_name="Golpe",
        loopback_ip="999.1.2.3",
    )
    with pytest.raises(ValueError, match="Invalid IPv4"):
        req.validate()


def test_blank_ticket_rejected():
    req = ChangeRequest(ticket_id="   ", engineer_name="Golpe")
    with pytest.raises(ValueError, match="Ticket ID"):
        req.validate()


def test_build_description_xml_contains_target_and_text():
    xml = build_description_edit_xml("GigabitEthernet1", "Customer ACME")
    assert "urn:ietf:params:xml:ns:yang:ietf-interfaces" in xml
    assert "<name>GigabitEthernet1</name>" in xml
    assert "<description>Customer ACME</description>" in xml


def test_build_loopback_ip_and_enabled_xml():
    ip_xml = build_loopback_ip_edit_xml("Loopback100", "10.100.100.1", "255.255.255.255")
    en_xml = build_interface_enabled_edit_xml("Loopback100", True)
    assert "urn:ietf:params:xml:ns:yang:ietf-ip" in ip_xml
    assert "<ip>10.100.100.1</ip>" in ip_xml
    assert "<enabled>true</enabled>" in en_xml


def test_parse_interfaces_from_xml():
    sample = """<data xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
      <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
        <interface>
          <name>GigabitEthernet1</name>
          <description>Demo</description>
          <enabled>true</enabled>
        </interface>
      </interfaces>
    </data>"""
    parsed = parse_interfaces_from_xml(sample)
    assert len(parsed) == 1
    assert parsed[0]["name"] == "GigabitEthernet1"
    assert parsed[0]["enabled"] is True
