# Presentation Slides & Script — **NetConfidant** (Project Activity 5)

---

## Slide 1: Title Slide
- **Title:** NetConfidant — L1 Support Self-Service Network Automation
- **Subtitle:** Project Activity 5: Network Programmability and Automation (YANG + NETCONF + Python + Webex Teams)
- **Team:** Talento, Golpe, Lim (Phoenix), Suarez
- **Repo:** `https://github.com/jjjjdfgd/netconfidant`

> **Speaker Notes:** Welcome! Today we present **NetConfidant**—our DevOps network automation solution that empowers Level 1 Support Engineers to safely execute routine router updates without escalating to L2.

---

## Slide 2: The Problem & Operational Objective
- **Problem:** L1 SEs receive daily customer requests (interface descriptions, SLA loopbacks, port activation) but lack router CLI access and must escalate to L2.
- **Solution:** A guardrailed Python Web Portal & CLI that automates all **5 Operational Objectives**:
  1. Verify current `running-config` (`<get-config>`)
  2. Apply **3** YANG-modeled changes (`<edit-config>`)
  3. Verify each change programmatically
  4. Verify the new `running-config` (Before vs. After diff)
  5. Notify the **Webex SE Teams group (L1 & L2 SEs)**

---

## Slide 3: YANG Data Modeling (`ietf-interfaces` + `ietf-ip`)
- **Models Used:**
  - `ietf-interfaces` (RFC 8343): `name`, `description`, `type`, `enabled`
  - `ietf-ip` (RFC 8344): augments `interface` with `ipv4/address/ip` & `netmask`
- **Why Standard IETF YANG?** Vendor-neutral, schema-validated, and natively supported by Cisco IOS XE.

---

## Slide 4: The 3 `running-config` Changes
1. **`GigabitEthernet1` Description** → `/interfaces/interface[name='GigabitEthernet1']/description`
2. **`Loopback100` IPv4 Address** → `/interfaces/interface[name='Loopback100']/ipv4/address`
3. **`Loopback100` Admin State (`enabled = true`)** → `/interfaces/interface[name='Loopback100']/enabled`

---

## Slide 5: Application Code & Architecture
- `netconfidant/yang_builder.py` — Validates L1 inputs & generates `ietf-interfaces` / `ietf-ip` XML
- `netconfidant/netconf_client.py` — Dual-mode driver (`ncclient` for live IOS XE + built-in YANG simulator)
- `netconfidant/workflow.py` — Orchestrates all 5 steps + unified XML diff
- `netconfidant/webex_notifier.py` — Posts Markdown notice to Webex Teams (`webexapis.com/v1/messages`)
- `app.py` & `cli.py` — L1 Self-Service Web Dashboard & CLI

---

## Slide 6: Live Demo / Example Output
*(Show `docs/sample_output.txt` or live Flask Web UI at `http://127.0.0.1:5050`)*
- `running-config` **BEFORE**
- 3 `<edit-config>` RPCs → `<ok/>`
- `running-config` **AFTER** + Unified Diff
- Webex SE Teams notification message

---

## Slide 7: Challenges, Solutions & Lessons Learned
- **Challenge:** XML namespace merging (`ietf-interfaces` + `ietf-ip`) & offline sandbox availability.
- **Solution:** Explicit `lxml` namespace maps + `SimulatedNetconfClient` sharing the exact `NetconfDriver` interface.
- **Lesson Learned:** YANG + NETCONF + automated verification makes network changes safe for L1 self-service and keeps L2 engineers focused on complex engineering.
