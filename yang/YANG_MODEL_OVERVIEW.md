# YANG Data Model Overview (`ietf-interfaces` + `ietf-ip`)

NetConfidant uses **standard IETF YANG models** (RFC 8343 & RFC 8344) rather than proprietary CLI templates so that every L1 Support Engineer change is **schema-validated, vendor-neutral, and declarative**.

## Module Tree (`pyang`-style hierarchy)

```text
module: ietf-interfaces (urn:ietf:params:xml:ns:yang:ietf-interfaces)
  +--rw interfaces
     +--rw interface* [name]
        +--rw name           string                    <-- Key (e.g., GigabitEthernet1, Loopback100)
        +--rw description?   string                    <-- Change #1: Customer Ticket / Circuit ID
        +--rw type           identityref               <-- ianaift:ethernetCsmacd / softwareLoopback
        +--rw enabled?       boolean                   <-- Change #3: Admin State (true = no shutdown)
        +--rw ip:ipv4!       (augmented from ietf-ip)
           +--rw ip:enabled?   boolean
           +--rw ip:address* [ip]
              +--rw ip:ip               inet:ipv4-address-no-zone  <-- Change #2: Loopback IPv4
              +--rw (ip:subnet)?
                 +--:(ip:netmask)
                    +--rw ip:netmask?   yang:dotted-quad           <-- Subnet Mask (e.g., 255.255.255.255)
```

## Mapping the 3 L1-Safe `running-config` Changes to YANG

| # | Operational Change | Target Interface | YANG XPath |
| :-: | :--- | :--- | :--- |
| **1** | Update interface description with customer ticket & circuit tag | `GigabitEthernet1` | `/if:interfaces/if:interface[name='GigabitEthernet1']/if:description` |
| **2** | Provision/update dedicated customer SLA loopback IPv4 address | `Loopback100` | `/if:interfaces/if:interface[name='Loopback100']/ip:ipv4/ip:address[ip='...']/ip:netmask` |
| **3** | Ensure interface administrative state is enabled (`no shutdown`) | `Loopback100` | `/if:interfaces/if:interface[name='Loopback100']/if:enabled` |
