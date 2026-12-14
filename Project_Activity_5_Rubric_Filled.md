# Project Activity 5 – Network Programmability and Automation (Completed Rubric Worksheet)

---

## Network Tasks

### Describe your team's application:

#### a. Which changes did your team choose to implement in the `running-config`?
Our team designed **NetConfidant** (`netconfidant`), a guardrailed self-service portal and CLI for **Level 1 Support Engineers (L1 SEs)**, implementing **three YANG-modeled changes** in the router's `running-config` via NETCONF `<edit-config target="running"/>`:
1. **Update Primary Interface Description (`GigabitEthernet1`):** Sets `/if:interfaces/if:interface[name='GigabitEthernet1']/if:description` to include the customer ticket ID and circuit tag (e.g., `L1-AUTO [TKT-2026-1042] Customer Uplink - ACME Corp`).
2. **Provision / Update Customer SLA Loopback IPv4 Address (`Loopback100`):** Sets `/if:interfaces/if:interface[name='Loopback100']/ip:ipv4/ip:address` (e.g., `10.100.100.1` / `255.255.255.255`).
3. **Set Interface Administrative State (`Loopback100`):** Sets `/if:interfaces/if:interface[name='Loopback100']/if:enabled` to `true` (`no shutdown`).

#### b. Why were these features chosen?
- **Directly Eliminates Top L1→L2 Escalations:** Updating interface descriptions, provisioning customer monitoring/SLA loopbacks, and bringing interfaces up (`no shutdown`) are the highest-frequency, lowest-risk customer requests L1 SEs receive daily.
- **Guardrailed & Schema-Safe:** By restricting L1 SEs to validated `ietf-interfaces` (RFC 8343) and `ietf-ip` (RFC 8344) YANG leaves—with strict Python `ipaddress` and regex validation—L1 SEs can resolve tickets in seconds without ever gaining raw SSH/CLI access or risking routing/ACL outages.
- **Full Auditability:** Every run captures `running-config` before and after, verifies all 3 changes programmatically, and posts a permanent change notice to the **Webex SE Teams group (L1 & L2 SEs)**.

---

## Record your team member roles and skillsets

*(Updated from Project Activity 4 to reflect DEVASC Network Programmability & Automation responsibilities)*

| Team member | Role/Knowledge/Skillset |
| :--- | :--- |
| **Talento** | **Scrum Leader, DevOps & Webex Integration Lead**: Managed sprint execution, GitHub Actions CI/CD (`.github/workflows/ci.yml`), and implemented the Webex Teams REST API notifier (`netconfidant/webex_notifier.py`) for L1/L2 SE announcements. |
| **Golpe** | **YANG Data Modeling & NETCONF Automation Lead**: Designed the `ietf-interfaces` + `ietf-ip` YANG payloads (`netconfidant/yang_builder.py`), built the dual-mode `ncclient` + simulated YANG datastore (`netconfidant/netconf_client.py`), and authored the 5-step orchestrator (`netconfidant/workflow.py`). |
| **Lim, Phoenix** | **L1 Self-Service Web UI & UX Developer**: Built the Flask self-service portal (`app.py`, `templates/index.html`, `static/style.css`) and CLI runner (`cli.py`) with Before/After XML diff visualization. |
| **Suarez** | **QA Automation Lead & Technical Documentation**: Authored the 12-test `pytest` suite (`tests/`), verified live/simulator parity and edge-case validation, and compiled the Activity 5 rubric and presentation materials. |

---

## Strategy/Project Plan

### Provide a brief description of your team's strategy for completing this project.
1. **Standardized Data Modeling First (YANG):** Selected vendor-neutral IETF YANG modules (`ietf-interfaces` RFC 8343 and `ietf-ip` RFC 8344) and defined strict Python input guardrails (`ChangeRequest.validate()`) before writing any NETCONF RPC code.
2. **Dual-Mode Execution (Live + Simulator):** Built `NetconfDriver` with both `LiveNetconfClient` (`ncclient` over SSH port 830 for Cisco IOS XE CSR1000v) and `SimulatedNetconfClient` (an in-memory YANG-backed XML datastore) so the team could develop, test, and demo reliably even offline or when sandboxes are busy.
3. **Automated 5-Step Pipeline:** Orchestrated `<get-config>` (before) → 3× `<edit-config>` → programmatic verification → `<get-config>` + unified diff (after) → Webex Teams notification in one atomic workflow (`run_automation_workflow`).
4. **Continuous Integration:** Enforced `compileall`, `flake8`, and `pytest` on every push and pull request via `.github/workflows/ci.yml`.

