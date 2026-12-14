# Detailed Video Presentation Script — **NetConfidant** (Project Activity 5)

**Total Runtime:** ~8–9 minutes  
**Team Speakers:**  
- **Talento** (Scrum Leader, DevOps & Webex Integration Lead)  
- **Golpe** (YANG Data Modeling & NETCONF Automation Lead)  
- **Lim, Phoenix** (L1 Self-Service Web UI & UX Developer — Live Demo Driver)  
- **Suarez** (QA Automation Lead & Reflection)  

---

## Pre-Recording Checklist (Do This 5 Minutes Before Recording)

1. Open terminal in `Project Activity 5` and start the Flask server:
   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```
2. Open your browser to **`http://127.0.0.1:5050`**.
3. *(If doing Live Mode with real Webex)* Ensure `.env` has `WEBEX_ACCESS_TOKEN`, `WEBEX_ROOM_ID`, and `NETCONF_HOST`/`NETCONF_USER`/`NETCONF_PASS`, and have the **Webex Teams** app open on the `SE Operations - L1 & L2 Support` room so you can switch to it right after clicking Execute.
4. *(If doing Simulator Mode)* Keep `Execution Mode` on `Simulator Mode (Built-in YANG/NETCONF Datastore)`.
5. Have **VS Code** open with `netconfidant/yang_builder.py`, `netconfidant/workflow.py`, and `netconfidant/webex_notifier.py` ready in tabs.
6. Have `Presentation_Slides_Activity_5.md` (or your exported PowerPoint/Canva deck) open on **Slide 1**.

---

## Part 1: Intro, Business Problem & DevOps Strategy — **TALENTO** (~1:30)

`[SCREEN: Slide 1 — Title Slide]`  
**Talento:**  
"Good day! We are presenting **NetConfidant** for Project Activity 5: Network Programmability and Automation. I'm **Talento**, Scrum Leader and Webex Integration Lead, joined by **Golpe** (YANG & NETCONF Lead), **Phoenix Lim** (Web UI & Demo Lead), and **Suarez** (QA & Documentation Lead)."

`[SCREEN: Slide 2 — The Problem & Operational Objective]`  
**Talento:**  
"In our company scenario, Level 1 Support Engineers receive daily customer calls requiring simple router changes—like updating an interface description or activating a loopback. Because L1 SEs don't have CLI management access, they have to escalate every ticket to L2 engineers, slowing down response times.

Using a DevOps approach, we built **NetConfidant**: a guardrailed Python Web Portal and CLI that automates all **five operational objectives**:
1. Verify the current `running-config` via NETCONF.
2. Apply **3** YANG-modeled changes.
3. Verify each change programmatically.
4. Verify the new `running-config` with a before-and-after diff.
5. Automatically post a summary to the **Webex SE Teams group** for both L1 and L2 engineers."

---

## Part 2: YANG Models & The 3 Config Changes — **GOLPE** (~1:45)

`[SCREEN: Slide 3 — YANG Data Modeling]`  
**Golpe:**  
"Thanks, Talento. For data modeling, we used two standard, vendor-neutral IETF YANG modules:
- **`ietf-interfaces` (RFC 8343)** for interface `name`, `description`, `type`, and `enabled` state.
- **`ietf-ip` (RFC 8344)**, which augments `ietf-interfaces` to model IPv4 `ip` and `netmask` leaves.

Using standard IETF YANG instead of raw CLI commands makes our automation schema-validated and portable across Cisco IOS XE devices."

`[SCREEN: Slide 4 — The 3 running-config Changes]`  
**Golpe:**  
"We chose three practical, low-risk changes that solve the top L1-to-L2 escalations:
1. **Update `GigabitEthernet1` Description** (`/if:interfaces/if:interface[name='GigabitEthernet1']/if:description`) so customer ticket IDs are documented on the uplink.
2. **Provision `Loopback100` IPv4 Address & Netmask** (`/if:interfaces/if:interface[name='Loopback100']/ip:ipv4/ip:address`) for customer SLA monitoring.
3. **Set `Loopback100` Admin State to `true` (`no shutdown`)** (`/if:interfaces/if:interface[name='Loopback100']/if:enabled`)."

---

## Part 3: Code Walkthrough & Step-by-Step Live Demo — **PHOENIX LIM** (~3:30)

