"""NETCONF client abstraction supporting Live IOS XE (ncclient) and Simulated YANG datastore."""

from typing import Protocol
from lxml import etree
from netconfidant.config import AppConfig
from netconfidant.yang_builder import NS_IANAIFT, NS_IF, NS_IP, build_interfaces_filter_xml


DEFAULT_SIM_DATASTORE_XML = f"""<data xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
  <interfaces xmlns="{NS_IF}" xmlns:ianaift="{NS_IANAIFT}">
    <interface>
      <name>GigabitEthernet1</name>
      <description>DEFAULT - Management / Customer Uplink</description>
      <type>ianaift:ethernetCsmacd</type>
      <enabled>true</enabled>
      <ipv4 xmlns="{NS_IP}">
        <address>
          <ip>10.10.20.48</ip>
          <netmask>255.255.255.0</netmask>
        </address>
      </ipv4>
    </interface>
    <interface>
      <name>GigabitEthernet2</name>
      <description>UNUSED - Spare Port</description>
      <type>ianaift:ethernetCsmacd</type>
      <enabled>false</enabled>
    </interface>
    <interface>
      <name>Loopback100</name>
      <description>Legacy Monitoring Loopback</description>
      <type>ianaift:softwareLoopback</type>
      <enabled>false</enabled>
      <ipv4 xmlns="{NS_IP}">
        <address>
          <ip>10.99.99.1</ip>
          <netmask>255.255.255.255</netmask>
        </address>
      </ipv4>
    </interface>
  </interfaces>
</data>"""


class NetconfDriver(Protocol):
    """Protocol shared by SimulatedNetconfClient and LiveNetconfClient."""

    def get_running_interfaces_xml(self) -> str:
        """Fetch running-config filtered to ietf-interfaces."""

    def edit_running_config(self, config_xml: str) -> str:
        """Apply a NETCONF <edit-config target='running'> XML payload and return RPC reply."""


class SimulatedNetconfClient:
    """In-memory YANG-backed NETCONF datastore for deterministic demos and offline CI."""

    def __init__(self, initial_xml: str = DEFAULT_SIM_DATASTORE_XML) -> None:
        self._doc = etree.fromstring(initial_xml.encode("utf-8"))

    def get_running_interfaces_xml(self) -> str:
        return etree.tostring(self._doc, pretty_print=True, encoding="unicode")

    def edit_running_config(self, config_xml: str) -> str:
        patch_root = etree.fromstring(config_xml.encode("utf-8"))
        patch_ifaces = patch_root.xpath(".//*[local-name()='interface']")
        target_interfaces = self._doc.xpath(".//*[local-name()='interfaces']")[0]

        for patch_iface in patch_ifaces:
            name_nodes = patch_iface.xpath("./*[local-name()='name']")
            if not name_nodes or not name_nodes[0].text:
                raise ValueError("NETCONF <edit-config> missing interface key <name>.")
            iface_name = name_nodes[0].text.strip()

            existing = self._find_interface(iface_name)
            if existing is None:
                existing = etree.SubElement(target_interfaces, f"{{{NS_IF}}}interface")
                etree.SubElement(existing, f"{{{NS_IF}}}name").text = iface_name

            self._merge_interface(existing, patch_iface)

        return '<rpc-reply xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"><ok/></rpc-reply>'

    def _find_interface(self, name: str) -> etree._Element | None:
        for iface in self._doc.xpath(".//*[local-name()='interface']"):
            n = iface.xpath("./*[local-name()='name']")
            if n and n[0].text and n[0].text.strip() == name:
                return iface
        return None

    def _merge_interface(self, target: etree._Element, patch: etree._Element) -> None:
        for child in patch:
            local = etree.QName(child).localname
            if local == "name":
                continue
            if local == "ipv4":
                self._merge_ipv4(target, child)
                continue

            existing_nodes = target.xpath(f"./*[local-name()='{local}']")
            if existing_nodes:
                existing_nodes[0].text = child.text
            else:
                new_elem = etree.SubElement(target, f"{{{NS_IF}}}{local}")
                new_elem.text = child.text

    def _merge_ipv4(self, target_iface: etree._Element, patch_ipv4: etree._Element) -> None:
        ipv4_nodes = target_iface.xpath("./*[local-name()='ipv4']")
        if ipv4_nodes:
            target_ipv4 = ipv4_nodes[0]
        else:
            target_ipv4 = etree.SubElement(target_iface, f"{{{NS_IP}}}ipv4")

        # Replace existing loopback/interface IPv4 address list cleanly for L1 update
        for old_addr in target_ipv4.xpath("./*[local-name()='address']"):
            target_ipv4.remove(old_addr)

        for patch_addr in patch_ipv4.xpath("./*[local-name()='address']"):
            new_addr = etree.SubElement(target_ipv4, f"{{{NS_IP}}}address")
            ip_val = patch_addr.xpath("./*[local-name()='ip']")[0].text
            mask_val = patch_addr.xpath("./*[local-name()='netmask']")[0].text
            etree.SubElement(new_addr, f"{{{NS_IP}}}ip").text = ip_val
            etree.SubElement(new_addr, f"{{{NS_IP}}}netmask").text = mask_val


class LiveNetconfClient:
    """Real NETCONF over SSH client using ncclient for Cisco IOS XE / YANG devices."""

    def __init__(self, cfg: AppConfig) -> None:
        self.cfg = cfg

    def _connect(self):
        from ncclient import manager  # Imported lazily so sim mode needs no SSH session

        return manager.connect(
            host=self.cfg.netconf_host,
            port=self.cfg.netconf_port,
            username=self.cfg.netconf_user,
            password=self.cfg.netconf_pass,
            device_params={"name": self.cfg.netconf_device_params},
            hostkey_verify=False,
            allow_agent=False,
            look_for_keys=False,
            timeout=20,
        )

    def get_running_interfaces_xml(self) -> str:
        filter_xml = build_interfaces_filter_xml()
        with self._connect() as m:
            reply = m.get_config(source="running", filter=filter_xml)
            doc = etree.fromstring(reply.xml.encode("utf-8"))
            data_nodes = doc.xpath(".//*[local-name()='data']")
            target = data_nodes[0] if data_nodes else doc
            return etree.tostring(target, pretty_print=True, encoding="unicode")

    def edit_running_config(self, config_xml: str) -> str:
        with self._connect() as m:
            reply = m.edit_config(target="running", config=config_xml)
            return reply.xml


def create_netconf_client(cfg: AppConfig) -> NetconfDriver:
    """Factory returning either SimulatedNetconfClient or LiveNetconfClient."""
    if cfg.mode == "live":
        return LiveNetconfClient(cfg)
    return SimulatedNetconfClient()