---

## Final Deliverables

### Presentation Evidence
- **GitHub Repository:** [https://github.com/jjjjdfgd/netconfidant](https://github.com/jjjjdfgd/netconfidant)
- **Application Code:** `netconfidant/` (`config.py`, `yang_builder.py`, `netconf_client.py`, `webex_notifier.py`, `workflow.py`), `app.py`, `cli.py`
- **YANG Models Used:** `yang/ietf-interfaces.yang` (RFC 8343), `yang/ietf-ip.yang` (RFC 8344), documented in `yang/YANG_MODEL_OVERVIEW.md`
- **Example Output of Running Code:** Captured in `docs/sample_output.txt` showing:
  - `running-config` before changes
  - 3 YANG-modeled `<edit-config>` payloads & `<ok/>` replies
  - `running-config` after changes + unified diff
  - Message sent to Webex SE Teams room

### Reflect on the type of issues you have faced while working on this project. How did you find solutions and what have you learned?
- **Issue:** XML namespace handling in NETCONF (`ietf-interfaces` vs. `ietf-ip` vs. `iana-if-type`) can easily cause silent mismatches or XPath failures when parsing `<get-config>` responses across vendors/simulators.
- **Solution:** Used `lxml.etree` with explicit namespace maps (`NS_IF`, `NS_IP`, `NS_IANAIFT`) for building `<edit-config>` RPCs and namespace-agnostic `local-name()` XPath queries for parsing device replies.
- **Lesson Learned:** YANG + NETCONF replaces brittle screen-scraping CLI scripts with structured, self-validating RPCs—making network automation safe enough to delegate to L1 Support Engineers.

---

## Team Activities and Reflection (Manager Questions)

### a. What did you enjoy about working as a team? What worked well?
Applying our DevOps workflow from Activity 4 to real **network programmability** was rewarding. Splitting the project cleanly into YANG modeling, NETCONF transport, Webex notifications, and the L1 Web UI allowed all four members to build in parallel and integrate smoothly.

### b. What team problems did you encounter and how did you resolve them?
- **Problem:** Not all team members had simultaneous access to a live Cisco IOS XE CSR1000v sandbox or Webex Bot token during development.
- **Resolution:** We agreed on a shared `NetconfDriver` interface and built `SimulatedNetconfClient` + simulated Webex mode early, unblocking UI and QA development immediately.

### c. What technical problems did you encounter and how did you resolve them?
- **Problem 1 (XML Namespace Merging):** Merging `ietf-ip:ipv4` augmentations into an existing `ietf-interfaces:interface` node required careful XML element placement. Resolved by normalizing `<ipv4><address>` replacement in `netconf_client.py` and verifying with unit tests.
- **Problem 2 (Safe L1 Input Guardrails):** Allowing arbitrary strings in NETCONF payloads could allow malformed IPs or invalid interface names. Resolved with `ChangeRequest.validate()` using Python's `ipaddress` module and regex checks.

### d. How was each team member held accountable individually and for the team as a whole?
- **Individual Accountability:** Each member owned distinct modules and corresponding `pytest` unit tests (`test_yang_builder.py`, `test_netconf_client.py`, `test_webex_notifier.py`, `test_workflow.py`).
- **Team Accountability:** GitHub Actions CI (`ci.yml`) verified every commit and PR against `compileall`, `flake8`, and `pytest` before merging to `main`.

### e. What was your team's decision-making process?
We used an **agile, criteria-driven decision process**: we chose standard IETF YANG models (`ietf-interfaces` + `ietf-ip`) over Cisco-native models for portability, and built a Flask web dashboard alongside the CLI so L1 Support Engineers have an intuitive zero-CLI experience.

### f. Overall, how were the team dynamics and what were any lessons learned?
Team dynamics were collaborative, fast-moving, and well-coordinated.  
**Key Lessons Learned:**
- Model-driven programmability (YANG + NETCONF) makes network changes declarative, verifiable, and safe for L1 self-service.
- Automated verification (`<get-config>` diffing) + instant ChatOps notifications (Webex Teams) eliminate the communication gap between L1 and L2 Support Engineers.