`[SCREEN: Slide 5 — Application Code & Architecture, then switch to VS Code]`  
**Phoenix:**  
"Thanks, Golpe. Let's quickly look at how the code is structured before running the demo:
- In **`netconfidant/yang_builder.py`**, `ChangeRequest.validate()` checks the ticket ID, interface name, and IPv4 address/netmask using Python's `ipaddress` module before building any XML.
- In **`netconfidant/netconf_client.py`**, we have a dual-mode driver: `LiveNetconfClient` uses `ncclient` over SSH port 830 for Cisco IOS XE, and `SimulatedNetconfClient` mirrors the exact same interface for safe offline testing.
- In **`netconfidant/workflow.py`**, `run_automation_workflow()` executes all 5 steps in order and builds the unified diff.
- In **`netconfidant/webex_notifier.py`**, `send_webex_notification()` formats the Markdown summary and sends an HTTPS `POST` to `https://webexapis.com/v1/messages`."

`[SCREEN: Switch to Browser at http://127.0.0.1:5050]`  
**Phoenix:**  
"Now let's run the live demo on the **NetConfidant L1 Self-Service Portal**.
1. First, look at the **Execution Mode** dropdown at the top-left. *(Select `Simulator Mode` — or `Live Mode` if connected to your router + Webex).*
2. Next, I'll fill in the **Customer Ticket ID** (`TKT-2026-1042`) and **L1 Support Engineer** (`L1-SE Phoenix`).
3. Below that are our **3 guardrailed changes**:
   - **Change #1 Target Interface:** `GigabitEthernet1` with **New Interface Description:** `L1-AUTO [TKT-2026-1042] Customer Uplink - ACME Corp`
   - **Change #2 Loopback Interface:** `Loopback100` with **IPv4 Address:** `10.100.100.1` and **Subnet Mask:** `255.255.255.255`
   - **Change #3 Admin State:** `true (no shutdown)`
4. Now I'll click **`▶ Execute 5-Step NETCONF Automation`**."

`[ACTION: Click "▶ Execute 5-Step NETCONF Automation" and wait ~1 second for results to render]`  
`[SCREEN: Scroll slowly through each result card as you speak]`  

**Phoenix:**  
"Let's verify every single output on screen:
- **First, Step 3 — Verification Summary:** All 3 cards show **`✅ PASS`**, confirming that the expected YANG paths and values match the actual state read back from the device.
- **Second, Step 1 vs. Step 4 (`running-config` BEFORE vs. AFTER):** On the left, `GigabitEthernet1` had `DEFAULT - Management / Customer Uplink`, and `Loopback100` was `enabled: false` with IP `10.99.99.1`. On the right, `GigabitEthernet1` has our new ticket description, and `Loopback100` is `enabled: true` with `10.100.100.1`.
- **Third, Step 4b — Unified XML Diff:** Highlights the exact 3 lines added and removed in green and red.
- **Fourth, Step 5 — Webex SE Teams Notification:** Shows `HTTP 200` and the exact Markdown message posted to the `SE Operations - L1 & L2 Support` room."

`[OPTIONAL — IF USING LIVE WEBEX: Switch screen to the Webex Teams desktop/web app]`  
**Phoenix:**  
"And if we switch over to the **Webex Teams** app right here, we can see the real-time notification arrived in our L1 & L2 SE room with the `✅ VERIFIED` status, ticket ID, timestamp, and all 3 applied changes—no L2 escalation needed."

---

## Part 4: Testing, Webex Details & Team Reflection — **SUAREZ** (~1:45)

`[SCREEN: Slide 7 — Challenges, Solutions & Lessons Learned]`  
**Suarez:**  
"Thanks, Phoenix. From the QA and DevOps perspective, we backed every module with automated `pytest` tests in `tests/`—covering YANG input validation, XML namespace parsing, `ncclient` and simulator parity, the Webex REST API payload, and the Flask dashboard—all enforced automatically by GitHub Actions CI.

To wrap up with our **reflection points**:
- **Technical Challenge:** Merging `ietf-interfaces` and `ietf-ip` XML namespaces without breaking XPath queries when reading back `<get-config>`. We solved this using explicit `lxml` namespace maps and `local-name()` XPath queries.
- **Team Challenge:** Not everyone had simultaneous access to a live Cisco CSR1000v sandbox. Building the shared `NetconfDriver` interface with `SimulatedNetconfClient` early let all four of us develop, test, and rehearse in parallel.
- **Key Lesson Learned:** Combining YANG + NETCONF with automated verification and Webex ChatOps turns risky manual CLI work into a fast, auditable self-service workflow.

Thank you for watching!"
