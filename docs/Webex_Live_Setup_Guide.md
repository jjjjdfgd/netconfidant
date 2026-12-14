# Live Webex Teams & Cisco IOS XE Setup Guide (For Demo)

Follow these steps if you want **Step 5** of NetConfidant to post a **real message** into a real **Webex Teams** room during your video demo.

---

## 1. Create a Webex Teams Room & Bot (2 Minutes)
1. Sign in to **Webex** ([webex.com](https://www.webex.com/)) and create a Space named **`SE Operations - L1 & L2 Support`**.
2. Go to [developer.webex.com/my-apps](https://developer.webex.com/my-apps) → click **Create a New App** → **Create a Bot**.
3. Give it a name (e.g., `NetConfidant Bot`), username (e.g., `netconfidant-se@webex.bot`), icon, and description, then click **Add Bot**.
4. **Copy the Bot Access Token** immediately (this goes into `WEBEX_ACCESS_TOKEN`).
5. Back in the **Webex** app, add your bot's email (`netconfidant-se@webex.bot`) as a member of your `SE Operations - L1 & L2 Support` space.

## 2. Get Your `WEBEX_ROOM_ID`
1. Open [developer.webex.com/docs/api/v1/rooms/list-rooms](https://developer.webex.com/docs/api/v1/rooms/list-rooms).
2. Click **Run** on the right-hand API tester (using your personal Webex token or your Bot token).
3. Find `SE Operations - L1 & L2 Support` in the JSON response and copy its `"id"` value (this goes into `WEBEX_ROOM_ID`).

## 3. Configure `.env`
Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```
Then edit `.env`:
```ini
NETCONF_MODE=live
NETCONF_HOST=sandbox-iosxe-latest-1.cisco.com
NETCONF_PORT=830
NETCONF_USER=developer
NETCONF_PASS=C1sco12345

WEBEX_ACCESS_TOKEN=paste_your_bot_token_here
WEBEX_ROOM_ID=paste_your_room_id_here
WEBEX_ROOM_NAME=SE Operations - L1 & L2 Support
```

## 4. Test Before Recording
```powershell
.\.venv\Scripts\python.exe cli.py --mode live --ticket TKT-2026-1042 --engineer "L1-SE Phoenix"
```
Check your Webex room—if the `🤖 NetConfidant Automated Change Notice — ✅ VERIFIED` message appears, you are 100% ready to record with `app.py` (`http://127.0.0.1:5050`)!
