"""YANG-modeled NETCONF XML payload builder and L1-safe input validator.

Uses IETF standard models:
- ietf-interfaces (urn:ietf:params:xml:ns:yang:ietf-interfaces)
- ietf-ip (urn:ietf:params:xml:ns:yang:ietf-ip)
"""

from dataclasses import dataclass
import ipaddress
import re
from lxml import etree

NS_IF = "urn:ietf:params:xml:ns:yang:ietf-interfaces"
NS_IP = "urn:ietf:params:xml:ns:yang:ietf-ip"
NS_IANAIFT = "urn:ietf:params:xml:ns:yang:iana-if-type"
NS_NETCONF = "urn:ietf:params:xml:ns:netconf:base:1.0"

INTERFACE_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9./-]{1,31}$")


@dataclass
class ChangeRequest:
    """Validated L1 Support Engineer change request covering 3 running-config updates."""

    ticket_id: str
    engineer_name: str
    primary_interface: str = "GigabitEthernet1"
    new_description: str = "L1-AUTO [TKT-2026-1042] Customer Uplink - ACME Corp"
    loopback_interface: str = "Loopback100"
    loopback_ip: str = "10.100.100.1"
    loopback_netmask: str = "255.255.255.255"
    loopback_enabled: bool = True

    def validate(self) -> None:
        """Enforce L1-safe guardrails before generating any NETCONF RPC."""
        if not self.ticket_id or not self.ticket_id.strip():
            raise ValueError("Ticket ID is required for auditability.")
        if not self.engineer_name or not self.engineer_name.strip():
            raise ValueError("L1 Support Engineer name is required.")
        if not INTERFACE_NAME_RE.match(self.primary_interface):
            raise ValueError(f"Invalid primary interface name: {self.primary_interface}")
        if not INTERFACE_NAME_RE.match(self.loopback_interface):
            raise ValueError(f"Invalid loopback interface name: {self.loopback_interface}")
        if not self.new_description or len(self.new_description.strip()) < 3:
            raise ValueError("Interface description must be at least 3 characters.")
        if len(self.new_description) > 200:
            raise ValueError("Interface description must be 200 characters or fewer.")

        try:
            ip_obj = ipaddress.IPv4Address(self.loopback_ip.strip())
        except ipaddress.AddressValueError as exc:
            raise ValueError(f"Invalid IPv4 address '{self.loopback_ip}': {exc}") from exc
        if ip_obj.is_multicast or ip_obj.is_unspecified:
            raise ValueError(f"Disallowed IPv4 address for loopback: {self.loopback_ip}")

        try:
            ipaddress.IPv4Network(f"0.0.0.0/{self.loopback_netmask.strip()}")
        except (ipaddress.NetmaskValueError, ValueError) as exc:
            raise ValueError(f"Invalid IPv4 netmask '{self.loopback_netmask}': {exc}") from exc


def build_interfaces_filter_xml() -> str:
    """Build NETCONF subtree <filter> for ietf-interfaces."""
    return (
        f'<filter type="subtree" xmlns="{NS_NETCONF}">\n'
        f'  <interfaces xmlns="{NS_IF}"/>\n'
        f"</filter>"
    )


def build_description_edit_xml(interface_name: str, description: str) -> str:
    """Change #1: Build YANG-modeled <config> XML to update interface description."""
    config = etree.Element("config", nsmap={None: NS_NETCONF})
    interfaces = etree.SubElement(config, f"{{{NS_IF}}}interfaces", nsmap={None: NS_IF})
    iface = etree.SubElement(interfaces, "interface")
    etree.SubElement(iface, "name").text = interface_name
    etree.SubElement(iface, "description").text = description.strip()
    return etree.tostring(config, pretty_print=True, encoding="unicode")


def build_loopback_ip_edit_xml(
    interface_name: str, ipv4_address: str, netmask: str
) -> str:
    """Change #2: Build YANG-modeled <config> XML to configure IPv4 on Loopback."""
    config = etree.Element("config", nsmap={None: NS_NETCONF})
    interfaces = etree.SubElement(
        config, f"{{{NS_IF}}}interfaces", nsmap={None: NS_IF, "ianaift": NS_IANAIFT}
    )
    iface = etree.SubElement(interfaces, "interface")
    etree.SubElement(iface, "name").text = interface_name
    if interface_name.lower().startswith("loopback"):
        etree.SubElement(iface, "type").text = "ianaift:softwareLoopback"
    ipv4 = etree.SubElement(iface, f"{{{NS_IP}}}ipv4", nsmap={None: NS_IP})
    addr = etree.SubElement(ipv4, "address")
    etree.SubElement(addr, "ip").text = ipv4_address.strip()
    etree.SubElement(addr, "netmask").text = netmask.strip()
    return etree.tostring(config, pretty_print=True, encoding="unicode")


def build_interface_enabled_edit_xml(interface_name: str, enabled: bool) -> str:
    """Change #3: Build YANG-modeled <config> XML to set interface admin state."""
    config = etree.Element("config", nsmap={None: NS_NETCONF})
    interfaces = etree.SubElement(config, f"{{{NS_IF}}}interfaces", nsmap={None: NS_IF})
    iface = etree.SubElement(interfaces, "interface")
    etree.SubElement(iface, "name").text = interface_name
    etree.SubElement(iface, "enabled").text = "true" if enabled else "false"
    return etree.tostring(config, pretty_print=True, encoding="unicode")


def parse_interfaces_from_xml(xml_text: str) -> list[dict]:
    """Parse ietf-interfaces XML into a clean list of interface dicts for UI & verification."""
    root = etree.fromstring(xml_text.encode("utf-8"))
    results = []
    for iface in root.xpath(".//*[local-name()='interface']"):
        name = _first_text(iface, "./*[local-name()='name']")
        desc = _first_text(iface, "./*[local-name()='description']")
        if_type = _first_text(iface, "./*[local-name()='type']")
        enabled_raw = _first_text(iface, "./*[local-name()='enabled']")
        ipv4_addrs = []
        for addr in iface.xpath("./*[local-name()='ipv4']/*[local-name()='address']"):
            ip = _first_text(addr, "./*[local-name()='ip']")
            mask = _first_text(addr, "./*[local-name()='netmask']")
            if ip:
                ipv4_addrs.append({"ip": ip, "netmask": mask or "255.255.255.255"})
        results.append(
            {
                "name": name or "unknown",
                "description": desc or "",
                "type": if_type or "",
                "enabled": enabled_raw.lower() == "true" if enabled_raw else None,
                "ipv4": ipv4_addrs,
            }
        )
    return results


def _first_text(node: etree._Element, xpath_expr: str) -> str:
    matches = node.xpath(xpath_expr)
    if matches and matches[0].text is not None:
        return matches[0].text.strip()
    return ""
