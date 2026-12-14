# 🤖 NetConfidant

> *Your L1 Support Engineer's trusted NETCONF confidant — because L1 shouldn't have to escalate to L2 just to rename an interface.*

**Project Activity 5 — Network Programmability and Automation (DEVASC)**  
**Repository:** [https://github.com/jjjjdfgd/netconfidant](https://github.com/jjjjdfgd/netconfidant)

---

## Overview

**NetConfidant** is a Python network automation application built for **Level 1 Support Engineers (L1 SEs)** who do not have direct CLI/management access to network routers. Instead of escalating routine customer requests to L2 engineers, L1 SEs use NetConfidant's **Web Dashboard** (or **CLI**) to submit guardrailed, schema-validated configuration updates over **NETCONF** modeled with standard **IETF YANG** modules, and automatically notify both L1 and L2 teams in **Webex Teams**.

### The 5-Step Automated Workflow
1. **Verify current `running-config`** via NETCONF `<get-config source="running"/>` (`ietf-interfaces` subtree filter).
2. **Apply 3 YANG-modeled changes** via NETCONF `<edit-config target="running"/>`:
   - **Change 1:** Update `GigabitEthernet1` description (`/if:interfaces/if:interface[name='GigabitEthernet1']/if:description`)
   - **Change 2:** Provision/update `Loopback100` IPv4 address (`/if:interfaces/if:interface[name='Loopback100']/ip:ipv4/ip:address`)
   - **Change 3:** Set `Loopback100` administrative state (`/if:interfaces/if:interface[name='Loopback100']/if:enabled` = `true`)
3. **Verify each change** by checking `<ok/>` RPC replies and asserting post-change values.
4. **Verify the new `running-config`** by re-fetching `<get-config>` and generating a Before vs. After unified XML diff.
5. **Notify Webex SE Teams group** (L1 & L2 SEs) with a structured Markdown change summary.

---

## Quick Start

```powershell
git clone https://github.com/jjjjdfgd/netconfidant.git
cd netconfidant
pip install -r requirements.txt
```

### Run via CLI (Simulator Mode — Default)
```powershell
python cli.py --mode sim --ticket TKT-2026-1042 --engineer "L1-SE Golpe"
```

### Run via Web Dashboard
```powershell
python app.py
# Open http://127.0.0.1:5050 in your browser
```

### Run in Live Mode (Cisco IOS XE + Webex Teams)
1. Copy `.env.example` to `.env` and fill in `NETCONF_HOST`, `NETCONF_USER`, `NETCONF_PASS`, `WEBEX_ACCESS_TOKEN`, and `WEBEX_ROOM_ID`.
2. Run `python cli.py --mode live` or select **Live Mode** in the Web Dashboard.

### Run Automated Tests
```powershell
pytest tests/ -v
```
